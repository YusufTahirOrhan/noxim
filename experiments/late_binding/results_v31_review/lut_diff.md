# A2: the tables for the traffic of each scenario against the tables for uniform traffic (experiments_v31.py a2_tables)

One table per (size, scenario, mask): the generator call of round 23 (`experiments_v23._gen`: `--rho` 0.01 on 2x2 / 0.01 on 3x3 / 0.001 on 4x4, `--fault-mask` of the cell, `--entry-model both`)
plus `--demand-table` = the traffic table of the cell at its Lsat load (the fourth load of the stored ladder), and a profile name that nothing reads. Nine
scenarios fault-free, and uniform and hotspot with the north VL of every chiplet faulty; three sizes: 33 tables in `luts_v31/` (not in the repository; made
again by `python3 experiments_v31.py a2_tables`, and checked against `tables_v31.json`, which has the selected VL of every key of every table and the md5 of
each file). The table for uniform traffic is the file of round 23 that the old runs read (`luts/v23/lut_<size>_<mask>.yaml`, `reuse_check.md`).

A table has three selections. `exits`: the exit VL of a source router (`source_exit` of the `entries` items; it does not depend on the destination chiplet).
`entries_by_destination`: the entry VL of a destination router; `DeFT_P` reads `exits` and this. `entries`: the entry VL of a (source router, destination
chiplet) (`destination_entry` of the `entries` items); `DeFT_B` reads `exits` and this. A **key with demand** is a source router that sends to another
chiplet (`exits`), a destination router that receives from another chiplet (`entries_by_destination`), or a (source router, destination chiplet) with
demand between them (`entries`). Only these keys are looked up in a run of the scenario: the simulator looks a table up per packet, by the source and the
destination of the packet, and reads the selected VL of the item and nothing else of it for the route (`src/DeftVerticalLinkLut.cpp`,
`src/routingAlgorithms/Routing_DEFT.cpp`). So a row whose selected VLs are the same in every key with demand makes the same run, statistic for statistic.

## The check against the numbers of `PROMPT.md` (`DeFT_P`)

Keys with demand whose VL differs, `exits` / `entries_by_destination`; in brackets the number of `PROMPT.md` ("Where we are"), which is zero for every
scenario that its table does not list.

| scenario | 2x2 | 3x3 | 4x4 |
|---|---|---|---|
| uniform | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| localized | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| hotspot | 0 / 12 (0 / 12) | 0 / 9 (0 / 9) | 0 / 9 (0 / 9) |
| chipperm | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| chiptrans | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| movinghot | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| tornado | 12 / 8 (12 / 8) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| neighbour | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| randperm | 4 / 3 (4 / 3) | 3 / 3 (3 / 3) | 1 / 2 (1 / 2) |
| uniform+f | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| hotspot+f | 6 / 18 (6 / 18) | 6 / 18 (6 / 18) | 6 / 18 (6 / 18) |

**Cells that agree with `PROMPT.md`: 33 of 33.**

The VL of the hot router under hotspot, fault-free (`DeFT_P`): its share of the inter-chiplet demand into its chiplet with the table for uniform traffic ->
with the table for the traffic. 2x2: 49.0 -> 36.2 % (`PROMPT.md`: 49.0 -> 36.2 %); 3x3: 65.7 -> 57.1 % (`PROMPT.md`: 65.7 -> 57.1 %); 4x4: 76.5 -> 70.6 % (`PROMPT.md`: 76.5 -> 70.6 %).

## Per cell: keys with demand whose selected VL differs, and what is run

`differ / keys with demand`. `DeFT_P_T` is run where `exits` or `entries_by_destination` differ, `DeFT_B_T` where `exits` or `entries` differ; elsewhere the
`_T` row **is** the existing row (the same selected VL in every key that a run of the scenario looks up) and is not run.

