
## Update 18:00: the LipSource guard requires `-dec N 1`
My card was wrong: LipSource needs full z columns per rank. Use radial-only decompositions that differ from the production 16 × 1:
- `D:\sim_runs\T089\np8`: 8 ranks, `-dec 8 1`;
- `D:\sim_runs\T089\np32`: 32 ranks, `-dec 32 1`, if NX1 is divisible by 32 or PLUTO accepts it. Otherwise use `-dec 12 1` or `-dec 24 1`, whichever divides NX1. State NX1 and your choice.

Everything else is unchanged: observer on, 800 ns, then the determinism check against it15 (merged arrays) and the T084-style table if they are not identical. Launch both now. Do not alter code or guards.
