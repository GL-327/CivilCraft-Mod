<#
Runs a command on its own Win32 desktop, so any window it opens (the Minecraft test client) never
shows up on the desktop you are working on and cannot take keyboard or mouse focus.

    tools\run-hidden.ps1 -Command '.\gradlew.bat --no-daemon --console=plain runClientGameTest'

Output goes to -Log (default build\hidden-desktop.log). The exit code is the command's exit code,
or 124 if it ran past -TimeoutSeconds. Child processes inherit the desktop, which is why the Gradle
daemon must be off: an already running daemon lives on your normal desktop and would start the game there.
Everything started here sits in one job object and dies with this script, so nothing invisible is left behind.

It waits up to -WaitMinutes until -NeedGB of memory is free before it starts anything. While it runs it gives way: when the
PC has next to no memory left for ten seconds, whoever took it, this run is stopped with exit code 125 before Windows comes down.
#>
param(
	[Parameter(Mandatory = $true)][string] $Command,
	[string] $WorkingDirectory = (Get-Location).Path,
	[string] $Log = "build\hidden-desktop.log",
	[string] $Desktop = "CivilCraftTest",
	[int] $TimeoutSeconds = 1800,
	[double] $NeedGB = 0,
	[int] $WaitMinutes = 30
)

$ErrorActionPreference = 'Stop'

Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Text;

