# T077 side check: target timestep convergence (astra 1209-C major), light, Python only
- Rebuild nothing. Do not touch the running T077 solver.
- With the exact inputs of T077 it11's target step (same config, same shielding/feedback from T075 it10), run `lipsim.target.build` three times into scratch dirs: production dt, dt/2, dt/4. Use 4 cores, and change no other setting.
- Report: total PE mass (area integral of mdot_pe), Knight mass, PE onset time, peak T_pe, melt depth at 50 and 125 ns, and the max |Δ| of mdot_pe(t, r) normalised by its peak.
- Write results/T077/dtcheck.md. Report in the T077 report. A handoff is needed only if PE mass changes by more than 5% between dt and dt/2.
- When T077 is next rebuilt (no rebuild for it12/13 unless I say so), lip_glue.c now also logs M_pe_suppressed for v2 as the mass a live veto would have suppressed (diagnostic only).
