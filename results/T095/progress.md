# T095 progress

- WSL Ubuntu-24.04 verified, WSL2, 64 vCPU, 196 GiB available after `%UserProfile%\\.wslconfig` cap `processors=64`, `memory=200GB`.
- Installed `build-essential`, `gawk`, `flex`, and `bison` as root without passwords.
- Basilisk tarball SHA256 `ab82d30e2825e9632580b7870e6be390fab656962a1667ccc0baac27d36261a5`, matching the workstation copy.
- Prescribed `make -k qcc` exposed an upstream tarball build issue in `ast/interpreter` include resolution. A qcc executable was produced after building the AST objects, and `crown` compiled with OpenMP.
- Gate smoke run `OMP_NUM_THREADS=1 crown drive_test.bin melt_test.csv 10 100 A` completed at 100 ns in 65.41 s real time. Full reference diff was not completed in this pass.
- T095 L13 production and scaling remain pending because the gate build path needs review before launching long runs.
