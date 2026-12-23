# 23 December night runs

S1, S2 and S0 are held after both G1 shutdown checks failed. Both G3 Task Scheduler jobs have returned to Ready. Their output files remain unopened.

## W-off admission

D: free before launch is 1670004563968 bytes (about 1.67 TB). The 60 ns control is budgeted at 0.3 GB from C1's snapshot sizes and cadence. Budget 3.3 GB for each possible 800 ns W member including wall ledgers, or 6.6 GB for the pair.

W uses GCC 16.2.0, PVTE, MPI and conduction. The first build did not resolve mod_defs.h under MSYS make. The successful build used C1's explicit VPATH list in the isolated build directory, the same warning flags and MSMPI import library, and the branch Winsock link flag. Staged project source hashes match f7a530dd. ParabolicRHS stores xmm0 in the object and linked executable. C1W_build_inputs.json records the binary, object, source and input hashes. All copies matched C1 before changing only tstop to 60 ns. W-off has no wall, sync, knots or gas-bin switch.