public static class HiddenDesktop
{
	[StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
	struct STARTUPINFO
	{
		public int cb;
		public string lpReserved;
		public string lpDesktop;
		public string lpTitle;
		public int dwX, dwY, dwXSize, dwYSize, dwXCountChars, dwYCountChars, dwFillAttribute, dwFlags;
		public short wShowWindow, cbReserved2;
		public IntPtr lpReserved2, hStdInput, hStdOutput, hStdError;
	}

	[StructLayout(LayoutKind.Sequential)]
	struct PROCESS_INFORMATION
	{
		public IntPtr hProcess, hThread;
		public int dwProcessId, dwThreadId;
	}

	[StructLayout(LayoutKind.Sequential)]
	struct JOBOBJECT_BASIC_LIMIT_INFORMATION
	{
		public long PerProcessUserTimeLimit, PerJobUserTimeLimit;
		public uint LimitFlags;
		public UIntPtr MinimumWorkingSetSize, MaximumWorkingSetSize;
		public uint ActiveProcessLimit;
		public UIntPtr Affinity;
		public uint PriorityClass, SchedulingClass;
	}

	[StructLayout(LayoutKind.Sequential)]
	struct IO_COUNTERS
	{
		public ulong ReadOperations, WriteOperations, OtherOperations, ReadBytes, WriteBytes, OtherBytes;
	}

	[StructLayout(LayoutKind.Sequential)]
	struct JOBOBJECT_EXTENDED_LIMIT_INFORMATION
	{
		public JOBOBJECT_BASIC_LIMIT_INFORMATION Basic;
		public IO_COUNTERS Io;
		public UIntPtr ProcessMemoryLimit, JobMemoryLimit, PeakProcessMemoryUsed, PeakJobMemoryUsed;
	}

	const uint GENERIC_ALL = 0x10000000;
	const uint CREATE_SUSPENDED = 0x4;
	const uint CREATE_NO_WINDOW = 0x08000000;
	const uint KILL_ON_JOB_CLOSE = 0x2000;
	const int ExtendedLimitInformation = 9;
	const uint WAIT_TIMEOUT = 0x102;

	[DllImport("user32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
	static extern IntPtr CreateDesktopW(string name, IntPtr device, IntPtr devmode, int flags, uint access, IntPtr security);

	[DllImport("user32.dll", SetLastError = true)]
	static extern bool CloseDesktop(IntPtr desktop);

	[DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
	static extern bool CreateProcessW(string app, StringBuilder commandLine, IntPtr processAttributes, IntPtr threadAttributes,
		bool inheritHandles, uint flags, IntPtr environment, string workingDirectory, ref STARTUPINFO startup, out PROCESS_INFORMATION info);

	[DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
	static extern IntPtr CreateJobObjectW(IntPtr attributes, string name);

	[DllImport("kernel32.dll", SetLastError = true)]
	static extern bool SetInformationJobObject(IntPtr job, int infoClass, ref JOBOBJECT_EXTENDED_LIMIT_INFORMATION info, int length);

	[DllImport("kernel32.dll", SetLastError = true)]
	static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);

	[DllImport("kernel32.dll", SetLastError = true)]
	static extern bool TerminateJobObject(IntPtr job, uint exitCode);

	[DllImport("kernel32.dll", SetLastError = true)]
	static extern uint ResumeThread(IntPtr thread);

	[DllImport("kernel32.dll", SetLastError = true)]
	static extern uint WaitForSingleObject(IntPtr handle, uint milliseconds);

	[DllImport("kernel32.dll", SetLastError = true)]
	static extern bool GetExitCodeProcess(IntPtr process, out uint exitCode);

	[DllImport("kernel32.dll", SetLastError = true)]
	static extern bool CloseHandle(IntPtr handle);

	[StructLayout(LayoutKind.Sequential)]
	struct MEMORYSTATUSEX
	{
		public uint dwLength, dwMemoryLoad;
		public ulong ullTotalPhys, ullAvailPhys, ullTotalPageFile, ullAvailPageFile, ullTotalVirtual, ullAvailVirtual, ullAvailExtendedVirtual;
	}

	[DllImport("kernel32.dll", SetLastError = true)]
	static extern bool GlobalMemoryStatusEx(ref MEMORYSTATUSEX status);

	const double GB = 1024.0 * 1024 * 1024;

	static MEMORYSTATUSEX Memory()
	{
		MEMORYSTATUSEX now = new MEMORYSTATUSEX();
		now.dwLength = (uint) Marshal.SizeOf(typeof(MEMORYSTATUSEX));
		GlobalMemoryStatusEx(ref now);
		return now;
	}

	public static double FreeGB()
	{
		return Memory().ullAvailPhys / GB;
	}

	/** Next to nothing left to hand out. Windows lets its page file grow to three times the memory, so the promises it can still make are counted against that. */
	static bool Short()
	{
		MEMORYSTATUSEX now = Memory();
		double promised = (now.ullTotalPageFile - now.ullAvailPageFile) / GB, most = 4 * now.ullTotalPhys / GB;
		return now.ullAvailPhys / GB < 0.6 || promised > most - 14;
	}

	static void Check(bool ok, string what)
	{
		if (!ok) throw new Win32Exception(Marshal.GetLastWin32Error(), what + " failed");
	}

	public static int Run(string desktopName, string commandLine, string workingDirectory, int timeoutMs)
	{
		IntPtr desktop = CreateDesktopW(desktopName, IntPtr.Zero, IntPtr.Zero, 0, GENERIC_ALL, IntPtr.Zero);
		Check(desktop != IntPtr.Zero, "CreateDesktop");
		IntPtr job = CreateJobObjectW(IntPtr.Zero, null);
		Check(job != IntPtr.Zero, "CreateJobObject");

		try
		{
			JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits = new JOBOBJECT_EXTENDED_LIMIT_INFORMATION();
			limits.Basic.LimitFlags = KILL_ON_JOB_CLOSE;
			Check(SetInformationJobObject(job, ExtendedLimitInformation, ref limits, Marshal.SizeOf(typeof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION))), "SetInformationJobObject");

			STARTUPINFO startup = new STARTUPINFO();
			startup.cb = Marshal.SizeOf(typeof(STARTUPINFO));
			startup.lpDesktop = "WinSta0\\" + desktopName;

			// Started suspended so the process is inside the job before it can spawn anything.
			PROCESS_INFORMATION info;
			Check(CreateProcessW(null, new StringBuilder(commandLine), IntPtr.Zero, IntPtr.Zero, false,
				CREATE_SUSPENDED | CREATE_NO_WINDOW, IntPtr.Zero, workingDirectory, ref startup, out info), "CreateProcess");

			try
			{
				Check(AssignProcessToJobObject(job, info.hProcess), "AssignProcessToJobObject");
				ResumeThread(info.hThread);

				DateTime end = DateTime.UtcNow.AddMilliseconds(timeoutMs);
				int tight = 0;
				while (WaitForSingleObject(info.hProcess, 1000) == WAIT_TIMEOUT)
				{
					tight = Short() ? tight + 1 : 0;
					uint why = DateTime.UtcNow > end ? 124u : tight >= 10 ? 125u : 0u;
					if (why == 0) continue;
					TerminateJobObject(job, why);
					return (int) why;
				}

				uint exitCode;
				Check(GetExitCodeProcess(info.hProcess, out exitCode), "GetExitCodeProcess");
				return (int) exitCode;
			}
			finally
			{
				CloseHandle(info.hThread);
				CloseHandle(info.hProcess);
			}
		}
		finally
		{
			CloseHandle(job);
			CloseDesktop(desktop);
		}
	}
}
'@

$workDir = (Resolve-Path $WorkingDirectory).Path
$logPath = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine($workDir, $Log))
New-Item -ItemType Directory -Force -Path (Split-Path $logPath) | Out-Null

# /s makes cmd strip only the outer quotes, so the command and the log path keep their own quoting.
$commandLine = 'cmd.exe /d /s /c "' + $Command + ' > "' + $logPath + '" 2>&1"'
for ($waited = 0; [HiddenDesktop]::FreeGB() -lt $NeedGB; $waited++) {
	if ($waited -ge $WaitMinutes * 6) { Write-Host "Only $([Math]::Round([HiddenDesktop]::FreeGB(), 1)) GB of memory free after $WaitMinutes minutes, nothing was started."; exit 126 }
	Start-Sleep 10
}
$code = [HiddenDesktop]::Run($Desktop, $commandLine, $workDir, $TimeoutSeconds * 1000)

if ($code -eq 125) { Write-Host "The PC ran out of memory, so this run was stopped to give its own back." }
Write-Host "Exit code $code. Log: $logPath"
exit $code
