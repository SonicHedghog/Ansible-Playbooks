# Shared utility functions for Windows bootstrap scripts.
# Dot-source this file at the top of each setup script:
#   . "$PSScriptRoot\lib\Common.ps1"

# ---------------------------------------------------------------------------
# Test-Command -Name <string>
# Returns $true if the named command is available on PATH.
# ---------------------------------------------------------------------------
function Test-Command {
    param([Parameter(Mandatory = $true)][string]$Name)

    return [bool](Get-Command -Name $Name -ErrorAction SilentlyContinue)
}

# ---------------------------------------------------------------------------
# Assert-CertificateExists -Path <string>
# Throws if the specified certificate file does not exist.
# ---------------------------------------------------------------------------
function Assert-CertificateExists {
    param([Parameter(Mandatory = $true)][string]$Path)

    if (-not (Test-Path -Path $Path)) {
        throw "Certificate path does not exist: $Path"
    }
}

# ---------------------------------------------------------------------------
# Set-ProxyEnvironment -Proxy <string>
# Persists HTTP_PROXY and HTTPS_PROXY as user-level environment variables.
# ---------------------------------------------------------------------------
function Set-ProxyEnvironment {
    param([Parameter(Mandatory = $true)][string]$Proxy)

    [Environment]::SetEnvironmentVariable("HTTP_PROXY", $Proxy, "User")
    [Environment]::SetEnvironmentVariable("HTTPS_PROXY", $Proxy, "User")
    Write-Host "Configured HTTP_PROXY and HTTPS_PROXY"
}

# ---------------------------------------------------------------------------
# Set-CertificateEnvironment -CertificatePath <string>
# Validates the cert file exists and persists SSL_CERT_FILE.
# ---------------------------------------------------------------------------
function Set-CertificateEnvironment {
    param([Parameter(Mandatory = $true)][string]$CertificatePath)

    Assert-CertificateExists -Path $CertificatePath
    [Environment]::SetEnvironmentVariable("SSL_CERT_FILE", $CertificatePath, "User")
    Write-Host "Configured SSL_CERT_FILE=$CertificatePath"
}
