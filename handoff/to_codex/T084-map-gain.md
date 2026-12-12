# T084: empirical gain of the Picard map from the round 0 siblings (owner: codex) — status: ready
Python only; existing outputs; no hydro.

For the seed it15 (x0, F0 = F(x0)) and each round 0 trial at α ∈ {1/2, 1/4 (it16), 1/8}, with x_α its input and F_α = F(x_α):
- Project F exactly as `p2sr_merit.score` does, onto the common target grid.
- Use the same weights (annulus × trapezoid).

Report, for pwall (scaled by p* = 337.91 MPa) and for trans separately, all, early (< 30 ns) and late:
1. gain g_α = ‖F_α − F0‖_w / ‖x_α − x0‖_w;
2. correlation c_α = ⟨F_α − F0, x_α − x0⟩_w / (‖F_α − F0‖_w ‖x_α − x0‖_w);
3. the same for the round 1 pair (it16 → it17): x = it16 input, x' = it17 input.
4. Also the late-time pwall gain restricted to the top-5 defect rings (from results/T081/pwall_defect_split.md).

Write `results/T084/map_gain.md` and hand off T084.md. Run it alongside T083; it is cheap.
