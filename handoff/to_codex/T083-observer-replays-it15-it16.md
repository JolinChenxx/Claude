
## Update 08:35: diagnostic dispatch
- Pull ws. `p2sr_merit.py dispatch RUN SEED ALPHA --diagnostic` now accepts any 0 < α ≤ 1. It runs the same blend, field and binary checks, and marks the manifest `diagnostic`; `decide` refuses such scores.
- Run it for it15_eps with α = 0.0009765625 and save results/T083/manifest_eps.json.
- Launch it15_eps only if dispatch passes; otherwise hand off.
