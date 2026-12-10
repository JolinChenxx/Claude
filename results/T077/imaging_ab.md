# Imaging A/B: Stark matching × horizontal subpixel sampling

All nine runs use the same v3 rim configuration, band b, high series, +28 ns offset, and 16 imaging workers, in serial order. Only the requested frame labels were imaged. L_radiance is pre-gain; L and n_sat are from the high-defocus camera metrics. Camera and pre-gain ratios are normalized to each variant/member at 300 ns. The log-RMSE compares log(L/L300) to experiment at 80, 150, 160, 180, 200, and 250 ns.

## T060

| Variant | t (ns) | pre-gain Lrad/Lrad(300) | camera L/L(300) | n_sat |
|---|---:|---:|---:|---:|
| A_legacy_subpix1 | 80 | 2.4774734 | 1.9128999 | 818 |
| A_legacy_subpix1 | 150 | 1.8335885 | 1.7652898 | 444 |
| A_legacy_subpix1 | 160 | 1.7756975 | 1.7355551 | 358 |
| A_legacy_subpix1 | 180 | 1.6283709 | 1.6264982 | 158 |
| A_legacy_subpix1 | 200 | 1.5021236 | 1.5058809 | 0 |
| A_legacy_subpix1 | 250 | 1.2281317 | 1.2301219 | 0 |
| A_legacy_subpix1 | 300 | 1 | 1 | 0 |
| B_strict_subpix1 | 80 | 2.4774734 | 1.9128999 | 818 |
| B_strict_subpix1 | 150 | 1.8335885 | 1.7652898 | 444 |
| B_strict_subpix1 | 160 | 1.7756975 | 1.7355551 | 358 |
| B_strict_subpix1 | 180 | 1.6283709 | 1.6264982 | 158 |
| B_strict_subpix1 | 200 | 1.5021236 | 1.5058809 | 0 |
| B_strict_subpix1 | 250 | 1.2281317 | 1.2301219 | 0 |
| B_strict_subpix1 | 300 | 1 | 1 | 0 |
| C_strict_subpix4 | 80 | 2.4786519 | 1.9145274 | 820 |
| C_strict_subpix4 | 150 | 1.8338205 | 1.7652805 | 448 |
| C_strict_subpix4 | 160 | 1.7711977 | 1.7318883 | 354 |
| C_strict_subpix4 | 180 | 1.6273594 | 1.6256574 | 158 |
| C_strict_subpix4 | 200 | 1.4997737 | 1.5033907 | 0 |
| C_strict_subpix4 | 250 | 1.2282965 | 1.2301649 | 0 |
| C_strict_subpix4 | 300 | 1 | 1 | 0 |
- A_legacy_subpix1 80–250 ns log-RMSE: 0.25750917
- B_strict_subpix1 80–250 ns log-RMSE: 0.25750917
- C_strict_subpix4 80–250 ns log-RMSE: 0.25723563
- Legacy subpix=1 archive check: max relative pre-gain radiance delta 0.57732422 over [80, 150, 160, 180, 200, 250, 300].

## T075_it10

