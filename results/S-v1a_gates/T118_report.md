# T118 H.1 replay clock

The specification SHA-256 matches the registered prefix `6681b94b8cecdbc7`.
The candidate has an initial passive capture of the full-step driver clock.
The independent rational checker core passed a Python smoke check of A→A,
A→B and B→A intersections, and a positive final share at the predecessor of 1.

The RPL2 stream, consumption transaction, checkpoint, audit integration and
full checker remain in progress. No candidate executable has been frozen or
run. The §4 table is pending and this smoke check supplies no gate credit.

### Archived ring-11 regression

Using the stored binary64 packet and overlap from frozen writer record 1479, ring 11, reader step 1480, the checker reproduced the frozen energy receipt bitwise. The relative error against the exact rational share was 6.5566938300824374e-12. Direct duration weighting on the same overlap gave relative errors of 5.569947551948778e-17 for mass, 3.57259870109998e-17 for energy and exactly zero for impulse. This is a Python arithmetic regression. The integrated candidate and the full §4 table remain pending.
