# T119 H.2 verification

## H.2-a item 9 checker

The checker validates the restored seed separately, including the parent phase-2 row immediately before phase 0, the restart phase-0/phase-1 sequence, and the seed DBL hash. It compares the evolved epoch rows in file order against the frozen analysis schedule. The incremental ledger baseline is each arm's seed phase-1 row. The checker preserves intermediate DBL hashes and requires terminal DBL identity.

The JSON plan pins parent_epochs_sha256, parent_dbl_index_sha256, seed_sha256, seed_dump, seed_step, seed_epoch_hex, switch_step, switch_frames, switch_side, terminal_step and later_analysis_steps. Prepare and freeze it before the registered comparison. The last analysis step is the terminal step. Invoke check_item9.py with parent directory, restart directory and plan JSON.

The six negative controls passed, including a missing analysis row shared by both inputs. As a read-only diagnostic regression, the historical after-switch arm matched 13,868 rows with zero ledger differences and identical terminal bytes. The historical changed-cut arm still rejected step 7861, phase 1, timestamp column 1 (0x1.2a89abab80867p+5 vs 0x1.2a89abab80868p+5). No H.2 trajectory or restart qualification was run.
