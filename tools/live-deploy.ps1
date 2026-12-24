<#
Moves a server to a commit by the lightest way that fits. Without -Go it only prints what it would do.

    tools\live-deploy.ps1 -Commit abc1234 -Checkout .gradle\test-checkout -ServerDir run\server -Port 25677 -StartCommand '.\start-clean-server.bat' [-Go]

Steps: the tests must pass on the commit, the world and player files are copied (only what changed since the last copy), the current
commit is written down for the rollback, the checkout moves to the new commit, the server restarts through /cca restart and the log is
read for errors afterwards. Rule: never during a boss fight, siege, war or election count, and never without the owner saying go.
#>
param(
	[Parameter(Mandatory = $true)][string] $Commit,
	[Parameter(Mandatory = $true)][string] $Checkout,
	[Parameter(Mandatory = $true)][string] $ServerDir,
	[Parameter(Mandatory = $true)][int] $Port,
	[Parameter(Mandatory = $true)][string] $StartCommand,
	[string] $Source = (Get-Location).Path,
	[int] $Minutes = 5,
	[switch] $Go
)

$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$notes = Join-Path $ServerDir 'live-deploy-previous.txt'
$backup = Join-Path $ServerDir "backups\live-$stamp"

function Step([string] $text) { Write-Host ("[{0}] {1}" -f $(if ($Go) { 'do' } else { 'plan' }), $text) }

# Who is on: read the join and leave lines of the log, newest state wins.
$log = Join-Path $ServerDir 'logs\latest.log'
$online = @{}
if (Test-Path $log) {
	foreach ($line in Get-Content $log) {
		if ($line -match ': (\S+) joined the game') { $online[$Matches[1]] = $true }
		elseif ($line -match ': (\S+) left the game') { $online.Remove($Matches[1]) }
	}
}
Write-Host ("Online now: " + $(if ($online.Count -eq 0) { 'nobody' } else { ($online.Keys -join ', ') }))

& git -C $Source cat-file -e "$Commit^{commit}"
if ($LASTEXITCODE -ne 0) { throw "There is no commit $Commit in $Source." }

Step "run the tests on $Commit with the alternate build output (never into build/ under a running server)"
Step "copy world\civilcraft and the player data to $backup (robocopy skips what has not changed since the last copy)"
Step "write the current commit of $Checkout to $notes for the rollback"
Step "move $Checkout to $Commit"
Step "ask the server to restart in $Minutes minutes, wait for port $Port to close, run '$StartCommand' and wait for it to listen"
Step "read the first minute of the new log for errors"
if (-not $Go) { Write-Host 'That was the plan. Add -Go to run it.'; return }

Push-Location $Source
try {
	& git checkout --detach $Commit
	& .\gradlew.bat --init-script tools/alt-build.gradle compileJava compileGametestJava test
	if ($LASTEXITCODE -ne 0) { throw 'The tests failed. Nothing was changed on the server.' }
} finally { Pop-Location }

New-Item -ItemType Directory -Force -Path $backup | Out-Null
& robocopy (Join-Path $ServerDir 'world\civilcraft') (Join-Path $backup 'civilcraft') /E /XO /NFL /NDL /NJH /NJS | Out-Null
if ($LASTEXITCODE -ge 8) { throw 'The backup copy failed. Nothing was changed on the server.' }

$previous = (& git -C $Checkout rev-parse HEAD).Trim()
Set-Content -Path $notes -Value $previous
& git -C $Checkout checkout --detach $Commit
if ($LASTEXITCODE -ne 0) { throw "Could not move $Checkout to $Commit. The previous commit is in $notes." }

$console = Join-Path $ServerDir 'cmd.txt'
& (Join-Path $PSScriptRoot 'live-restart.ps1') -Port $Port -Minutes $Minutes -StartCommand $StartCommand -WorkingDirectory (Split-Path $ServerDir -Parent) -Console $(if (Test-Path $console) { $console } else { '' })

Start-Sleep -Seconds 60
$errors = Select-String -Path $log -Pattern 'ERROR|Exception' | Select-Object -First 10
if ($errors) { Write-Warning 'The new log has errors. Read it, and run tools\live-rollback.ps1 if they are real.'; $errors | ForEach-Object { $_.Line } } else { Write-Host 'No errors in the first minute.' }
