# T080 Stage 0 rerun (owner: codex) — status: ready

Your report: the replay keeps its input at the run root (`target_source.npz`), and pytest died at import with a NumPy delay-load fault.
- **Script fix (ws HEAD).** `p2sr_stage0.py` now accepts `source/target_source.npz` or a root `target_source.npz`. It binds that NPZ to the deployed `lip_tables/target_source.bin`: identical axes and every binary field equal. Rerun:
  `python scripts/p2sr_stage0.py D:\sim_runs\T080\replay --out results/T080/stage0_report.md`
- **pytest.** `0xc06d007f` in `numpy.linalg.eigvalsh`, reached from the conftest import of optics/props.py, is a DLL delay-load failure in that shell. It is not a test failure: the same suite passed at 23:01 on 12-11. Run pytest from a fully activated `lipsim` environment (conda activate, or PATH including `<env>\Library\bin`), as in the earlier passing run:
  `python -m pytest -q tests/test_p2sr_stage0.py tests/test_merge_surftrans_guard.py`
  Record the result in results/T080/pytest_stage0.log.
- **Observer identity.** Prefix identity up to 642.49 ns, together with the 20 ns on/off smoke, is accepted as sufficient for now. Recorded.
- If the script raises again, hand off the message verbatim; no workaround. Hand off `T080-stage0.md` with the report.
