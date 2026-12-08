<#
.SYNOPSIS
  Khởi động bản demo trên máy của Ngọc Phúc theo thứ tự DB/Storage -> model -> API -> worker -> ngrok.

.DESCRIPTION
  Chủ: Ngọc Phúc. Chạy được trên Windows PowerShell 5.1 và PowerShell 7.
  - Không cài phụ thuộc, không tải checkpoint, không in giá trị bí mật (chỉ in tên biến).
  - Chỉ quản lý tiến trình do chính script khởi động (PID + thời điểm start lưu trong demo\private\run\).
  - Chạy lặp lại không khởi động bản trùng; cổng đã có tiến trình lạ thì báo và dừng, không kill.
  - Tunnel công khai chỉ mở khi có -OpenTunnel, profile live và NGROK_DOMAIN đã cấu hình.
  - Entrypoint dịch vụ mô hình do Huy cung cấp qua -ModelApp hoặc biến MODEL_APP_MODULE
    (mặc định "server:app" theo nhánh Huy e625945). Model được kiểm bằng POST /tokenize.

.EXAMPLE
  .\scripts\demo\start.ps1 -Profile test -DryRun      # Chỉ kiểm điều kiện, không khởi động gì
  .\scripts\demo\start.ps1 -Profile live -OpenTunnel  # Demo thật
  .\scripts\demo\start.ps1 -Profile live -Status
  .\scripts\demo\start.ps1 -Profile live -Stop        # Dừng đúng các tiến trình script đã mở
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][ValidateSet('test', 'live')][string]$Profile,
    [switch]$DryRun,
    [switch]$Status,
    [switch]$Stop,
    [switch]$OpenTunnel,
    [switch]$SkipModel,
    [string]$ModelApp = $(if ($env:MODEL_APP_MODULE) { $env:MODEL_APP_MODULE } else { 'server:app' }),
    [int]$ModelReadySeconds = 300,
    [int]$ApiReadySeconds = 60
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$RunDir = Join-Path $Root 'demo\private\run'
$LogDir = Join-Path $RunDir 'logs'
$ApiUrl = 'http://127.0.0.1:8000'
$ModelUrl = 'http://127.0.0.1:8002'
$Py = @{
    backend = Join-Path $Root 'services\backend\.venv\Scripts\python.exe'
    worker  = Join-Path $Root 'services\worker\.venv\Scripts\python.exe'
    model   = Join-Path $Root 'services\model\.venv\Scripts\python.exe'
}
$Problems = New-Object System.Collections.Generic.List[string]

function Write-Step([string]$Message) { Write-Host "[start] $Message" }
function Add-Problem([string]$Message) { $Problems.Add($Message); Write-Host "[thiếu] $Message" -ForegroundColor Yellow }

function Import-DotEnv([string]$Path) {
    # Nạp .env vào biến môi trường của tiến trình này (tiến trình con kế thừa). Không in giá trị.
    $names = @()
    foreach ($line in Get-Content -LiteralPath $Path -Encoding UTF8) {
        $trimmed = $line.Trim()
        if ($trimmed -eq '' -or $trimmed.StartsWith('#') -or -not $trimmed.Contains('=')) { continue }
        $name, $value = $trimmed.Split('=', 2)
        $name = $name.Trim(); $value = $value.Trim()
        if ($value.Length -ge 2 -and (($value[0] -eq '"' -and $value[-1] -eq '"') -or ($value[0] -eq "'" -and $value[-1] -eq "'"))) {
            $value = $value.Substring(1, $value.Length - 2)
        }
        # .env.example dùng TEST_DATABASE_URL=${DATABASE_URL}; python-dotenv tự thay, PowerShell thì không.
        $value = [regex]::Replace($value, '\$\{(\w+)\}', { param($m) [Environment]::GetEnvironmentVariable($m.Groups[1].Value, 'Process') })
        if (-not [Environment]::GetEnvironmentVariable($name, 'Process')) {
            [Environment]::SetEnvironmentVariable($name, $value, 'Process')
        }
        $names += $name
    }
    return $names
}

function Test-Placeholder([string]$Value) {
    return [string]::IsNullOrWhiteSpace($Value) -or $Value.Contains('<') -or $Value -match 'xxxxxxxx|change-me'
}

