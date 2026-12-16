# S-v1a implementation plan: PLUTO moving liquid wall (2026-12-16; follows PREREG S-v1a and astra 1216-C)

## Inputs
**VOF geometry:**
- bvrop8c runs X_L12_pg (primary) and F_L12_pg (bracket), launched 16:48 with CROWN_POOLGEOM=1;
- output: `poolgeom_NNNN.dat` every 1 ns, one line per pool-connected interface segment: z1 r1 z2 r2 (µm, VOF frame, z = 0 at the original face) and the cell-centred liquid velocity uz ur (m/s).

**it15 PLUTO setup:** T099 fetches it from the workstation. Needed: pluto.ini, definitions.h, lip_tables/crater.txt and the grid. These determine the wall mode (ring wall vs sunk crater, CROWN_W sign) and the floor frame.

## Step 1: wall table (scripts/poolgeom_wall.py; cloud, no PLUTO)
**Rasterise each ns onto the PLUTO cell centres.**
- Wall = (solid below the original face, as in the it15 control) ∪ (pool-connected liquid above the face).
- Liquid inside test: an upward ray in z at fixed r, counting interface-segment crossings (even–odd).
  - The pool liquid above the face is closed below by the face plane, so unordered segments are enough.
- Overhangs are preserved, because the test is per cell and not a height function.

**Frame transform face→PLUTO floor:** fixed by T099 and frozen in the S-v1a amendment before any run. Candidate: z_P = z_V + D_P(t), where D_P is the control's crater depth from crater.txt, so the original face sits at the control's rim level.

**Wall normal velocity per fluid|wall face:**
- the liquid velocity of the nearest interface segment, projected on the face normal;
- for frozen-solid cells it is zero.

**Output:** lip_tables/wall_<scen>.bin with a header (n_t, t0, dt, NX1, NX2), then for each ns uint8 solid[j][i], float w_r[j][i] and float w_z[j][i]. Linear-in-time interpolation of solid is NOT used: the mask switches at the ns nearest g_time. The 2 ns cadence check uses every second frame.

**Self-checks:**
- the wall volume against the VOF V_up + crater ledger;
- breakup timing against crown.log H_conn;
- displacement per ns against the cell size.

## Step 2: PLUTO moving wall (pluto/lip; astra review before any run)
**a. Geometry.** solid_w() reads the wall table when lip_tables/wall.bin exists (the same switch style as crater.txt). The table is frozen per full step at t_wall, as today.

**b. Moving-wall reflection.** Applies in FluidInterfaceBoundary (ghost fill) and plm_states 7b (face states): in the wall frame, v_n,ghost = 2 w_n − v_n, and the tangential velocity is copied (free slip). The wall velocity is looked up from the table by the (g_i, g_j) pencil index and the sweep direction. The check is that the relative mass flux through a wall face is zero.

**c. Swept cells, cover and uncover.**
- **Cover:** a fluid cell that becomes wall hands its conserved content to the nearest fluid cell along the wall's normal direction, not always upward. If that cell is on another rank, the transfer goes through a per-step MPI exchange. A failed transfer is booked and fails the ledger gate.
- **Uncover:** a newly released cell is filled by volume-weighted extrapolation from fluid neighbours. Its mass and energy are taken from those neighbours, so nothing is created, and booked. It is no longer filled with cold ambient gas.
- **Wall work:** p dV work and the wall impulse go into the ledger.

**d. Source replay.** The control's admitted Knight/PE budgets per ring and per step are written to a file in the control run and replayed exactly in the moving-wall run at the original floor cells. If such a cell is covered by liquid, the run flags the pair invalid (PREREG item 4).

## Step 3: verification gates (before any S4 reading; tolerances frozen in a dated amendment first)
1. **Ledger:** per step and cumulative, for gas mass, Cu, momentum (z) and total energy, against sources, boundary fluxes, wall impulse and p dV.
2. **Static regression:** wall velocity 0 with the v1x4 mask must reproduce the v1x4 solution, including a thin wall crossing an MPI boundary.
3. **Analytic piston:** sources off, planar ideal gas. Check shock speed, post-shock p and v, impulse and work, plus a retreat leg for refill. Run at 2 resolutions, and with a split restart.

## Step 4: paired runs
G0wr moving (X and F) against the control with replayed sources, then C0 imaging and the PREREG metrics: E, G, per-frame residuals, aspect ratio, shock, early light and L730/L300.

## Order of work
Step 1 (cloud) runs in parallel with T099. Steps 2a–2d are written in the cloud and reviewed by astra (Junlin account). Then gates on bvrop8c or the workstation, then the paired runs.
