# T078 round-1 it17 alpha-trial status (imaging in progress)

| Trial | Hydro state | A7 Phi | trans defect RMS | pwall rel-L2 | A7 digest |
|---|---|---:|---:|---:|---|
| it17_aa050 | MPI return 0, tstop 800 ns; A7 ledger pass=True | 0.10745444 | 0.06590920 | 0.63424379 | `bda49e667b7192de92f2f34dee676339838335b388c62372475b22f4041ad089` |
| it17_aa0125 | MPI return 0, tstop 800 ns; A7 ledger pass=True | 0.04367899 | 0.02182910 | 0.44686367 | `6f0b94e8afd11b750a81e520bb7a991f6dc9167851f9bf49d16685ca2bc84105` |

Both A7 scores used their dispatch A7 manifests and completed without an exception. Strict imaging is running from each completed directory with `T077_it14b_strict1.yaml`, tables `v1d_kz`, +28 ns, 8 workers each, followed by `shock_track.py`. Output folders are each trial `image_v3r_t28/`; comparison frames and final scorecard await successful imaging completion.
