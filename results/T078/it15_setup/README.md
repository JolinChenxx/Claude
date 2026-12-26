# T078 r3 it15 PLUTO setup archive

Read-only archive of the setup for the production reference run at `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15`.

## Run provenance

- Run config: `D:\sim_runs\T078_it12_r3.yaml`.
- PLUTO executable: `D:\sim_tools\pluto_lip\build_v1x9\mpi\pluto.exe`.
- PLUTO source checkout recorded by the T078 gate report: `D:\sim_tools\T078_fix_91561`, commit `91561f303b63a2399aac9665ebacfe71a0d03278`.
- PLUTO version from the run logs: 4.4-patch4 (Jun 2026).
- `definitions.h` archived from the MPI build directory beside the configured executable: `D:\sim_tools\pluto_lip\build_v1x9\mpi\definitions.h`.
- MPI size: 16 ranks; decomposition: `-dec 16 1` (recorded in the T078 v1x9 gate report).
- Solver wall time: 17,817 seconds (4 h 57 min 57 s), from `convergence_check.json`.

The source setup files (`pluto.ini`, `definitions.h`, `lip_tables/crater.txt`, and `grid.out`) were copied byte-for-byte; SHA-256 hashes were checked against the originals. `restart_dbl_listing.txt` and `lip_tables_listing.txt` are inventories only; restart and double-precision output data were not copied.
