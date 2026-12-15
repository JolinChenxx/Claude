# T095 diagnostics — 2026-12-15

- Previous `wsl --install -d Ubuntu-24.04 --no-launch` attempt: exit code `1`; transcript at `D:\sim_tools\T095\wsl-install.log`, exit code at `wsl-install.exitcode`. The transcript contains garbled/localized native error text (`wsl.exe : 蚫\O厤鰁`) wrapped as PowerShell `NativeCommandError`; it is not a clear Store/download diagnostic.
- OS: Windows 11 Pro, version 10.0.22631, build 22631, x64.
- `systeminfo` Hyper-V Requirements: VM Monitor Mode Extensions: Yes; Virtualization Enabled In Firmware: Yes; Second Level Address Translation: Yes; Data Execution Prevention Available: Yes. No “A hypervisor has been detected” line. CPU firmware virtualization flags also all report True.
- `wsl.exe`: `C:\Windows\System32\wsl.exe`; file/product version `10.0.22621.1 (WinBuild.160101.0800)`. `wsl --version` and `wsl --status` print usage; `wsl -l -v` prints usage and exits 1. Help includes `--web-download`, so next attempt will use that path.
- winget: `C:\Users\jun\AppData\Local\Microsoft\WindowsApps\winget.exe`, version `v1.30.320`.
- Microsoft Store is installed: `Microsoft.WindowsStore` version `22611.1401.10.0`.
- Unelevated DISM feature-state queries failed with Error 740 (elevation required); the elevated retry step will log feature states before attempting install.

**Diagnosis/action:** BIOS virtualization is enabled and all Hyper-V hardware requirements pass; firmware is not the blocker. The inbox WSL executable is old. Retrying with `--web-download` is the most targeted fix; feature enablement will be determined from the elevated DISM query. Full diagnostic transcript: `D:\sim_tools\T095\T095-diag.txt`.
