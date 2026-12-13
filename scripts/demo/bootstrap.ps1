param(
    [Parameter(Mandatory = $true)]
    [Alias("Profile")][ValidateSet("test", "live")][string]$DemoProfile,
    [string]$Python = "python",
    [switch]$SeedAccounts,
    [switch]$EnsureBucket,
    [switch]$SkipInstall
)
$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "../..")).Path
$BackendRoot = Join-Path $RepoRoot "services/backend"
$VenvRoot = Join-Path $BackendRoot ".venv"
function Invoke-Checked([string]$Exe, [string[]]$Arguments) {
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Lệnh bootstrap thất bại (exit $LASTEXITCODE)." }
}
if (-not (Test-Path (Join-Path $RepoRoot ".env"))) {
    throw "Chưa có .env ở gốc repo. Sao .env.example và điền DB/CA trước."
}
if (-not (Test-Path $VenvRoot)) {
    Invoke-Checked $Python @("-m", "venv", $VenvRoot)
}
$VenvPython = Join-Path $VenvRoot "Scripts/python.exe"
if (-not (Test-Path $VenvPython)) { $VenvPython = Join-Path $VenvRoot "bin/python" }
$env:APP_ENV = $DemoProfile
Push-Location $RepoRoot
try {
    if (-not $SkipInstall) {
        $Package = if ($DemoProfile -eq "test") { "$BackendRoot[test]" } else { $BackendRoot }
        Invoke-Checked $VenvPython @("-m", "pip", "install", "-c", (Join-Path $BackendRoot "requirements.lock"), "-e", $Package)
    }
    Write-Host "profile=$DemoProfile; service=backend; DB target is read from .env (credentials hidden)"
    Invoke-Checked $VenvPython @("db/migrate.py", "--profile", $DemoProfile)
    Push-Location $BackendRoot
    try {
        if ($SeedAccounts) { Invoke-Checked $VenvPython @("-m", "api.auth.seed", "--profile", $DemoProfile) }
        if ($EnsureBucket) { Invoke-Checked $VenvPython @("-m", "api.core.storage_setup", "--profile", $DemoProfile) }
    } finally { Pop-Location }
    Write-Host "Bootstrap Backend hoàn tất. Worker/model có môi trường riêng do owner cung cấp."
} finally { Pop-Location }
