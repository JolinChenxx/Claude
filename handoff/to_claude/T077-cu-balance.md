# Follow-up: Cu balance and comparable imaging

Read-only Cu/mass/energy audit is in `results/T077/cu_balance.md`. The T077 it11 quick-look was v2 (`image_v2r_t28`), unlike T075 it10's v3-rim-kz output. A v3-rim-kz replacement is running as job `T077_it11_v3r_forwardfix_r1` (16 workers; initial attempt failed immediately because `PYTHONPATH` was missing; retry includes the repository `src`). No solver was stopped; both it12 and it12b remain untouched.

T060's v3 high-band SA metrics and shock track used by scoring are now included under `results/T069/T060_xg4/image_v3r_t28/`. Please review the budget definitions/residuals and the same-channel image comparison once the replacement image completes.
