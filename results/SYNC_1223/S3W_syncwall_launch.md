# S3W-lo and S3W-hi, launch note (2026-12-24, about 19:24 UTC+8)

- Folders on 109C: `D:\sim_runs\SYNC_1223\S3W_lo_syncwall_1830`, `S3W_hi_syncwall_1830` (the "1830" is only a name; both started about 19:24). dt 0.0125 ns, rebuilt droplet values, 800 ns.
- Executable: 4b847d22, SHA-256 1cbfffe66c55cdd3e7993c2681ea06fce9971baa9243346b293a5d09cdcbd1bf, the same as S4W-lo/hi.
- The manifests of all four W members record commit f7a530dd, because launcher, case and target server run from that checkout. `git diff f7a530dd 4b847d22 -- src configs` is empty: the target server and the case are the same in both. The commits differ in one solver guard (pluto/lip/lip_wall_io.c), launcher, scorer, a document and a test. The executable hash decides which solver ran.
- The folder `S3W_lo_rebuilt_TDM51` (12:15) is a refused start with the old build and is not a result.
- Heat check: only `python -m lipsim.io.walljump` (record of 3 + 9 nc values per bin) counts. A quick script on the workstation read 10 columns per bin; its numbers (18:23) are void.