| size | scenario | `exits` | `entries_by_destination` | `entries` | `DeFT_P_T` | `DeFT_B_T` |
|---|---|---|---|---|---|---|
| 2x2 | uniform | 0 / 64 | 0 / 64 | 0 / 192 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 2x2 | localized | 0 / 64 | 0 / 64 | 0 / 192 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 2x2 | hotspot | 0 / 64 | 12 / 64 | 0 / 192 | **run** (B1) | = `DeFT_B`, not run |
| 2x2 | chipperm | 0 / 64 | 0 / 64 | 44 / 64 | = `DeFT_P`, not run | **run** (B2) |
| 2x2 | chiptrans | 0 / 32 | 0 / 32 | 24 / 32 | = `DeFT_P`, not run | **run** (B2) |
| 2x2 | movinghot | 0 / 64 | 0 / 64 | 0 / 192 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 2x2 | tornado | 12 / 48 | 8 / 48 | 32 / 48 | **run** (B1) | **run** (B2) |
| 2x2 | neighbour | 0 / 64 | 0 / 64 | 44 / 128 | = `DeFT_P`, not run | **run** (B2) |
| 2x2 | randperm | 4 / 49 | 3 / 49 | 11 / 49 | **run** (B1) | **run** (B2) |
| 2x2 | uniform+f | 0 / 64 | 0 / 64 | 0 / 192 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 2x2 | hotspot+f | 6 / 64 | 18 / 64 | 10 / 192 | **run** (B1) | differs from `DeFT_B`; not in this round (B2 is without faults) |
| 3x3 | uniform | 0 / 144 | 0 / 144 | 0 / 1152 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 3x3 | localized | 0 / 144 | 0 / 144 | 0 / 1152 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 3x3 | hotspot | 0 / 144 | 9 / 144 | 390 / 1152 | **run** (B1) | **run** (B2) |
| 3x3 | chipperm | 0 / 128 | 0 / 128 | 65 / 128 | = `DeFT_P`, not run | **run** (B2) |
| 3x3 | chiptrans | 0 / 96 | 0 / 96 | 73 / 96 | = `DeFT_P`, not run | **run** (B2) |
| 3x3 | movinghot | 0 / 144 | 0 / 144 | 0 / 1152 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 3x3 | tornado | 0 / 144 | 0 / 144 | 48 / 144 | = `DeFT_P`, not run | **run** (B2) |
| 3x3 | neighbour | 0 / 144 | 0 / 144 | 107 / 384 | = `DeFT_P`, not run | **run** (B2) |
| 3x3 | randperm | 3 / 130 | 3 / 130 | 59 / 130 | **run** (B1) | **run** (B2) |
| 3x3 | uniform+f | 0 / 144 | 0 / 144 | 0 / 1152 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 3x3 | hotspot+f | 6 / 144 | 18 / 144 | 301 / 1152 | **run** (B1) | differs from `DeFT_B`; not in this round (B2 is without faults) |
| 4x4 | uniform | 0 / 256 | 0 / 256 | 0 / 3840 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 4x4 | localized | 0 / 256 | 0 / 256 | 0 / 3840 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 4x4 | hotspot | 0 / 256 | 9 / 256 | 1440 / 3840 | **run** (B1) | **run** (B2) |
| 4x4 | chipperm | 0 / 256 | 0 / 256 | 189 / 256 | = `DeFT_P`, not run | **run** (B2) |
| 4x4 | chiptrans | 0 / 192 | 0 / 192 | 150 / 192 | = `DeFT_P`, not run | **run** (B2) |
| 4x4 | movinghot | 0 / 256 | 0 / 256 | 0 / 3840 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 4x4 | tornado | 0 / 256 | 0 / 256 | 92 / 256 | = `DeFT_P`, not run | **run** (B2) |
| 4x4 | neighbour | 0 / 256 | 0 / 256 | 257 / 768 | = `DeFT_P`, not run | **run** (B2) |
| 4x4 | randperm | 1 / 241 | 2 / 241 | 103 / 241 | **run** (B1) | **run** (B2) |
| 4x4 | uniform+f | 0 / 256 | 0 / 256 | 0 / 3840 | = `DeFT_P`, not run | = `DeFT_B`, not run |
| 4x4 | hotspot+f | 6 / 256 | 18 / 256 | 982 / 3840 | **run** (B1) | differs from `DeFT_B`; not in this round (B2 is without faults) |

