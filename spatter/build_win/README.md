# Native Windows build of the spatter VOF case (alternative to the MSYS2/POSIX build)
`_crown_win.c` is generated from `spatter/crown.c` at the commit shown in git log. Basilisk is not needed on Windows.
- Install (MSYS2): `pacman -S --noconfirm mingw-w64-ucrt-x86_64-gcc`
- Build in the **UCRT64** shell: `gcc -std=gnu99 -O2 -fopenmp _crown_win.c -o crown_win.exe -lm`
- Same command-line interface as crown.c. Run the T092 smoke gates (a), (b), (c) with it.
- Regenerate this file whenever crown.c changes (Claude does it in the cloud).