| Variant | t (ns) | pre-gain Lrad/Lrad(300) | camera L/L(300) | n_sat |
|---|---:|---:|---:|---:|
| A_legacy_subpix1 | 80 | 4.372473 | 2.12954 | 1188 |
| A_legacy_subpix1 | 150 | 2.4788012 | 1.9488543 | 820 |
| A_legacy_subpix1 | 160 | 2.2906605 | 1.9072384 | 760 |
| A_legacy_subpix1 | 180 | 2.1818889 | 1.9148242 | 732 |
| A_legacy_subpix1 | 200 | 1.9959322 | 1.8854975 | 560 |
| A_legacy_subpix1 | 250 | 1.5100534 | 1.5111888 | 0 |
| A_legacy_subpix1 | 300 | 1 | 1 | 0 |
| B_strict_subpix1 | 80 | 4.372473 | 2.12954 | 1188 |
| B_strict_subpix1 | 150 | 2.4788012 | 1.9488543 | 820 |
| B_strict_subpix1 | 160 | 2.2906605 | 1.9072384 | 760 |
| B_strict_subpix1 | 180 | 2.1818889 | 1.9148242 | 732 |
| B_strict_subpix1 | 200 | 1.9959322 | 1.8854975 | 560 |
| B_strict_subpix1 | 250 | 1.5100534 | 1.5111888 | 0 |
| B_strict_subpix1 | 300 | 1 | 1 | 0 |
| C_strict_subpix4 | 80 | 4.3779918 | 2.129983 | 1188 |
| C_strict_subpix4 | 150 | 2.486442 | 1.9508067 | 822 |
| C_strict_subpix4 | 160 | 2.2941454 | 1.9082499 | 760 |
| C_strict_subpix4 | 180 | 2.1795033 | 1.9147301 | 728 |
| C_strict_subpix4 | 200 | 1.9994334 | 1.8876475 | 560 |
| C_strict_subpix4 | 250 | 1.5092298 | 1.5103124 | 0 |
| C_strict_subpix4 | 300 | 1 | 1 | 0 |
- A_legacy_subpix1 80–250 ns log-RMSE: 0.37547835
- B_strict_subpix1 80–250 ns log-RMSE: 0.37547835
- C_strict_subpix4 80–250 ns log-RMSE: 0.37588867
- Legacy subpix=1 archive check: max relative pre-gain radiance delta 0 over [80, 150, 160, 180, 200, 250, 300].

## T077_it12b

| Variant | t (ns) | pre-gain Lrad/Lrad(300) | camera L/L(300) | n_sat |
|---|---:|---:|---:|---:|
| A_legacy_subpix1 | 80 | 3.5078043 | 2.2245099 | 1080 |
| A_legacy_subpix1 | 150 | 2.2512401 | 2.05079 | 650 |
| A_legacy_subpix1 | 160 | 2.1166289 | 1.9901083 | 558 |
| A_legacy_subpix1 | 180 | 1.8160869 | 1.798843 | 288 |
| A_legacy_subpix1 | 200 | 1.6724069 | 1.6751634 | 90 |
| A_legacy_subpix1 | 250 | 1.2887278 | 1.2906186 | 0 |
| A_legacy_subpix1 | 300 | 1 | 1 | 0 |
| B_strict_subpix1 | 80 | 3.5078043 | 2.2245099 | 1080 |
| B_strict_subpix1 | 150 | 2.2512401 | 2.05079 | 650 |
| B_strict_subpix1 | 160 | 2.1166289 | 1.9901083 | 558 |
| B_strict_subpix1 | 180 | 1.8160869 | 1.798843 | 288 |
| B_strict_subpix1 | 200 | 1.6724069 | 1.6751634 | 90 |
| B_strict_subpix1 | 250 | 1.2887278 | 1.2906186 | 0 |
| B_strict_subpix1 | 300 | 1 | 1 | 0 |
| C_strict_subpix4 | 80 | 3.505138 | 2.2240401 | 1080 |
| C_strict_subpix4 | 150 | 2.2538194 | 2.0526192 | 654 |
| C_strict_subpix4 | 160 | 2.1171868 | 1.9906109 | 558 |
| C_strict_subpix4 | 180 | 1.8136137 | 1.7968643 | 282 |
| C_strict_subpix4 | 200 | 1.6689915 | 1.6718517 | 86 |
| C_strict_subpix4 | 250 | 1.2894509 | 1.2913752 | 0 |
| C_strict_subpix4 | 300 | 1 | 1 | 0 |
- A_legacy_subpix1 80–250 ns log-RMSE: 0.37310857
- B_strict_subpix1 80–250 ns log-RMSE: 0.37310857
- C_strict_subpix4 80–250 ns log-RMSE: 0.37296359
- Legacy subpix=1 archive check: max relative pre-gain radiance delta 0 over [80, 150, 160, 180, 200, 250, 300].

## Reproduction details

Variant A uses `stark_match=legacy, subpix=1`; B uses `strict, 1`; C uses `strict, 4`. Per-variant raw files remain under `D:/sim_runs/T077_imaging_ab/`.
