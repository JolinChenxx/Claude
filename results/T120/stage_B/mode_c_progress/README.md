# T120 mode C progress

Both zero-face-drive X controls reached solver 800 ns and exited 0. H_any and H_conn remained zero. The above-face area was zero, so invalid and far fractions are undefined.

Driven F L11 reached 606 ns with H_any = H_conn = 0.125 um at that sample. Its complete solver 158-468 ns window gives an H_any rise fit of 84.32 m/s. Driven F L12 reached 140 ns with H_any = 23.9375 um and H_conn = 0.6875 um. Its rise window is still pending.

Over solver 50-800 ns, integrating linearly only between successive samples with positive above-face area, the covered F L11 interval has 0% invalid and 1.31% far mean. F L12 has 1.58% invalid and 0% far mean over its covered interval. These are partial-window diagnostics. See each partial.json for exact support, 50-200 ns means and peaks. The registered full-window exclusion remains open.
