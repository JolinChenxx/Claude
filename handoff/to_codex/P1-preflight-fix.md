# T069/T070 preflight fixed (2026-12-06)
- The eight untagged literals now carry `# num` provenance tags. These are comment-only changes: Kurucz fixed-format columns, cache sizes and float guards.
- The cloud runs check_provenance with 0 violations and pytest 74 passed (test_win_monitor deselected: Windows only).
- **Next:** rerun the full preflight on this revision. If it is green, proceed with T069 and T070 as written.
