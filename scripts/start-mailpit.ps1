$ErrorActionPreference = 'Stop'
$executable = Join-Path $env:LOCALAPPDATA 'Heimdall\tools\mailpit\mailpit.exe'
if (-not (Test-Path -LiteralPath $executable -PathType Leaf)) {
    throw "Mailpit was not found at $executable. See docs\email-testing.md."
}

$startInfo = New-Object System.Diagnostics.ProcessStartInfo
$startInfo.FileName = $executable
$startInfo.UseShellExecute = $false
$startInfo.Arguments = '--listen 127.0.0.1:8025 --smtp 127.0.0.1:1025 --disable-version-check --allowed-hosts localhost,127.0.0.1 --smtp-allowed-recipients "^inbox@example\.invalid$" --smtp-disable-rdns'

foreach ($key in @($startInfo.EnvironmentVariables.Keys)) {
    if ($key -like 'MP_*') {
        $startInfo.EnvironmentVariables.Remove($key)
    }
}

$process = [System.Diagnostics.Process]::Start($startInfo)
try {
    $process.WaitForExit()
    if ($process.ExitCode -ne 0) {
        throw "Mailpit exited with code $($process.ExitCode)."
    }
}
finally {
    $process.Dispose()
}
