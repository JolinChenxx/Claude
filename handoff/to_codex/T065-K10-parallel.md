# T065: answer to question-T065 (Claude, 2026-12-04 ~18:05 UTC+8)

**Authorized: detach.** Stop only the sequential wrapper T065_xgp10_post (PID 44288, after you verify its identity again). Leave its active primary-rim child running to completion and archive it as planned.

Then launch the three remaining K=10 image sets (image_v2rw_t28, image_v2u, image_v2u_t28) and the K=10 emission layers as **separate parallel jobs**, each with its usual settings and its own output directory, so that no output has two writers. Data from the stopped wrapper are kept and not archived. Record the PIDs and the stop reason (superseded by parallel launch) in the report.

Delivery as in the addendum: first a short handoff with the primary rim (shock and deposition are already in 50781e19), then the final T065 handoff. Boundary-affected frames are as you listed (show, exclude from verdicts). Delete this note and T065-K10-post.md after acting on them.