function Test-Http([string]$Url, [int]$TimeoutSec = 3) {
    try {
        $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec $TimeoutSec
        return [int]$response.StatusCode
    } catch {
        if ($_.Exception.Response) { return [int]$_.Exception.Response.StatusCode }
        return 0
    }
}

function Wait-Http([string]$Url, [int]$Seconds) {
    $deadline = (Get-Date).AddSeconds($Seconds)
    while ((Get-Date) -lt $deadline) {
        if ((Test-Http $Url) -eq 200) { return $true }
        Start-Sleep -Seconds 2
    }
    return $false
}

function Test-ModelReady([string]$Url) {
    if (Test-Placeholder $env:MODEL_REVISION) { return $false }
    try {
        $probe = Invoke-RestMethod -Uri "$Url/tokenize" -Method Post -ContentType 'application/json' -Body '{"text":"a"}' -TimeoutSec 3
        return (
            $probe.model -ceq 'PE-Core-L14-336' -and $probe.revision -ceq $env:MODEL_REVISION -and
            ($probe.tokenCount -is [int] -or $probe.tokenCount -is [long]) -and
            $probe.tokenCount -ge 2 -and $probe.tokenCount -le 32
        )
    } catch { return $false }
}

function Wait-ModelReady([string]$Url, [int]$Seconds) {
    $deadline = (Get-Date).AddSeconds($Seconds)
    while ((Get-Date) -lt $deadline) {
        if (Test-ModelReady $Url) { return $true }
        Start-Sleep -Seconds 2
    }
    return $false
}

function Get-PidFile([string]$Name) { Join-Path $RunDir "$Name.json" }

function Get-OwnedProcess([string]$Name) {
    # Trả tiến trình nếu PID trong tệp còn sống VÀ thời điểm start khớp (tránh nhầm PID tái sử dụng).
    $file = Get-PidFile $Name
    if (-not (Test-Path $file)) { return $null }
    $record = Get-Content $file -Raw | ConvertFrom-Json
    $process = Get-Process -Id $record.pid -ErrorAction SilentlyContinue
    if ($null -eq $process) { return $null }
    try { $started = $process.StartTime.ToUniversalTime().ToString('o') } catch { return $null }
    if ($started -ne $record.startTimeUtc) { return $null }
    return $process
}