`DeFT_P_T` is run in 10 cells (2x2 hotspot; 2x2 tornado; 2x2 randperm; 2x2 hotspot+f; 3x3 hotspot; 3x3 randperm; 3x3 hotspot+f; 4x4 hotspot; 4x4 randperm; 4x4 hotspot+f).
`DeFT_B_T` is run in 17 fault-free cells (2x2 chipperm; 2x2 chiptrans; 2x2 tornado; 2x2 neighbour; 2x2 randperm; 3x3 hotspot; 3x3 chipperm; 3x3 chiptrans; 3x3 tornado; 3x3 neighbour; 3x3 randperm; 4x4 hotspot; 4x4 chipperm; 4x4 chiptrans; 4x4 tornado; 4x4 neighbour; 4x4 randperm).

`PROMPT.md` on `DeFT_B` on 2x2: its tables differ under chipperm (44 of 64 entries with demand), chiptrans (24 of 32), tornado, neighbour and randperm, and
not under uniform, localized, hotspot and movinghot. This file, 2x2, `entries`: uniform 0 of 192; localized 0 of 192; hotspot 0 of 192; chipperm 44 of 64; chiptrans 24 of 32; movinghot 0 of 192; tornado 32 of 48; neighbour 44 of 128; randperm 11 of 49.

Keys without demand: a table for the traffic can differ from the table for uniform traffic in keys that the scenario never uses (a router without demand
has weight zero, and its VL is then chosen by distance and by the order of the search). They change no run. Counts over all keys are in `tables_v31.json`
(`*_diff_all`).

## How uneven the tables are: the largest share of one VL

For each chiplet, the inter-chiplet demand of the scenario that leaves it (or enters it) is split over its VLs by the table; the cell shows the largest
share of one VL over all chiplets, in per cent, with the table for uniform traffic -> with the table for the traffic. With four VLs and an even split the
share is 25.0 (33.3 with one VL faulty).

