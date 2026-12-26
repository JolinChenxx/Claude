"""Rebuild the paper SI comparisons from archived diagnostics and full pressure dumps."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import paper_runs as pr
from paper_attribution import crown
from paper_si_tables import RUNS
from lipsim.io import pluto

PAPER = pr.REPO / "results/PAPER_1228"
SP = pr.REPO / "results/SP1_1225"
FIELDS = Path("D:/sim_runs/SYNC_1223/S4r_retry2_TDM51/run")
THRESHOLDS = (1.1, 1.2, 1.3, 1.5, 2.0)


def rms(a):
    return np.sqrt(np.mean(np.square(a)))


def at(t, x, y):
    return np.interp(t, x, y, left=np.nan, right=np.nan)


def errors(t, obs, pred):
    out = {}
    for group, mask in (("all", t >= 0), ("early", t < 150), ("late", t >= 150)):
        if not np.all(np.isfinite(pred[mask]) & (pred[mask] > 0)):
            raise ValueError("Missing front in comparison window")
        out[f"n_{group}"] = int(mask.sum())
        out[f"log_rms_{group}"] = rms(np.log(pred[mask] / obs[mask]))
        out[f"rms_{group}_um"] = rms(pred[mask] - obs[mask])
    return out


def optics(m):
    fit = m.L.loc[300:630]
    fit = fit[fit > 0]
    return dict(sigma_z_300_um=np.sqrt(m.sigma_z2_um2[300]), sigma_x_300_um=np.sqrt(m.sigma_x2_um2[300]),
                L200_over_L450=m.L[200] / m.L[450], L250_over_L450=m.L[250] / m.L[450],
                pixels_ge250_200=int(m.n_sat[200]), L730_over_L300=m.L[730] / m.L[300], decay_ns=-1 / np.polyfit(fit.index, np.log(fit), 1)[0])


def ledger(b):
    z, r = b.iloc[0], b.iloc[-1]
    assert r.t_ns == 800
    return dict(incident_uJ=r.E_inc * 1e6, gas_pct=100 * r.E_gas_abs / r.E_inc,
                target_pct=100 * r.E_targ_abs / r.E_inc, escape_pct=100 * r.E_esc / r.E_inc,
                gas_uJ=r.E_gas_abs * 1e6, target_uJ=r.E_targ_abs * 1e6, escape_uJ=r.E_esc * 1e6,
                source_uJ=r.E_src * 1e6, internal_gain_uJ=(r.E_internal-z.E_internal) * 1e6,
                kinetic_gain_uJ=(r.E_kinetic-z.E_kinetic) * 1e6, radiation_uJ=r.E_rad * 1e6,
                wall_uJ=r.E_wall * 1e6, phase_explosion_ng=r.M_pe * 1e12,
                evaporation_ng=(r.M_src + r.M_recondensed - r.M_pe) * 1e12,
                recondensed_ng=r.M_recondensed * 1e12, net_source_ng=r.M_src * 1e12,
                gas_copper_ng=r.M_Cu * 1e12, airborne_drops_ng=r.M_drop_airborne * 1e12)


def cases(t, obs):
    series = {"measured": pr.exp_metrics()}
    settings = [*RUNS, ("it15", "prescribed", "-")]
    for key, _, _ in settings:
        series[key] = pr.table(pr.resolve(key)["metrics"]).set_index("t_ns").sort_index()
    signals = pd.DataFrame({k: m.L / m.L[300] for k, m in series.items()})
    common = signals.loc[(signals > 0).all(axis=1) & (signals.index != 300)]
    print("Common delays", common.index.tolist())
    assert len(common) == 26
    rows = []
    for key, step, jump in settings:
        source = pr.resolve(key)
        st = pr.table(source["shock"])
        pred = at(t + pr.OFF, st.t_ns, st.R_axis_um)
        rows.append(dict(case=key, bulk_conduction="defective" if key == "it15" else "active",
                         coupling="prescribed" if step == "prescribed" else "stepwise",
                         interval_ns=None if step == "prescribed" else float(step.split()[0]),
                         wall_jump={"-": "off", "low": "low", "high": "high"}[jump],
                         alpha={"low": 0.698, "high": 0.823}.get(jump),
                         droplets="rebuilt" if key.startswith(("S3", "S4", "S5")) else "original",
                         **errors(t, obs, pred), radius_327p4_um=pred[t == 327.4].item(),
                         **optics(series[key]), brightness_log_rms=rms(np.log(common[key] / common.measured)),
                         **ledger(pr.table(source["budget"]))))
    rows.append(dict(case="measured", radius_327p4_um=obs[t == 327.4].item(), **optics(series["measured"])))
    return rows


def pressure(fields, st, t, obs):
    g = pluto.read_grid(fields / "grid.out")
    z = g.x2
    tracks = {(q, method): [] for q in THRESHOLDS for method in ("center", "linear")}
    times = []
    wall_only = {q: [] for q in THRESHOLDS}
    for n, time, *_ in pluto.read_index(fields / "dbl.out"):
        p = pluto.read_snapshot(fields, n, g).vars["prs"]
        times.append(time)
        axis = p[:, 0] / np.median(p[-5:, -5:])
        for q in THRESHOLDS:
            hits = np.flatnonzero(axis > q)
            wall_only[q].append(int(hits.size == 1 and hits[0] == 0))
            center = crossing = np.nan
            if hits.size:
                i = hits[-1]
                center = z[i]
                if i + 1 < len(z):
                    crossing = center + (z[i+1]-center) * (axis[i]-q) / (axis[i]-axis[i+1])
            tracks[q, "center"].append(center)
            tracks[q, "linear"].append(crossing)
    np.testing.assert_allclose(times, st.t_ns, rtol=0, atol=1e-8)
    np.testing.assert_allclose(tracks[1.2, "center"], st.R_axis_um, equal_nan=True, rtol=0, atol=1e-7)
    print(len(times), "pressure snapshots checked against archive")
    scores, points = [], []
    for (q, method), track in tracks.items():
        pred = at(t + pr.OFF, times, track)
        settings = dict(pressure_ratio=q, position=method)
        wall = at(t + pr.OFF, times, wall_only[q]) > 0
        scores.append(dict(**settings, n_wall_only=wall.sum(), **errors(t, obs, pred)))
        for i, (delay, radius, value) in enumerate(zip(t, obs, pred), start=1):
            points.append(dict(**settings, marker=i, delay_ns=delay, measured_um=radius,
                               predicted_um=value, wall_only=bool(wall[i-1])))
    return scores, points


def power():
    d = pd.concat([pd.read_csv(PAPER / f"emission_by_temperature{s}.csv") for s in ("", "_S5")])
    bins = {c: int(c.split()[1].split("-")[0]) for c in d if c.startswith("T ")}
    rows = []
    for case, g in d.groupby("run"):
        g = g.set_index("t_ns").sort_index()
        pair = g.iloc[g.index.get_indexer([200, 330], method="nearest")]
        assert np.max(abs(pair.index - [200, 330])) < 1
        for cut in (7000, 8000, 10000):
            hot, cool = [pair[cols].sum(axis=1).to_numpy() * pair.P_total_W_sr.to_numpy()
                         for cols in ([c for c in bins if bins[c] >= cut], [c for c in bins if bins[c] < cut])]
            np.testing.assert_allclose(hot + cool, pair.P_total_W_sr, rtol=1e-9)
            dh, dc = hot[0] - hot[1], cool[0] - cool[1]
            rows.append(dict(case=case, threshold_K=cut, first_ns=pair.index[0], second_ns=pair.index[1],
                             hot_first_W_sr=hot[0], cool_first_W_sr=cool[0], hot_second_W_sr=hot[1],
                             cool_second_W_sr=cool[1], hot_loss_W_sr=dh, cool_loss_W_sr=dc,
                             net_loss_W_sr=dh+dc, hot_pct_of_net_loss=100 * dh / (dh+dc)))
    assert len(rows) == 27
    return rows


def fit(t, h, sample):
    rise = (t >= 130) & (t <= 446)
    late = (t >= 474) & (t <= 642)
    def slope(mask):
        return 1000 * np.polyfit(t[mask], h[mask], 1)[0]
    return {f"{sample}_{k}": v for k, v in dict(n_rise=rise.sum(), rise_m_s=slope(rise),
            n_late=late.sum(), late_m_s=slope(late), late_mean_um=h[late].mean()).items()}


def spatter():
    te, he = np.loadtxt(pr.REPO / "data/exp/paper/spatter_top_fig4e1_px.csv", delimiter=",", skiprows=3).T
    score = (te >= 90) & (te <= 645)
    rows, visible = [], []
    for level, size, suffix in (("L12", 0.125, ""), ("L11", 0.25, "_L11")):
        d = pd.read_csv(SP / f"visible_top{suffix}.csv")
        for key, interval in (("S4r", 0.00625), ("S5r", 0.003125)):
            info = dict(drive=key, interval_ns=interval, cell_um=size)
            log = crown(SP / f"{key}_{level}_mC.tar.gz")
            t, h = log["t_ns"] - pr.OFF, log["H_um"]
            assert np.all(np.diff(t) > 0) and t.min() <= te.min() and t.max() >= te.max()
            matched = at(te, t, h)
            rows.append(dict(**info, **fit(t, h, "native"), **fit(te, matched, "matched"),
                             rms_um=rms(matched[score] - he[score])))
            drops = d[(d.run == key) & (d.pixel_um == 2.5) & (d.variant == "drops")]
            for q, group in drops.groupby("q"):
                late = group[group.t_exp_ns.between(474, 642)]
                assert len(late) == 17
                visible.append(dict(**info, coverage=q, n_late=len(late), late_mean_um=late.H_vis_um.mean(),
                                    **{f"H_{int(r.t_exp_ns)}ns_um": r.H_vis_um for r in late.itertuples()}))
    assert len(visible) == 16
    rows.append(dict(drive="measured", **fit(te, he, "native")))
    return rows, visible


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fields", type=Path, default=FIELDS)
    args = ap.parse_args()
    out = PAPER / "tables"
    out.mkdir(exist_ok=True)

    def save(name, rows):
        pd.DataFrame(rows).to_csv(out / f"{name}.csv", index=False, float_format="%.11g")

    st = pr.table(pr.resolve("S4r")["shock"])
    t, obs = pr.exp_shock()
    covered = t + 40 <= st.t_ns.max()
    t, obs = t[covered], obs[covered]
    assert len(t) == 21 and sum(t < 150) == 6
    save("cases", cases(t, obs))
    save("clock", [dict(offset_ns=offset, **errors(t, obs, at(t + offset, st.t_ns, st.R_axis_um)))
                   for offset in range(41)])
    scores, points = pressure(args.fields, st, t, obs)
    save("front", scores)
    save("front_positions", points)
    save("band_power", power())
    fits, visible = spatter()
    save("spatter", fits)
    save("visible_top", visible)


if __name__ == "__main__":
    main()
