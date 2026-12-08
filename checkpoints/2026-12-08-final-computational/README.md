# Final computational checkpoint — 8 December 2026

| Result | Value |
|---|---:|
| Regional contributing area | 402.489 km² |
| Debe / Penal pilot areas | 21.6711 / 2.1627 km² |
| Pre-ocean downstream route | 6.962346 km |
| Consistent nonnegative HAND ≤ 2 m across all three thresholds | 70.2927 km² (17.4645%) |
| Negative HAND in any threshold | 15.084 km² |
| Mapped road-way length within the regional area | 1,189.398648 km |
| Mapped road-way length in the three-threshold low class | 277.698222 km (23.3478%) |
| Relative road density in that class | 1.336871 times regional average |
| HAND assignments independently checked | 1,341,630 |
| Exported road segments reconciled | 74,011 |

The seven-check final audit passed. Accumulation and raw HAND reconstruction residuals were zero. Numerical reproducibility does not establish actual terrain, water-level or flood accuracy.

## Final integrated terrain and infrastructure screening (8 December 2026)

The results/ directory contains the run reports and limitations.

- Coastal exclusion: preserve land DSM values, mask WBM ocean class 1, and rerun unweighted GRASS D8. The V5 pre-ocean route has 190 cells and length 6,962.346 m; the end is 7.946 m from OSM coastline and 15.654 m from the nearest mapped Godineau River line. These are planar proximity metrics, not a surveyed outlet. CRS equivalence, exact dimensions and pixel geometry were required; permitted origin discrepancy was 1 mm (observed 0.035868 mm); no resampling in the alignment audit.
- Independent geographic alignment: union planar buffers of mapped lines at 30, 60, 120 m before intersecting the route; all-waterway alignment 53.6201%, 58.8594%, 66.8324%. OSM completeness and lineage are not established.
- Channel conditioning: lower selected OSM river cells by 0, 0.5, 1, 2 and 3 m on the same grid and ocean mask; 3,469 river cells selected. Recompute fixed-outlet catchments and route metrics. Nonzero scenarios fail to preserve Debe and/or regional contributing areas. At 0.5 m, the fixed Debe contributing area falls to one cell. Alternative outlets within 30, 60 and 120 m are diagnostic only, ranked by Jaccard similarity; at 0.5 m the best Debe alternative is 108.17 m away and recovers 80.52% of control cells. Retain V6B00. Lowering is hypothetical, not bathymetry; reuse of conditioning lines for alignment is not independent validation.
- Regional HAND: first downstream threshold cell, including self, on the D8 graph clipped at the fixed regional junction. Thresholds 100/500/1000 cells equal 0.09/0.45/0.90 km². Retain raw elevation differences; negative values take precedence over low-HAND votes and remain separately flagged. Evaluate 0.5/1/2/3/5 m. The 2 m consensus contains 78,103 all-three-low cells, 10,420 two-low, 24,751 one-low, 317,176 none-low and 16,760 negative-in-any cells. No prediction of flood depth, probability or inundation extent.
- Infrastructure: single archived OSM country PBF, source URL and SHA-256 recorded. Convert with GDAL OSM lines and points; select specified highway and place types. Split projected straight road segments at raster boundaries, use half-open cell membership, sum mapped way lengths by class/category. Distinct overlapping ways may double count; bridges may be elevated; place nodes are not population or settlement footprints. Source coverage unverified.
- Final audit: verify original PBF, HAND, consensus and infrastructure hashes; check all 15 catchment masks and Jaccard results, ocean exclusion and pilot partition; verify every regional D8 edge and local accumulation conservation; independently check 1,341,630 reference assignments and elevations; reconstruct all five consensus rasters; reconcile 74,011 exported road segments and place locations. No fresh GRASS simulation, independent PBF re-extraction or independent geoid recomputation in this final audit. Visual map review, source completeness, vertical datum reconciliation and physical flood validation remain outstanding.

## Figures

- [18_Regional_HAND_Thresholds](maps/18_Regional_HAND_Thresholds.png)
- [19_Regional_HAND_Consensus_2m](maps/19_Regional_HAND_Consensus_2m.png)
- [20_Regional_HAND_Consensus_Sensitivity](maps/20_Regional_HAND_Consensus_Sensitivity.png)
- [21_Regional_Infrastructure_Screening](maps/21_Regional_Infrastructure_Screening.png)
- [22_Road_HAND_Class_Length](maps/22_Road_HAND_Class_Length.png)

## Reproducibility and distribution scope

- This is a results-only checkpoint, not a self-contained executable archive. Local raster, PBF and GeoPackage inputs remain outside Git pending redistribution review. Source reports retain recorded hashes for those omitted files. Local home paths in JSON are redacted where needed; SOURCE_PROVENANCE.csv records original and published hashes.
- Scripts are copies of the distributed Python source files. SCRIPT_PROVENANCE.csv records whether identical bytes were found in Downloads, not whether those bytes were executed. Some earlier interactive audit scripts are not bundled. The scripts use local run folders and QGIS/GDAL; they are not a turnkey portable workflow.
- OSM data: © OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. Terrain source: Copernicus DEM. SWOT observations: NASA/CNES SWOT mission. This checkpoint does not relicense third-party data.
- Figure 14 is not included; Figures 18–22 have hash checks but have not been independently visually reviewed. Earlier atlas and SWOT checkpoints are retained.
- Geoid difference is a recorded diagnostic (~0.112960 m mean), not a datum reconciliation.
- Physical validation, hydrologic/hydraulic simulation, observed inundation and road-level surveys remain outstanding.
