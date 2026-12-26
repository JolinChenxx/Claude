# E. Crown provenance

The registered T084 gain pairs and P2-SR decisions in this audit all use the same zero-height crown table. The T083 eps and eps13 sensitivity comparisons against it15 are geometry-confounded. T060 x4 also carries the nonzero table. Its matched xg4 arm uses the zero-height table.

| Table | SHA-256 | Maximum (um) |
|---|---|---:|
| H | 2a21dc66c9e8a6565a6a725c317bd94a177a78510b006a96838714bea43a45f8 | 160.0 |
| Z | ad8569955a0869fb7b46a79ab58c3fe00e1c8bddb097882c2f62962c674088cf | 0.0 |

| Run | Table | ON / W / TB | crater.txt | Case collimation | Staging evidence |
|---|---|---|---|---|---|
| T077 it11 | Z | 1 / 4.935321836 / 0 | True | growing | run_picard.py |
| T077 it12 | Z | 1 / 5.393057478 / 0 | True | growing | T077_iter_driver.py |
| T077 it13 | Z | 1 / 5.754911621 / 0 | True | growing | T077_iter_driver_manifest.py |
| T077 it12b | Z | 1 / 5.496577077 / 0 | True | growing | T077_iter_driver.py |
| T077 it12c | Z | 1 / 5.130637142 / 0 | True | growing | python -m lipsim.batch (T077_it12c job record) |
| T077 it13b | Z | 1 / 5.348347287 / 0 | True | growing | T077_iter_driver_manifest.py |
| T077 it13c | Z | 1 / 5.602173325 / 0 | True | growing | run_picard.py |
| T077 it14 | Z | 1 / 5.650330266 / 0 | True | growing | run_picard.py |
| T077 it14b | Z | 1 / 5.666871772 / 0 | True | growing | run_picard.py |
| T077 it15 | Z | 1 / 5.769131208 / 0 | True | growing | run_picard.py |
| T077 it16 | Z | 1 / 5.762602441 / 0 | True | growing | run_picard.py |
| T078 it14 | Z | 1 / 5.695470509 / 0 | True | growing | run_picard.py |
| T078 it15 | Z | 1 / 5.821794803 / 0 | True | growing | run_picard.py |
| T078 it16 | Z | 1 / 5.785133408 / 0 | True | growing | run_picard.py |
| T078 it17 | Z | 1 / 5.917867102 / 0 | True | growing | run_picard.py |
| T081 it17_a0125 | Z | 1 / 5.904818583 / 0 | True | growing | run_trial.py |
| T081 it17_a050 | Z | 1 / 4.665014295 / 0 | True | growing | run_trial.py |
| T081 a0125_r2 | Z | 1 / 5.892475032 / 0 | True | growing | relaunch.py |
| T081 a050_r2 | Z | 1 / 5.615122033 / 0 | True | growing | relaunch.py |
| T083 it15_obs | Z | 1 / 5.821794803 / 0 | True | growing | copy of it15 inputs (T083 observer replay) |
| T083 eps | H | 1 / 5.821794803 / 0 | True | growing | T083_stage_eps.py |
| T083 eps13 | H | 1 / 5.821794803 / 0 | True | growing | T083_stage_eps13.py |
| T089 np8 | Z | 1 / 5.821794803 / 0 | True | growing | copy of it15 inputs (input_copy_manifest.json) |
| T089 np32 | Z | 1 / 5.821794803 / 0 | True | growing | copy of it15 inputs (input_copy_manifest.json) |
| T087 ref60 | Z | 1 / 5.821794803 / 0 | True | growing | unverified |
| T087 restart20 | Z | 1 / 5.821794803 / 0 | True | growing | prepare_T087_restart20.py (inputs from ref60) |
| T087 restart40 | Z | 1 / 5.821794803 / 0 | True | growing | prepare_T087_restart40.py (inputs from ref60) |
| T060 high_x4_G0wr | H | 1 / 4.789533757 / 0 | False | True | python -m lipsim.batch (T060 x4/xc4/xg4 batch job records) |
| T060 high_xc4_G0wr | Z | 1 / 4.789533757 / 0 | False | crater_only | python -m lipsim.batch (T060 x4/xc4/xg4 batch job records) |
| T060 high_xg4_G0wr | Z | 1 / 4.789533757 / 0 | True | growing | python -m lipsim.batch (T060 x4/xc4/xg4 batch job records) |
| T120 it0 | Z | 1 / 3.700268639 / 0 | True | growing | stage_b.py |
| T120 it1_a050 | Z | 1 / 3.068552169 / 0 | True | growing | it1_a050.py |
| T120 it2_a025 | Z | 1 / 3.230136863 / 0 | True | growing | it2_a025.py |
| T120 it2_a050 | Z | 1 / 3.29533927 / 0 | True | growing | it2_a050_retry.py |

The run paths, full hashes and supporting job and case records are in [E.json](E.json). T077 it14 identifies the surviving r36 retry-path arm and it14b identifies the r25 arm. Case modes from the named case are used where an archived exact case path is absent. The T087 ref60 staging wrapper is unverified. Both restarts retain its crown bytes.

## Native eps wall evidence

The eps rank log reports CROWN_ON=1 and CROWN_TB=0. The compiled geometry source interpolates the crown and classifies rim cells below D+H as solid. Dump 13 at solver 32.49905 ns gives H=1.12476 um, D=0.85350 um and rim radius 7.17391 um. All 10 grid cells in the added crown region above D are at 293.15 K with both velocity components exactly zero, consistent with the solver's cold stationary solid state. For example, cells at (r,z)=(7.25,1.875) and (7.75,1.875) um lie above the crater-only wall. Dump 20 at 49.99996 ns gives H=5.06667 um and 60 of 60 added cells show the same state. The archive stores native primitive fields rather than an independent solid-flag channel. The mask reconstruction and the observed cold stationary cells together confirm activation.

## Comparison audit

- T084: it15 to a050_r2, it16 and a0125_r2, plus it16 to it17, all compare Z to Z.
- High P2-SR round 0: it15 to a050_r2 (reject), it16 (accept), and a0125_r2 (scored lower-alpha trial) all compare Z to Z.
- High P2-SR round 1: it16 to it17_a050 and it17 (reject), and it17_a0125 (accept), all compare Z to Z.
- Low L-1: it0 to it1_a050 (accept), then it1_a050 to it2_a050 (reject) and it2_a025 (accept), all compare Z to Z.
- T083: it15 to eps or eps13 compares Z to H. eps to eps13 compares H to H. T089 np8/np32 and T083 it15_obs retain Z.

Equal crown bytes do not imply equal evolving crater histories or equality of other inputs.
