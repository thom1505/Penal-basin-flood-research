# Penal–Debe regional catchments and HAND terrain screening

Development checkpoint: 7 December 2026. Author: Rheal Thomas.

These results are transcribed from the local QGIS console logs supplied by the researcher. They represent numerical model checks, not independent field validation. The atlas script checks the classified raster and continuous difference against the raw HAND values before exporting. `reproduce_hand.py` provides an independent rerun of the HAND propagation using the existing D8 inputs.

## Data and methods

Copernicus DSM 30 m, reprojected to WGS 84 / UTM zone 20N (EPSG:32620), bilinear resampling. Original raster: 757 × 626; expanded V2: 757 × 826, with 200 additional rows (6 km) north. Grid spacing 30 m, cell area 900 m²; V2 footprint 562.7538 km². The V2 valid cell count (625,282) includes any valid water cells; it is not a land-area estimate. Original/expanded elevation overlap RMSE 0.082073 m measures agreement, not vertical accuracy.

GRASS GIS 8.5 `r.watershed`: unweighted single-flow direction (`-s`), convergence 5, no flow-weight raster or threshold; `r.water.outlet` used with the V2 direction grid and cell-centre coordinates. Trial 04 outlet (667113.2329, 1127608.2913); Trial 05 outlet (669363.2329, 1124728.2913). Trial 03 area 19.8081 km²; Trial 04 21.6711 km², a net increase of 9.41%. The earlier model weighting was not established and resampled terrain differs slightly, so this is not an isolated boundary-only experiment.

D8 upstream traversal uses orthogonal and diagonal cell distances. Slope: GDAL Horn, degrees, scale 1, no edge computation. Polygonization: four-neighbour connectivity, retaining both Debe features. Perimeter and compactness are raster-resolution dependent. Drainage density is extracted stream-segment length per area at experimental accumulation thresholds.

HAND: propagate the elevation of the first downstream drainage cell upstream along the D8 network; stream initiation thresholds 100 and 500 cells (0.09 and 0.45 km²). Raw signed values retained. Original screening rasters clip negative values to zero; atlas HAND maps instead flag negative raw values explicitly. The 2 m sensitivity map excludes cells with negative HAND in either scenario from the agreement classes. The difference raster is signed HAND 500 minus HAND 100; atlas map 08 displays its absolute magnitude and separately flags excluded cells.

## Catchments and drainage

| Metric | Debe Trial 04 | Penal Trial 05 |
|---|---:|---:|
| Area (km²) | 21.6711 | 2.1627 |
| Cells | 24079 | 2403 |
| Perimeter (km) | 31.68 | 10.74 |
| Minimum elevation (m) | 0.673 | 4.156 |
| Maximum elevation (m) | 63.682 | 47.957 |
| Mean elevation (m) | 17.616 | 17.765 |
| Relief (m) | 63.009 | 43.800 |
| Mean slope (degrees) | 4.194 | 4.168 |
| Median slope (degrees) | 4.165 | 3.519 |
| Maximum slope (degrees) | 18.720 | 15.847 |
| 95th percentile slope (degrees) | 8.956 | 10.225 |
| Below 2 degrees (%) | 30.853 | 30.129 |
| Above 15 degrees (%) | 0.025 | 0.166 |
| Compactness coefficient | 1.92 | 2.06 |
| Longest upstream path (km) | 11.8694 | 3.2922 |
| Mean path gradient (%) | 0.4973 | 1.1872 |
| Drainage density at 100 cells (km/km²) | 2.5374 | 2.5188 |
| Drainage density at 500 cells (km/km²) | 1.4055 | 1.3558 |
| Drainage density at 1000 cells (km/km²) | 1.1099 | 0.2645 |

Combined area 23.8338 km²; 26,482 unique cells; zero overlap, missing elevation/slope, negative accumulation within catchments, invalid polygon geometries or outer boundary cells. Every cell connects to its candidate outlet. Trial 04 downstream path 11.918 km; Penal settlement-reference path 19.541 km (not the Trial 05 outlet-to-boundary length). Shared downstream cells: 230. First shared cell (665043.2329, 1128448.2913), accumulation −389,728, indicating boundary uncertainty; both routes terminate at the western computational boundary. Physical channel alignment, catchment representativeness and downstream completeness are unverified.

## HAND model and sensitivity

| Metric | HAND 100 | HAND 500 |
|---|---:|---:|
| Drainage cells | 1710 | 939 |
| Assigned cells | 26482 | 26482 |
| Unassigned cells | 0 | 0 |
| Negative raw cells | 487 | 469 |
| Coverage (%) | 100 | 100 |

| 2 m classification | Cells | Area (km²) | Percent of domain |
|---|---:|---:|---:|
| Above in both | 17117 | 15.4053 | 64.636 |
| Within in both | 7354 | 6.6186 | 27.770 |
| HAND 100 only | 1399 | 1.2591 | 5.283 |
| HAND 500 only | 29 | 0.0261 | 0.110 |
| Negative raw in either | 583 | 0.5247 | 2.201 |

Negative in both: 373 cells. Of the 25,899 non-flagged cells, 10,076 (38.90%) differ by more than 1 m. Mean signed difference 1.6786 m; mean absolute difference 1.7373 m; maximum absolute difference 14.9778 m. Consistent low-relative-height area: Debe 6.1245 km² (28.261%); Penal 0.4941 km² (22.846%). The detailed CSV is generated from the actual raster by the atlas script.

## Reproduction and maps

1. Load the existing context layers in QGIS 3.44 (road, town and waterway networks). The optional `Penal_Atlas_Context.gpkg` can also supply those layers if placed in Downloads.
2. Place the listed analysis inputs in Downloads (or adjust `D` in the scripts). Run `scripts/reproduce_hand.py` to compare reconstructed HAND outputs against the original six rasters. Run in a fresh output folder if repeating.
3. Run `scripts/build_atlas.py` from the QGIS Python editor. It checks the masks, grids and sensitivity class counts, then exports eight A3 landscape PNG maps at 300 DPI and creates a map manifest and catchment statistics CSV.
4. Review visual quality, source attribution, and geographic alignment. The source context date and licence/redistribution permissions must be checked. The regional sub-basin backdrop uses original D8 rasters, not a regenerated V2 regional basin network.

## Limitations and next research steps

These are experimental terrain screening maps, not flood depth, frequency or hazard maps. The 2 m height and accumulation thresholds are sensitivity assumptions rather than calibrated hydraulic parameters. A 30 m DSM may contain buildings, vegetation, water and drainage artefacts; negative HAND requires investigation. No rainfall trend, runoff hydrograph, design discharge or tidal boundary has yet been established. The two candidate catchments do not cover the entire regional floodplain. Next: independent flood observations, channel and culvert geometry, downstream boundary/domain review, rainfall records and frequency analysis, land cover/soil information, HEC-HMS and HEC-RAS development and historical event validation.

## References

- Nobre et al. (2011), *Height Above the Nearest Drainage – a hydrologically relevant new terrain model*, Journal of Hydrology, 404, 13–29. https://www.sciencedirect.com/science/article/pii/S0022169411002599
- GRASS GIS `r.watershed`: https://grass.osgeo.org/grass-stable/manuals/r.watershed.html
- GRASS GIS `r.water.outlet`: https://grass.osgeo.org/grass-stable/manuals/r.water.outlet.html
- QGIS 3.44 map rendering and printing: https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/composer.html
- Context attribution (verify provenance): © OpenStreetMap contributors, https://www.openstreetmap.org/copyright