function Start-Owned([string]$Name, [string]$FilePath, [string[]]$Arguments, [string]$WorkDir) {
    $existing = Get-OwnedProcess $Name
    if ($existing) { Write-Step "$Name đã chạy (PID $($existing.Id)), không mở bản trùng."; return $existing }
    New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
    $process = Start-Process -FilePath $FilePath -ArgumentList $Arguments -WorkingDirectory $WorkDir `
        -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $LogDir "$Name.out.log") -RedirectStandardError (Join-Path $LogDir "$Name.err.log")
    Start-Sleep -Milliseconds 500
    $record = [ordered]@{
        pid = $process.Id
        startTimeUtc = $process.StartTime.ToUniversalTime().ToString('o')
        profile = $Profile
        command = "$FilePath $($Arguments -join ' ')"
    }
    $record | ConvertTo-Json | Set-Content -Path (Get-PidFile $Name) -Encoding UTF8
    Write-Step "Đã mở $Name (PID $($process.Id)); log: demo\private\run\logs\$Name.*.log"
    return $process
}

function Stop-Owned([string]$Name) {
    $process = Get-OwnedProcess $Name
    if ($process) {
        Stop-Process -Id $process.Id
        Write-Step "Đã dừng $Name (PID $($process.Id))."
    } else {
        Write-Step "$Name không có tiến trình do script mở."
    }
    Remove-Item -LiteralPath (Get-PidFile $Name) -ErrorAction SilentlyContinue
}

# ----------------------------------------------------------------------------- Stop / Status
if ($Stop) {
    foreach ($name in @('ngrok', 'worker', 'api', 'model')) { Stop-Owned $name }
    exit 0
}
if ($Status) {
    foreach ($name in @('model', 'api', 'worker', 'ngrok')) {
        $process = Get-OwnedProcess $name
        if ($process) { Write-Step "${name}: PID $($process.Id)" } else { Write-Step "${name}: không chạy (bởi script)" }
    }
    Write-Step "model /tokenize khớp MODEL_REVISION: $(Test-ModelReady $ModelUrl)"
    Write-Step "api /health/ready: HTTP $(Test-Http "$ApiUrl/health/ready")"
    $statusFile = Join-Path $Root 'services\worker\.run\worker-status.json'
    if (Test-Path $statusFile) { Write-Step "worker: $(Get-Content $statusFile -Raw)" }
    exit 0
}

# ----------------------------------------------------------------------------- Điều kiện trước
Write-Step "Profile $Profile; repo $Root"
$envFile = Join-Path $Root '.env'
if (-not (Test-Path $envFile)) {
    Add-Problem '.env chưa có ở gốc repo (sao từ .env.example rồi điền giá trị thật).'
} else {
    $loaded = @(Import-DotEnv $envFile)
    Write-Step "Đã nạp .env ($($loaded.Count) biến; không in giá trị)."
}
$env:APP_ENV = $Profile

$required = @('SUPABASE_URL', 'SUPABASE_SERVICE_ROLE_KEY', 'MODEL_SERVICE_URL', 'MODEL_CHECKPOINT', 'MODEL_REVISION')
if ($Profile -eq 'test') { $required += 'TEST_DATABASE_URL' } else { $required += @('DATABASE_URL', 'DATABASE_SSL_ROOT_CERT') }
foreach ($name in $required) {
    if (Test-Placeholder ([Environment]::GetEnvironmentVariable($name, 'Process'))) { Add-Problem "Biến $name trống hoặc còn giá trị mẫu." }
}
if ($Profile -eq 'live' -and $env:DATABASE_SSL_ROOT_CERT) {
    $cert = $env:DATABASE_SSL_ROOT_CERT
    if (-not [System.IO.Path]::IsPathRooted($cert)) { $cert = Join-Path $Root $cert }
    if (-not (Test-Path $cert)) { Add-Problem 'Không thấy tệp CA tại DATABASE_SSL_ROOT_CERT.' }
}
if ($env:MODEL_SERVICE_URL -and $env:MODEL_SERVICE_URL -notmatch '^http://(127\.0\.0\.1|localhost):') {
    Add-Problem 'MODEL_SERVICE_URL phải là loopback; không mở cổng 8002 ra ngoài.'
}
if (-not (Test-Path (Join-Path $Root 'services\backend\api\main.py'))) { Add-Problem 'Chưa có services\backend\api\main.py (nền Backend của Cương chưa có trên nhánh này).' }
if (-not (Test-Path $Py.backend)) { Add-Problem 'Chưa có services\backend\.venv (chạy bootstrap.ps1 của Cương).' }
if (-not (Test-Path $Py.worker)) { Add-Problem 'Chưa có services\worker\.venv (xem services\worker\README.md).' }
if (-not $SkipModel) {
    if (-not (Test-Path $Py.model)) { Add-Problem 'Chưa có services\model\.venv (dịch vụ mô hình của Huy).' }
    if ($ModelApp -eq 'server:app' -and -not (Test-Path (Join-Path $Root 'services\model\server.py'))) { Add-Problem 'Chưa có services\model\server.py của Huy trong working tree.' }
}
if ($OpenTunnel) {
    if ($Profile -ne 'live') { Add-Problem '-OpenTunnel chỉ dùng với -Profile live.' }
    if (Test-Placeholder $env:NGROK_DOMAIN) { Add-Problem 'NGROK_DOMAIN chưa cấu hình.' }
    if (-not (Get-Command ngrok -ErrorAction SilentlyContinue)) { Add-Problem 'Không thấy ngrok trong PATH.' }
}

# Kiểm chỉ đọc DB/migration 003/bucket/model/Paddle bằng worker (không in bí mật).
if (Test-Path $Py.worker) {
    Write-Step 'Preflight DB/Storage/model/OCR (chỉ đọc)...'
    $preflight = & $Py.worker -m image_worker preflight 2>$null
    $report = $null
    try { $report = ($preflight -join "`n") | ConvertFrom-Json } catch { Add-Problem 'Preflight của worker không trả JSON.' }
    if ($report) {
        foreach ($part in @('database', 'storage', 'model', 'ocr')) {
            $item = $report.$part
            $mark = if ($item.ok) { 'OK ' } else { 'LỖI' }
            Write-Step "  $mark ${part}: $($item.detail)"
        }
        if (-not $report.database.ok) { Add-Problem 'DB chưa sẵn sàng hoặc thiếu migration 003.' }
        if (-not $report.storage.ok) { Add-Problem 'Bucket chưa xác nhận riêng tư.' }
        if (-not $report.ocr.ok) { Add-Problem 'PaddleOCR chưa cài trong .venv worker.' }
    }
}

