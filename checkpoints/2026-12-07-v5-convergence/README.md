# Regional fixed-junction computational convergence

Rheal Thomas | 7 December 2026 | Copernicus DSM, 30 m | EPSG:32620

## Scope and method

This milestone uses researcher-supplied QGIS logs and the local JSON output files. It establishes numerical stability at the selected upstream junction (665043.2329 E, 1128448.2913 N), not the physical boundary of the entire South Oropouche basin. The original pilot catchments are retained. GRASS GIS unweighted single-flow direction (D8), no positive-accumulation override; V2–V5 comparisons preserve overlapping terrain exactly. V3 adds 6 km west and east; V4 adds 3 km on every side; V5 adds 6 km east only. Each increment is a research choice, not a hydrological standard.

| Version | Domain cells | Catchment cells | Catchment area (km²) | Regional signed accumulation | Regional negative cells |
|---|---:|---:|---:|---:|---:|
| V2 | 625282 | 389856 | 350.8704 | -389728 | 2693 |
| V3 | 955682 | 442264 | 398.0376 | 442264 | 0 |
| V4 | 1392282 | 447209 | 402.4881 | 447209 | 0 |
| V5 | 1597482 | 447210 | 402.4890 | 447210 | 0 |

V4–V5: one added cell (900 m²), none removed, 0.0002236091% area change, 99.9997763914% Jaccard agreement, no retained-cell direction changes. East clearance increased from 60 m to 6060 m (cell-step convention). All 11 proposed numerical acceptance checks passed for this comparison. The thresholds are <1% area change and >=99% Jaccard overlap. A single successful expansion comparison does not prove global convergence under other terrain, routing or outlet assumptions.

Pilot catchments: Debe 21.6711 km² and Penal 2.1627 km²; both had 100% spatial stability, no overlap and complete containment at the fixed junction. Other contributing terrain: 378.6552 km². Two pilot HAND scenarios reproduce all six stored outputs; regional HAND is not yet implemented.

## Physical validation remains outstanding

The common downstream route has 460 cells and length 18.417476 km, including 281 cells at or below zero surface elevation. Both V4 and V5 routes end at the same computational grid exit, approximately 653553.233 E, 1139848.291 N, code -4. These elevations do not identify ocean cells, and a computational exit is not a verified river mouth. Independent coastline/water-body data and mapped or surveyed channels are needed. Compare the watershed against independent physical boundaries and observed floods; investigate tidal/backwater conditions, infrastructure and surface-model limitations before hydraulic modelling. No rainfall trend has been established.

## Atlas and reproducibility

Maps 01–08 are the earlier pilot research atlas. Maps 09–11 document V5 partition, cumulative domain change and downstream elevation diagnostics. A locator on map 10 identifies the single added cell without representing its actual area. The V5 script and atlas scripts are retained along with available previous diagnostic and HAND code, JSON outputs and source-file hashes. Earlier V2–V4 intermediate scripts run from the QGIS temporary editor may not be present; their JSON results are preserved. Raw DEM and context datasets remain local pending redistribution review.
