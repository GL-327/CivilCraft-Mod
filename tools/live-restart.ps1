<#
Restarts a server after a countdown and waits for it to come back.

    tools\live-restart.ps1 -Port 25699 -Minutes 1 -StartCommand '.\start-server.bat' -Console run\server-2.0-test\cmd.txt

Say /cca restart N in the game yourself when you have no console file: the countdown and the stop are the mod's work, and this script
only waits for the port to close and then runs the start command. With -Console it also types the command for you.
It never touches the real server by itself: pass the real server's port and start command only when the owner has said go.
#>
param(
	[Parameter(Mandatory = $true)][int] $Port,
	[Parameter(Mandatory = $true)][string] $StartCommand,
	[int] $Minutes = 5,
	[string] $Console = '',
	[string] $WorkingDirectory = (Get-Location).Path,
	[int] $StopTimeoutSeconds = 900,
	[int] $StartTimeoutSeconds = 240
)

$ErrorActionPreference = 'Stop'

function Test-Listening([int] $p) {
	return $null -ne (Get-NetTCPConnection -State Listen -LocalPort $p -ErrorAction SilentlyContinue)
}

if (-not (Test-Listening $Port)) {
	throw "Nothing listens on port $Port, so there is nothing to restart. Start it with the start command instead."
}
if ($Console -ne '') {
	Add-Content -Path $Console -Value "cca restart $Minutes"
	Write-Host "Asked the server to restart in $Minutes minutes."
} else {
	Write-Host "Say /cca restart $Minutes in the game now. Waiting for the port to close."
}
$deadline = (Get-Date).AddSeconds($StopTimeoutSeconds)
while (Test-Listening $Port) {
	if ((Get-Date) -gt $deadline) { throw "The server was still up after $StopTimeoutSeconds seconds. Nothing was started." }
	Start-Sleep -Seconds 2
}
Write-Host "Port $Port is closed. Starting again."
Start-Sleep -Seconds 3
Start-Process -FilePath 'powershell' -ArgumentList '-NoProfile', '-Command', $StartCommand -WorkingDirectory $WorkingDirectory -WindowStyle Hidden
$deadline = (Get-Date).AddSeconds($StartTimeoutSeconds)
while (-not (Test-Listening $Port)) {
	if ((Get-Date) -gt $deadline) { throw "The server did not come back within $StartTimeoutSeconds seconds. Read its log." }
	Start-Sleep -Seconds 2
}
Write-Host "Port $Port is listening again."
