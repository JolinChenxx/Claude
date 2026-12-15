# T095 WSL diagnostics (read-only follow-up)

Collected 2026-12-15 18:16 +08:00. No install, DISM modification, or reboot was performed in this follow-up.

## 1. Install output

Files in `D:\sim_tools\T095` include `wsl-install.log` (652 bytes) and `wsl-install.exitcode` (`1`) from the previous `wsl --install -d Ubuntu-24.04 --no-launch` attempt. The decoded transcript is PowerShell's wrapped native error; the first error text is garbled/localized in the captured file:

```text
wsl.exe : 蚫\O厤鰁
所在位置 行:1 字符: 1
+ & "$env:SystemRoot\System32\wsl.exe" --install -d Ubuntu-24.04 --no-l ...
+ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : NotSpecified: (蚫\O厤鰁:String) [], RemoteException
    + FullyQualifiedErrorId : NativeCommandError
```

No `install2.log`, `install2.exitcode`, or elevated DISM feature logs exist. Therefore the later elevated web-download retry has no captured output and did not produce evidence of an install run. `wsl -l -v` still showed no installed distro at the last check.

## 2. OS

- `[System.Environment]::OSVersion`: `Microsoft Windows NT 10.0.22631.0`.
- `Get-ComputerInfo -Property OsName,OsVersion,OsBuildNumber,WindowsEditionId`: Windows 11 Pro; `OsVersion=10.0.22631`; `OsBuildNumber=22631`; `WindowsEditionId=Professional`.
- `systeminfo`: `Microsoft Windows 11 专业版`, version `10.0.22631`, build `22631`.

## 3. Virtualization

`systeminfo` Hyper-V Requirements:

```text
VM Monitor Mode Extensions: Yes
Virtualization Enabled In Firmware: Yes
Second Level Address Translation: Yes
Data Execution Prevention Available: Yes
```

No “A hypervisor has been detected” line. CPU firmware virtualization flags also returned True. BIOS/firmware virtualization is not the apparent blocker.

## 4. WSL executable

- `(Get-Command wsl.exe).Source`: `C:\Windows\system32\wsl.exe`
- File/product version: `10.0.22621.1 (WinBuild.160101.0800)`
- `wsl --version`: exits `1`, prints the CLI usage text instead of a version (old inbox WSL command behavior).

## 5. Recent event logs

The latest 20 readable `Setup` events had no messages matching WSL, subsystem, Ubuntu, Virtual Machine Platform, or Hyper-V. No event channel matching `*Lxss*` was registered/readable. No related entries were found in this read-only check.

## 6. Store and winget

- `winget.exe` is available at `C:\Users\jun\AppData\Local\Microsoft\WindowsApps\winget.exe`, version `v1.30.320`.
- Microsoft Store package is installed: `Microsoft.WindowsStore` version `22611.1401.10.0`.

## Assessment

The firmware virtualization prerequisites pass and Store/winget are present. The inbox `wsl.exe` is old and does not support `--version`. The first install attempt's captured error is not legible enough to distinguish a Store/download problem from a disabled Windows optional feature. DISM feature-state queries previously returned Error 740 when run unelevated; this report intentionally did not retry them or modify features. No new installation was attempted in this pass.
