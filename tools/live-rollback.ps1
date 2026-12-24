<#
Puts a server back on the commit it ran before the last tools\live-deploy.ps1. Without -Go it only prints what it would do.

    tools\live-rollback.ps1 -Checkout .gradle\test-checkout -ServerDir run\server -Port 25677 -StartCommand '.\start-clean-server.bat' [-RestoreData] [-Go]

Saves are safe to keep: every file records its data version and a build that meets a newer one keeps a copy first. Restore the data
only if a migration ran and the old build cannot read what it wrote: -RestoreData copies the newest backup folder back over world\civilcraft.
#>
param(
	[Parameter(Mandatory = $true)][string] $Checkout,
	[Parameter(Mandatory = $true)][string] $ServerDir,
	[Parameter(Mandatory = $true)][int] $Port,
	[Parameter(Mandatory = $true)][string] $StartCommand,
	[int] $Minutes = 2,
	[switch] $RestoreData,
	[switch] $Go
)

$ErrorActionPreference = 'Stop'
$notes = Join-Path $ServerDir 'live-deploy-previous.txt'
if (-not (Test-Path $notes)) { throw "There is no $notes, so there is no earlier commit to go back to." }
$previous = (Get-Content $notes).Trim()
$latest = Get-ChildItem (Join-Path $ServerDir 'backups') -Directory -Filter 'live-*' -ErrorAction SilentlyContinue | Sort-Object Name | Select-Object -Last 1

function Step([string] $text) { Write-Host ("[{0}] {1}" -f $(if ($Go) { 'do' } else { 'plan' }), $text) }
Step "move $Checkout back to $previous"
Step "restart through /cca restart in $Minutes minutes and start again"
if ($RestoreData) { Step ("copy " + $(if ($latest) { $latest.FullName } else { 'no backup found' }) + " back over world\civilcraft after the stop") }
if (-not $Go) { Write-Host 'That was the plan. Add -Go to run it.'; return }

if ($RestoreData -and -not $latest) { throw 'No backup folder to restore from.' }
& git -C $Checkout checkout --detach $previous
if ($LASTEXITCODE -ne 0) { throw "Could not move $Checkout to $previous." }
$console = Join-Path $ServerDir 'cmd.txt'
& (Join-Path $PSScriptRoot 'live-restart.ps1') -Port $Port -Minutes $Minutes -StartCommand "if ('$RestoreData' -eq 'True') { robocopy '$($latest.FullName)\civilcraft' '$ServerDir\world\civilcraft' /E /NFL /NDL /NJH /NJS | Out-Null }; $StartCommand" -WorkingDirectory (Split-Path $ServerDir -Parent) -Console $(if (Test-Path $console) { $console } else { '' })