if ($DryRun) {
    if ($Problems.Count -eq 0) { Write-Step 'DryRun: đủ điều kiện để khởi động.'; exit 0 }
    Write-Step "DryRun: còn $($Problems.Count) điều kiện chưa đạt."; exit 2
}
if ($Problems.Count -gt 0) { Write-Step 'Dừng: chưa đủ điều kiện, không khởi động tiến trình nào.'; exit 2 }

# ----------------------------------------------------------------------------- Khởi động
New-Item -ItemType Directory -Force -Path $RunDir | Out-Null

if ($SkipModel) {
    Write-Step 'Bỏ qua dịch vụ mô hình theo -SkipModel: worker KHÔNG được khởi động (bước EMBEDDING sẽ lỗi).'
} elseif (Test-ModelReady $ModelUrl) {
    Write-Step 'Dịch vụ mô hình đã sẵn sàng ở 127.0.0.1:8002 (không mở bản mới).'
} else {
    if ((Test-Http "$ModelUrl/tokenize") -ne 0 -and -not (Get-OwnedProcess 'model')) {
        Write-Step 'Cổng 8002 đang có tiến trình không do script mở; dừng để tránh chạy trùng.'; exit 3
    }
    Start-Owned 'model' $Py.model @('-m', 'uvicorn', $ModelApp, '--host', '127.0.0.1', '--port', '8002', '--workers', '1') (Join-Path $Root 'services\model') | Out-Null
    Write-Step "Chờ model nạp checkpoint (tối đa $ModelReadySeconds s)..."
    if (-not (Wait-ModelReady $ModelUrl $ModelReadySeconds)) { Write-Step 'Model chưa ready; xem log model và dừng.'; exit 4 }
}

if ((Test-Http "$ApiUrl/health/live") -eq 200 -and -not (Get-OwnedProcess 'api')) {
    Write-Step 'Cổng 8000 đang có API không do script mở; không mở bản trùng.'
} else {
    Start-Owned 'api' $Py.backend @('-m', 'uvicorn', 'api.main:app', '--host', '127.0.0.1', '--port', '8000', '--workers', '1') (Join-Path $Root 'services\backend') | Out-Null
}
if (-not (Wait-Http "$ApiUrl/health/ready" $ApiReadySeconds)) { Write-Step 'API chưa ready (/health/ready); xem log api.'; exit 5 }
Write-Step 'API sẵn sàng tại 127.0.0.1:8000.'

if (-not $SkipModel) {
    Start-Owned 'worker' $Py.worker @('-m', 'image_worker', 'run') (Join-Path $Root 'services\worker') | Out-Null
    $statusFile = Join-Path $Root 'services\worker\.run\worker-status.json'
    $deadline = (Get-Date).AddSeconds(120)  # Lần đầu PaddleOCR có thể mất thời gian nạp.
    $running = $false
    while ((Get-Date) -lt $deadline -and -not $running) {
        Start-Sleep -Seconds 3
        if (Test-Path $statusFile) {
            $state = (Get-Content $statusFile -Raw | ConvertFrom-Json).state
            $running = $state -eq 'running'
        }
        if (-not (Get-OwnedProcess 'worker')) { Write-Step 'Worker đã thoát; xem demo\private\run\logs\worker.err.log.'; exit 6 }
    }
    if ($running) { Write-Step 'Worker đang chạy.' } else { Write-Step 'Worker chưa báo running sau 120 s; kiểm tra log.' }
}

if ($OpenTunnel) {
    # Chỉ chuyển tiếp cổng API 8000; authtoken nằm trong cấu hình ngrok, không truyền qua dòng lệnh.
    Start-Owned 'ngrok' (Get-Command ngrok).Source @('http', '--url', "https://$($env:NGROK_DOMAIN)", '8000', '--log', 'stdout') $Root | Out-Null
    Start-Sleep -Seconds 3
    $code = Test-Http "https://$($env:NGROK_DOMAIN)/health/live" 10
    Write-Step "ngrok -> /health/live: HTTP $code"
} else {
    Write-Step 'Không mở tunnel (thiếu -OpenTunnel).'
}
Write-Step 'Xong. Dừng bằng: .\scripts\demo\start.ps1 -Profile <profile> -Stop'
