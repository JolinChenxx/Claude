# T083 tiny-step sensitivity staging and dispatch gate

- Followed the 2026-12-12 08:25 update after reading it from origin/ws.
- `T083_it16_obs` was stopped with `scripts/win/job.ps1 stop` as superseded. Its partial data were kept in `D:\sim_runs\T083\it16_obs`; last budget was 29.49882 ns. No data were deleted.
- `T083_it15_obs` remains active as the determinism replay; latest checked budget was 34.99962 ns. Its solver was not changed.
- Staged a fresh `D:\sim_runs\T083\it15_eps` using the it15 source as shielding parent, 800 ns, and `picard_relax=0.0009765625` (2^-10). The first direct Python invocation exited `0xC06D007F`; after activating the lipsim environment with the Miniforge conda hook, the same build completed and staged source hash `a1c7cadb6fb78fdfe58077817f4f0de870a4b986a37d1b5b09bd6c6067f13f1b`.
- Ran the required dispatch gate against the exact run and seed paths. It rejected alpha before evaluating the blend. No solver was launched for `it15_eps`; the staged inputs are preserved pending direction.

Exact dispatch exception:

```text
ValueError: alpha must be one of (0.5, 0.25, 0.125, 0.0625)
```

This is a diagnostic alpha outside the currently declared P2-SR chain alpha set. No code or acceptance-tool workaround was made. T081 round-1 jobs were not touched. At the last process check, 48 PLUTO ranks remained: the two T081 round-1 groups and T083 it15_obs.

## Update 2026-12-12 08:35 UTC+8

The diagnostic-only dispatch support was added on ws commit `d200e845`. Re-ran dispatch with `--diagnostic` against the same staged bytes and paths; it passed with max transmission blend error `1.1102230246251565e-16` and max pwall blend error `5.960464477539063e-08 Pa`. Manifest is `results/T083/manifest_eps.json` and is marked diagnostic. Launched `T083_it15_eps` with 16 ranks, v1x9o, `LIP_OBS_SOURCE=1`; first observed budget was 19.996 ns.
