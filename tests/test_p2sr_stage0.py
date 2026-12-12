"""P2-SR Stage 0 analysis (scripts/p2sr_stage0.py) on synthetic runs: input binding, end-step join, per-row radial
interpolation, contributor cover classes, common-mask support and the A2 trigger (reviews 1211-M / 1211-N)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("scipy")
REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("p2sr_stage0", REPO / "scripts/p2sr_stage0.py")
s0 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s0)
from lipsim.tables.build import write_bin  # noqa: E402  (src/ is on sys.path via p2sr_merit)

NS = 1e-9
DX = 2.5          # um, cell width
NR = 8
RU = (np.arange(NR) + 0.5) * DX * 1e-6
DT_STEP = 0.1 * NS
T_END = 20 * NS


def P(t, r):
    return 1e8 * (1.5 + np.sin(t / (3 * NS))) * np.exp(-(r / 12e-6) ** 2)


FIELDS = ("mdot", "Tv", "rhov", "uv", "Ts", "A", "mdot_pe", "T_pe", "Mpe_cum", "Kpe_cum")
# legacy analysis times: the step that crosses k * 0.5 ns STARTS at k * 0.5 - 0.1 ns (PLUTO writes analysis at the
# start of the crossing step), plus the forced final call at tstop; no feedback at the initial t = 0 call
T_AN = np.round(np.concatenate([np.arange(1, 41) * 0.5 - 0.1, [20.0]]), 6)


def make_run(tmp_path, *, legacy_scale=1.0, x_scale=0.9, obs_until=T_END, covered_cols=(), name="run",
             layout="build", bin_scale=1.0, drop_npz=(), drop_times=()):
    run = tmp_path / name
    run.mkdir(parents=True)
    with open(run / "grid.out", "w") as f:
        f.write("# grid\n%d\n" % NR + "".join(f"{i + 1} {i * DX:.6e} {(i + 1) * DX:.6e}\n" for i in range(NR)))
        f.write("1\n1 0 1\n")
    (run / "pluto.ini").write_text("tstop 20\nanalysis 0.5\n")
    tg = np.round(np.arange(0, 20.0001, 0.05), 6) * NS
    rg = np.linspace(0, 18e-6, 10)
    T, R = np.meshgrid(tg, rg, indexing="ij")
    flds = {k: (0.5 if k == "A" else 1e3) * np.exp(-((T - 5 * NS) / (2 * NS)) ** 2) * np.ones_like(R) for k in FIELDS}
    src = run / "source" / "target_source.npz" if layout == "build" else run / "target_source.npz"
    src.parent.mkdir(parents=True, exist_ok=True)
    np.savez(src, t=tg, r=rg, pwall_used=x_scale * P(T, R), trans_used=np.ones_like(T),
             **{k: v for k, v in flds.items() if k not in drop_npz})
    (run / "lip_tables").mkdir()
    write_bin(run / "lip_tables" / "target_source.bin", {"t": tg, "r": rg},
              {k: v * (bin_scale if k == "mdot" else 1.0) for k, v in flds.items()})
    times = [t for t in T_AN if not any(abs(t - d) < 1e-9 for d in drop_times)]
    (run / "budget.csv").write_text("t_ns,x\n" + "".join(f"{t:.6e},0\n" for t in [0.0] + times))
    # observer: step k covers [k dt, (k+1) dt]; it reports the pressure at the step midpoint
    steps = np.arange(0, int(round(T_END / DT_STEP)))
    with open(run / "obs_source_000.txt", "w") as f:
        for k in steps:
            t0 = k * DT_STEP
            if t0 + DT_STEP > obs_until + 1e-15:
                break
            for i, r in enumerate(RU):
                c = int(i in covered_cols)
                f.write(f"{t0:.9e} {DT_STEP:.6e} {r:.6e} 0.9 {P(t0 + 0.5 * DT_STEP, r):.6e} {c} {c}\n")
    # legacy: it retains the pre-source sample of the step ending at the analysis time
    with open(run / "surftrans_000.txt", "w") as f:
        for t in np.array(times) * NS:
            for r in RU:
                v = P(max(t - 0.5 * DT_STEP, 0.0), r) * legacy_scale
                f.write(f"{t:.6e} {r:.6e} 0.9 {v:.6e}\n")
    return run


def test_consistent_run_no_trigger(tmp_path):
    res, _ = s0.analyse(make_run(tmp_path))
    assert res["support_common"] > 0.95
    assert res["verdict"].startswith("no trigger")
    assert abs(res["C"]["rel_w"] - 0.1) < 0.02
    assert res["B_ambiguous_matches"] == 0 and res["B_support_on_M"] > 0.95
    assert res["A"]["share_exposed"] > 0.95 and res["A"]["share_covered"] == 0.0


def test_convention_offset_triggers(tmp_path):
    # the legacy writer reports 1.5x the observed step value; the input equals the observation
    res, _ = s0.analyse(make_run(tmp_path, legacy_scale=1.5, x_scale=1.0))
    assert res["verdict"].startswith("TRIGGER")


def test_truncated_observer_is_inconclusive(tmp_path):
    res, _ = s0.analyse(make_run(tmp_path, obs_until=8 * NS))
    assert res["verdict"].startswith("INCONCLUSIVE")


def test_source_binding(tmp_path):
    run = make_run(tmp_path)
    other = make_run(tmp_path, x_scale=0.8, name="other")
    with pytest.raises(ValueError, match="byte-identical"):
        s0.analyse(run, other / "source" / "target_source.npz")


def test_replay_layout_and_binary_binding(tmp_path):
    res, _ = s0.analyse(make_run(tmp_path, layout="replay"))
    assert res["verdict"].startswith("no trigger")
    with pytest.raises(ValueError, match="deployed binary differs.*mdot"):
        s0.analyse(make_run(tmp_path, name="bad", bin_scale=1.001))


def test_external_source_bound_to_binary(tmp_path):
    run = make_run(tmp_path, layout="replay")
    ext = tmp_path / "frozen.npz"
    (run / "target_source.npz").rename(ext)
    with pytest.raises(FileNotFoundError, match="pass --source"):
        s0.analyse(run)
    with pytest.raises(ValueError, match="source-sha256"):
        s0.analyse(run, ext)                                   # x_p is not in the binary: hash binding required
    res, _ = s0.analyse(run, ext, (), s0.pm.sha(ext))
    assert res["verdict"].startswith("no trigger")
    make_run(tmp_path, name="w", bin_scale=1.01, layout="replay")
    with pytest.raises(ValueError, match="deployed binary differs"):
        s0.analyse(run.parent / "w", None)


def test_declared_rederived_only_cumulatives_absent(tmp_path):
    run = make_run(tmp_path, drop_npz=("Mpe_cum", "Kpe_cum"))
    with pytest.raises(ValueError, match="Mpe_cum: absent"):
        s0.analyse(run)
    res, lines = s0.analyse(run, None, ("Mpe_cum", "Kpe_cum"))
    assert any("declared re-derived binary field Mpe_cum" in ln for ln in lines)
    with pytest.raises(ValueError, match="only"):
        s0.analyse(make_run(tmp_path, name="m", bin_scale=1.01), None, ("mdot",))


def test_missing_analysis_time_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        s0.analyse(make_run(tmp_path, drop_times=(9.9,)))


def test_end_step_join_picks_the_step_ending_at_analysis():
    a = np.array([0.0, 1.0, 2.0]) * NS
    obs = {"cols": {0: (a, np.full(3, 1.0 * NS), np.array([10.0, 20.0, 30.0]), np.array([0.0, 0.0, 1.0]))}}
    pB, cB, n_amb = s0.field_B(np.array([1.0, 2.0, 5.0]) * NS, np.array([1e-6]), obs)
    assert pB[0, 0] == 10.0 and pB[1, 0] == 20.0 and np.isnan(pB[2, 0])
    assert cB[0, 0] == 0.0 and n_amb == 0


def test_missing_last_interval_does_not_erase_supported_rows():
    tg = np.arange(0, 10.0001, 1.0)
    a = np.arange(0, 9.0)            # steps [k, k+1] for k < 9: the last interval [9, 10] is missing
    w = np.ones_like(a)
    obs = {"cols": {0: (a, w, np.full_like(a, 5.0), np.zeros_like(a)),
                    1: (a, w, np.full_like(a, 5.0), np.zeros_like(a))}}
    FC, _ = s0.field_C(obs, np.array([1.0, 2.0]), tg, np.array([1.0, 1.5, 2.0]))
    assert np.all(FC[:-2] == 5.0)     # every cell with full support stays finite
    assert np.isnan(FC[-1]).all()


def test_mixed_stencil_is_mixed():
    tg = np.arange(0, 4.0001, 1.0)
    a = np.arange(0, 4.0)
    w = np.ones_like(a)
    obs = {"cols": {0: (a, w, np.full_like(a, 1.0), np.zeros_like(a)),      # exposed
                    1: (a, w, np.full_like(a, 1.0), np.ones_like(a))}}      # covered
    _, frac = s0.field_C(obs, np.array([1.0, 2.0]), tg, np.array([1.0, 1.5, 2.0]))
    cls = s0.classify(frac)
    assert (cls[:, 0] == 0).all() and (cls[:, 1] == 2).all() and (cls[:, 2] == 1).all()