| size | scenario | outgoing (`exits`) | incoming, `DeFT_P` (`entries_by_destination`) | incoming, `DeFT_B` (`entries`) |
|---|---|---|---|---|
| 2x2 | uniform | 25.0 -> 25.0 | 25.0 -> 25.0 | 25.0 -> 25.0 |
| 2x2 | localized | 25.0 -> 25.0 | 25.0 -> 25.0 | 25.0 -> 25.0 |
| 2x2 | hotspot | 25.4 -> 25.4 | 49.0 -> 36.2 | 25.1 -> 25.1 |
| 2x2 | chipperm | 25.0 -> 25.0 | 25.0 -> 25.0 | 75.0 -> 25.0 |
| 2x2 | chiptrans | 25.0 -> 25.0 | 25.0 -> 25.0 | 75.0 -> 25.0 |
| 2x2 | movinghot | 25.0 -> 25.0 | 25.0 -> 25.0 | 25.0 -> 25.0 |
| 2x2 | tornado | 33.3 -> 25.0 | 33.3 -> 25.0 | 75.0 -> 25.0 |
| 2x2 | neighbour | 25.0 -> 25.0 | 25.0 -> 25.0 | 37.5 -> 25.0 |
| 2x2 | randperm | 40.0 -> 30.8 | 33.3 -> 30.8 | 60.0 -> 30.8 |
| 2x2 | uniform+f | 37.5 -> 37.5 | 37.5 -> 37.5 | 33.3 -> 33.3 |
| 2x2 | hotspot+f | 37.9 -> 37.5 | 57.5 -> 37.5 | 33.6 -> 33.4 |
| 3x3 | uniform | 25.0 -> 25.0 | 25.0 -> 25.0 | 25.0 -> 25.0 |
| 3x3 | localized | 25.0 -> 25.0 | 25.0 -> 25.0 | 25.0 -> 25.0 |
| 3x3 | hotspot | 25.5 -> 25.5 | 65.7 -> 57.1 | 25.2 -> 25.2 |
| 3x3 | chipperm | 25.0 -> 25.0 | 25.0 -> 25.0 | 43.8 -> 25.0 |
| 3x3 | chiptrans | 25.0 -> 25.0 | 25.0 -> 25.0 | 62.5 -> 25.0 |
| 3x3 | movinghot | 25.0 -> 25.0 | 25.0 -> 25.0 | 25.0 -> 25.0 |
| 3x3 | tornado | 25.0 -> 25.0 | 25.0 -> 25.0 | 68.8 -> 25.0 |
| 3x3 | neighbour | 25.0 -> 25.0 | 25.0 -> 25.0 | 42.5 -> 25.0 |
| 3x3 | randperm | 30.8 -> 30.8 | 30.8 -> 30.8 | 46.2 -> 30.8 |
| 3x3 | uniform+f | 37.5 -> 37.5 | 37.5 -> 37.5 | 33.6 -> 33.6 |
| 3x3 | hotspot+f | 37.9 -> 37.5 | 71.4 -> 57.1 | 33.7 -> 33.7 |
| 4x4 | uniform | 25.0 -> 25.0 | 25.0 -> 25.0 | 25.0 -> 25.0 |
| 4x4 | localized | 25.0 -> 25.0 | 25.0 -> 25.0 | 25.0 -> 25.0 |
| 4x4 | hotspot | 25.5 -> 25.5 | 76.5 -> 70.6 | 25.1 -> 25.1 |
| 4x4 | chipperm | 25.0 -> 25.0 | 25.0 -> 25.0 | 81.2 -> 25.0 |
| 4x4 | chiptrans | 25.0 -> 25.0 | 25.0 -> 25.0 | 93.8 -> 25.0 |
| 4x4 | movinghot | 25.0 -> 25.0 | 25.0 -> 25.0 | 25.0 -> 25.0 |
| 4x4 | tornado | 25.0 -> 25.0 | 25.0 -> 25.0 | 62.5 -> 25.0 |
| 4x4 | neighbour | 25.0 -> 25.0 | 25.0 -> 25.0 | 50.5 -> 25.0 |
| 4x4 | randperm | 36.4 -> 30.8 | 36.4 -> 30.8 | 53.3 -> 30.8 |
| 4x4 | uniform+f | 37.5 -> 37.5 | 37.5 -> 37.5 | 33.3 -> 33.3 |
| 4x4 | hotspot+f | 37.9 -> 37.5 | 80.4 -> 70.6 | 33.4 -> 33.4 |

## Solver and time

The `exits` and `entries_by_destination` problems have 16 points and are solved by the exact dynamic programme of the generator, on every size. The `entries`
problems (one per destination chiplet) have 48 points on 2x2 (dynamic programme), 128 on 3x3 and 240 on 4x4; above 64 points the generator solves them as a
mixed-integer programme of the same objective, as in round 5: scipy 1.18.1 (`scipy.optimize.milp`, which calls the HiGHS solver built into scipy), numpy 2.5.4, Python 3.14.4; options `mip_rel_gap` 0 and a time limit of 3600 s per problem. The generator
stops with an error if a problem is not solved to optimality; none did.

| size | uniform | localized | hotspot | chipperm | chiptrans | movinghot | tornado | neighbour | randperm | uniform+f | hotspot+f |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2x2 | 17 s | 16 s | 109 s | 3 s | 1 s | 17 s | 1 s | 6 s | 1 s | 1 s | 8 s |
| 3x3 | 5 s | 5 s | 8 s | 3 s | 3 s | 6 s | 3 s | 4 s | 3 s | 4 s | 4 s |
| 4x4 | 22 s | 22 s | 24 s | 8 s | 6 s | 24 s | 6 s | 10 s | 7 s | 20 s | 34 s |

Seconds of one generator call (one table, all its problems), several calls at a time on the PC. The line parser that reads the tables for this file was
checked against a YAML parser on 17 tables (every 2x2 table and every hotspot and randperm table): the same selected VLs.
