param(
    [string]$UvRegistry = "https://pypi.org/simple",
    [string]$Proxy = "",
    [string]$CertificatePath = "",
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"

. "$PSScriptRoot\lib\Common.ps1"

Write-Host "Starting Python tooling setup (uv)..."

if (-not $SkipInstall -and -not (Test-Command -Name "uv")) {
    Write-Host "uv is not installed. Attempting installation..."

    if (Test-Command -Name "winget") {
        winget install --id astral-sh.uv -e --accept-package-agreements --accept-source-agreements
    }
    elseif (Test-Command -Name "python") {
        python -m pip install --user uv
    }
    else {
        throw "Could not install uv automatically. Install winget or Python first."
    }
}

if (-not (Test-Command -Name "uv")) {
    Write-Warning "uv was not found in PATH after installation. Open a new terminal and rerun if needed."
}

if ($UvRegistry) {
    [Environment]::SetEnvironmentVariable("UV_INDEX_URL", $UvRegistry, "User")
    Write-Host "Configured UV_INDEX_URL=$UvRegistry"
}

if ($Proxy) {
    Set-ProxyEnvironment -Proxy $Proxy
}

if ($CertificatePath) {
    Set-CertificateEnvironment -CertificatePath $CertificatePath
}

Write-Host "Done. Restart your terminal to pick up user environment variable changes."
