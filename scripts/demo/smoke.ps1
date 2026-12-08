[CmdletBinding()]
param(
    [Parameter(Mandatory)][Alias('Profile')][ValidateSet('test','live')][string]$DemoProfile,
    [Parameter(Mandatory)][string]$BaseUrl,
    [Parameter(Mandatory)][string]$Image,
    [Parameter(Mandatory)][string]$Ocr,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$scriptFile = Join-Path $PSScriptRoot '../../tests/e2e/smoke.py'
& $Python $scriptFile --profile $DemoProfile --base $BaseUrl --image $Image --ocr $Ocr
exit $LASTEXITCODE
