# T071 it3: read-only vmax log check

C G0wrr is deferred with no retry. B and C G0wr continue unchanged. This is an interim log extract, not the it3 endpoint handoff.

`lip vmax` selects the maximum **speed** on each rank and prints the temperature of that cell (`pluto/lip/lip_glue.c`). The table gives the highest logged temperature **among those cells** at each step, not the domain-wide maximum gas temperature. Indices are rank-local; ties at printed precision are listed in the companion logs. Times are the matching solver step headers in ns. No inference about ignition is made.

## B_G0wr (16 ranks; 208 raw lines)

Window: 30-45 ns inclusive.

| Step | t (ns) | Highest printed T (K) | Rank | Local (i,j) | No. tied |
|---:|---:|---:|---:|---|---:|
| 4000 | 30.6100 | 53760 | 0 | (3,48) | 1 |
| 5000 | 31.9550 | 69950 | 3 | (3,68) | 1 |
| 6000 | 33.2680 | 60340 | 4 | (3,62) | 1 |
| 7000 | 34.5450 | 48380 | 0 | (3,91) | 1 |
| 8000 | 35.7910 | 51650 | 0 | (3,93) | 1 |
| 9000 | 36.9300 | 50930 | 0 | (3,97) | 1 |
| 10000 | 38.1290 | 50650 | 0 | (3,99) | 1 |
| 11000 | 39.3050 | 51080 | 0 | (3,101) | 1 |
| 12000 | 40.4600 | 52010 | 0 | (3,102) | 1 |
| 13000 | 41.5960 | 51930 | 0 | (3,104) | 1 |
| 14000 | 42.7150 | 52130 | 0 | (3,106) | 1 |
| 15000 | 43.8200 | 54150 | 0 | (3,109) | 1 |
| 16000 | 44.9130 | 53510 | 0 | (3,112) | 1 |

Every original vmax line, tagged by time and rank: `results/T071/it3_vmax/B_G0wr.txt`.

## C_G0wr (16 ranks; 208 raw lines)

Window: 30-45 ns inclusive.

| Step | t (ns) | Highest printed T (K) | Rank | Local (i,j) | No. tied |
|---:|---:|---:|---:|---|---:|
| 4000 | 30.6170 | 53490 | 0 | (3,48) | 1 |
| 5000 | 31.9620 | 69570 | 3 | (3,68) | 1 |
| 6000 | 33.2750 | 59370 | 4 | (3,62) | 1 |
| 7000 | 34.5520 | 48130 | 0 | (3,91) | 1 |
| 8000 | 35.7980 | 51360 | 0 | (3,93) | 1 |
| 9000 | 36.8460 | 51150 | 0 | (3,96) | 1 |
| 10000 | 38.0470 | 50530 | 0 | (3,99) | 1 |
| 11000 | 39.2260 | 51450 | 0 | (3,100) | 1 |
| 12000 | 40.3820 | 51880 | 0 | (3,102) | 1 |
| 13000 | 41.5200 | 51780 | 0 | (3,104) | 1 |
| 14000 | 42.6400 | 51950 | 0 | (3,106) | 1 |
| 15000 | 43.7470 | 53690 | 0 | (3,109) | 1 |
| 16000 | 44.8410 | 53350 | 0 | (3,112) | 1 |

Every original vmax line, tagged by time and rank: `results/T071/it3_vmax/C_G0wr.txt`.

## C_G0wrr (32 ranks; 192 raw lines)

Window: after snapshot #12 through abort (ranks 14 and 15, after snapshot #15).

| Step | t (ns) | Highest printed T (K) | Rank | Local (i,j) | No. tied |
|---:|---:|---:|---:|---|---:|
| 4000 | 30.4630 | 58800 | 8 | (3,44) | 1 |
| 5000 | 31.8110 | 67380 | 9 | (3,66) | 1 |
| 6000 | 33.1280 | 73160 | 10 | (3,84) | 1 |
| 7000 | 34.4080 | 68070 | 12 | (9,78) | 1 |
| 8000 | 35.6560 | 61130 | 14 | (8,67) | 1 |
| 9000 | 36.8770 | 51120 | 0 | (3,96) | 1 |

Every original vmax line, tagged by time and rank: `results/T071/it3_vmax/C_G0wrr.txt`.

