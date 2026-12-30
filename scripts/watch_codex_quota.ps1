[CmdletBinding(DefaultParameterSetName = 'Status')]
param(
    [Parameter(ParameterSetName = 'Status')]
    [switch]$Status,
    [Parameter(ParameterSetName = 'SelfTest', Mandatory = $true)]
    [switch]$SelfTest,
    [Parameter(ParameterSetName = 'Daemon', Mandatory = $true)]
    [switch]$Daemon,
    [ValidateRange(1, 2147483647)]
    [int]$PollSeconds = 180,
    [ValidateRange(0, 100)]
    [double]$FallbackThreshold = 10,
    [ValidateRange(0, 100)]
    [double]$RecoverThreshold = 25,
    [ValidateNotNullOrEmpty()]
    [string]$LogFile,
    [Parameter(ParameterSetName = 'Daemon')]
    [ValidateRange(1, 2147483647)]
    [int]$MaxCycles
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if (-not $PSBoundParameters.ContainsKey('LogFile')) {
    $LogFile = Join-Path (Split-Path -Parent $PSScriptRoot) 'state\quota_watchdog.log'
}
if ($RecoverThreshold -lt $FallbackThreshold) {
    throw 'RecoverThreshold must be at least FallbackThreshold.'
}
$command = 'status'
if ($SelfTest) { $command = 'selftest' }
if ($Daemon) { $command = 'daemon' }
$python = (Get-Command python -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$culture = [System.Globalization.CultureInfo]::InvariantCulture
$cliArgs = @(
    '-u', (Join-Path $PSScriptRoot 'codex_quota_orchestrator.py'), $command,
    '--poll-sec', $PollSeconds.ToString($culture),
    '--fallback-threshold-pct', $FallbackThreshold.ToString($culture),
    '--recover-threshold-pct', $RecoverThreshold.ToString($culture)
)
if ($PSBoundParameters.ContainsKey('MaxCycles')) {
    $cliArgs += @('--max-cycles', $MaxCycles.ToString($culture))
}
# Let the daemon append each record immediately, including while stdout is redirected.
if ($Daemon) {
    $cliArgs += @('--log-file', $LogFile)
    & $python @cliArgs
    exit $LASTEXITCODE
}
if ($PSBoundParameters.ContainsKey('LogFile')) {
    $target = [System.IO.Path]::GetFullPath($LogFile)
    [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($target))
    & $python @cliArgs | ForEach-Object {
        Add-Content -LiteralPath $target -Value ("{0:o} {1}" -f (Get-Date), $_) -Encoding UTF8
        Write-Output $_
    }
} else {
    & $python @cliArgs
}
exit $LASTEXITCODE
