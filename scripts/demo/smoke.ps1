[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('test','live')][string]$Profile,
    [Parameter(Mandatory)][string]$BaseUrl,
    [Parameter(Mandatory)][string]$Image,
    [Parameter(Mandatory)][string]$Ocr,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$scriptFile = Join-Path $PSScriptRoot '../../tests/e2e/smoke.py'
& $Python $scriptFile --profile $Profile --base $BaseUrl --image $Image --ocr $Ocr
exit $LASTEXITCODE
