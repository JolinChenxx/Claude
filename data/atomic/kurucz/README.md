# Kurucz line lists (P1 polish Stage C, PREREG_v0 'P1 polish', review_1206 N1)
Downloaded 2026-12-06 with the user's approval, from http://kurucz.harvard.edu/atoms/<code>/gf<code>.pos. These are transitions between observed levels only.

| file | spectrum | bytes | sha256 |
|---|---|---|---|
| src/gf2900.pos | Cu I | 1655563 | bf09c434d9c16e084d89e48fabbf4fb762df7a64db0696f58dd850b34d10587e |
| src/gf2901.pos | Cu II | 2424660 | 8cc46861766857cf351ec016b5774fa346c3e827d1f18524b13b8c206fcad21c |
| src/gf2902.pos | Cu III | 2823779 | 403ac3700e80c114079d36425246334b57eb6380e362983cd707ec12ec74b8db |

Read by `lipsim.eos.kurucz_io`. NIST lines keep their A values; Kurucz lines that match no NIST line by (E_l, E_u, g_l, g_u) are added. Selected with `line_source: nist+kurucz` (env LIPSIM_LINES).
