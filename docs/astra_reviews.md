# Astra code reviews (user rule 2026-12-09: key physics changes and high-cost runs need astra review; a code review every 6 hours)

| time (UTC+8) | range | scope | thread | status |
|---|---|---|---|---|
| 2026-12-09 22:00 | 5c240b52..43423867 (rotating module: none, first review) | src pluto scripts configs tests (P2-PE follow-ups, T073 imaging speed-ups, T074 damping + ray bench, T075 pwall relax, T076 nec_esc + tables); verdict on launching T076 Stage 2 | https://app.t3.codes/threads/3df5c583-38c1-4eb0-9e12-1f3bf05e6821/mcp%3Alaunch%3A940b48a87cb3312bc2e225da06d40ac2208513fd359d67144cfb22d81da819d0 | running |

Rule (user 2026-12-09 ~22:30): every 6-hourly review is complete: the full diff of the window, the affected code paths read in full, plus one rotating core module read in full (order: target, lip_glue+init, props, forward+run+camera, eos, metrics+batch). Minor numerical changes may proceed without prior review; major physics changes need astra first.
