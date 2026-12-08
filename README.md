# Penal Basin Flood Research Framework

![Python](https://img.shields.io/badge/Python-3.12-blue)
![QGIS](https://img.shields.io/badge/QGIS-3.44-green)
![GRASS GIS](https://img.shields.io/badge/GRASS_GIS-8.5-green)
![Status](https://img.shields.io/badge/Status-Research_in_Development-orange)

The Penal Basin Flood Research Framework is a
reproducible computational research project designed
to investigate flooding, watershed hydrology,
rainfall variability and infrastructure vulnerability
in Penal and the South Oropouche region,
Trinidad and Tobago.

## Research Capabilities

The framework currently incorporates:

* Digital elevation model processing
* D8 and MFD flow accumulation
* Drainage direction modelling
* Watershed delineation
* Stream network extraction
* Road and waterway mapping
* Catchment boundary uncertainty analysis
* Computational domain sensitivity analysis

* HAND terrain screening (implemented on two candidate catchments)

Planned capabilities include:
* Extreme rainfall frequency analysis
* HEC-HMS rainfall-runoff modelling
* HEC-RAS hydraulic modelling
* Drainage infrastructure assessment
* Climate and land-use scenario analysis
* Historical flood validation

## Research Objectives

The research investigates the mechanisms responsible
for persistent flooding in Penal and examines
the relationships between:

1. Rainfall variability and extreme rainfall events
2. Watershed topography
3. Surface runoff and drainage connectivity
4. River and drainage infrastructure
5. Downstream hydraulic and tidal conditions
6. Land-use change and development

## Current Research Results

| Parameter | Result |
|---|---:|
| Original DEM footprint | 426.4938 km2 |
| Expanded DEM footprint | 562.7538 km2 |
| DEM resolution | 30 m |
| Northern DEM extension | 6 km |
| Expanded raster cells | 625282 |
| Valid terrain coverage | 100% |
| Elevation overlap RMSE | 0.082073 m |
| Trial 03 catchment area | 19.8081 km2 |
| Original outlet accumulation | -21885 |
| Expanded outlet accumulation | +24079 |
| Verified Trial 04 area | 21.6711 km2 |

Trial 04 delineation is numerically verified. Physical outlet validation remains pending.

## Detailed Research Methodology

The research adopts an integrated computational framework
combining geospatial analysis, watershed delineation,
numerical stress testing, HAND terrain screening,
rainfall-runoff modelling and hydraulic simulation.

[Read the complete research methodology](documentation/METHODOLOGY.md)

The methodology documents:

- Research design and hypotheses
- Terrain preprocessing and DEM development
- D8 drainage modelling
- Catchment physical characterization
- Computational domain convergence
- Numerical verification and stress testing
- HAND modelling and sensitivity analysis
- Planned physical drainage validation
- Planned HEC-HMS and HEC-RAS implementation
- Calibration and independent flood validation
- Infrastructure and flood mitigation scenarios
- Research reproducibility and limitations

## Research Map Gallery

### Figure 00 - Study area location: Penal and Debe

The location map places the V5 fixed-junction contributing area (Trial 09, **402.4890 km2**) in southern Trinidad, with the Debe and Penal pilot catchments, mapped roads, settlements and rivers, and Copernicus 30 m surface elevation. The inset locates the pilot areas at a larger scale.

![Penal-Debe study area location](checkpoints/2026-12-07-location-map/maps/00_Penal_Debe_Location_Map.png)

[Map generation script](checkpoints/2026-12-07-location-map/scripts/Penal_Location_Map.py) | [Map audit](checkpoints/2026-12-07-location-map/results/location_map_audit.json)

Context: [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Existing context layers may have limited coverage beyond the original study extent. Numerical catchment boundaries and surface elevations do not establish the physical watershed outlet or flood extent.


### Latest milestone: V5 regional numerical convergence

At the fixed upstream junction, Trial 09 delineates **402.4890 km2**. All 11 numerical acceptance tests passed for V4-V5; only one cell was added (0.000224% area variation, 99.999776% Jaccard agreement). The pilot catchments retained 100% spatial agreement. This is not physical validation of the entire South Oropouche watershed or its coastal outlet.

| Version | Regional contributing area (km2) |
|---|---:|
| V2 | 350.8704 |
| V3 | 398.0376 |
| V4 | 402.4881 |
| V5 | 402.4890 |

[Regional methods, results and limitations](checkpoints/2026-12-07-v5-convergence/README.md) | [V4-V5 numerical results](checkpoints/2026-12-07-v5-convergence/results/V4_V5_Comparison.json) | [Pilot HAND results](checkpoints/2026-12-07-v5-convergence/PILOT_HAND_RESULTS.md)

### Figure 09 - Trial 09 regional watershed partition

![Trial 09 regional watershed partition](checkpoints/2026-12-07-v5-convergence/maps/09_Trial09_Regional_Partition.png)


### Figure 10 - V2-V5 cumulative convergence

![V2-V5 cumulative convergence](checkpoints/2026-12-07-v5-convergence/maps/10_V2_V5_Domain_Convergence.png)


### Figure 11 - Downstream route elevation audit

![Downstream route elevation audit](checkpoints/2026-12-07-v5-convergence/maps/11_Coastal_Route_Elevation_Audit.png)


### Figure 01 - Pilot regional watershed analysis

Historical pilot atlas (figures 01-08), based on earlier domains; not the final regional delineation.

![Pilot regional watershed analysis](checkpoints/2026-12-07-v5-convergence/maps/01_Regional_Watersheds.png)


### Figure 02 - Regional terrain elevation

![Regional terrain elevation](checkpoints/2026-12-07-v5-convergence/maps/02_Terrain_Elevation.png)


### Figure 03 - Terrain slope

![Terrain slope](checkpoints/2026-12-07-v5-convergence/maps/03_Terrain_Slope.png)


### Figure 04 - Pilot drainage connectivity

![Pilot drainage connectivity](checkpoints/2026-12-07-v5-convergence/maps/04_Drainage_Connectivity.png)


### Figure 05 - HAND 100 screening

![HAND 100 screening](checkpoints/2026-12-07-v5-convergence/maps/05_HAND_100.png)


### Figure 06 - HAND 500 screening

![HAND 500 screening](checkpoints/2026-12-07-v5-convergence/maps/06_HAND_500.png)


### Figure 07 - HAND sensitivity

![HAND sensitivity](checkpoints/2026-12-07-v5-convergence/maps/07_HAND_Sensitivity_2m.png)


### Figure 08 - HAND absolute difference

![HAND absolute difference](checkpoints/2026-12-07-v5-convergence/maps/08_HAND_Absolute_Difference.png)

The downstream route still ends at a computational grid exit. Independent coastline, mapped channels, outlet and flood validation remain outstanding. HAND maps are terrain screening, not flood depths or probabilities.

## Research Methodology

```mermaid
flowchart TD
    A[Copernicus DEM] --> B[Terrain Processing]
    B --> C[D8 and MFD Analysis]
    C --> D[Watershed Delineation]
    D --> E[Boundary Sensitivity Analysis]
    E --> F[Catchment Characterization]
    F --> G[HAND Flood Susceptibility]
    F --> H[HEC-HMS]
    H --> I[HEC-RAS]
    I --> J[Historical Flood Validation]
```

## Software Environment

* Python 3.12.16
* QGIS 3.44.16
* GRASS GIS 8.5.0
* GDAL 3.13.3
* NumPy
* Git

## Installation

Clone the repository:

```bash
git clone https://github.com/thom1505/Penal-basin-flood-research.git
```

The repository is currently private and requires
authorized access.

Open the available GIS datasets in QGIS.

## Organization

Proposed repository structure:

| Directory | Purpose |
|---|---|
| documentation | Research methodology |
| scripts | Computational workflows |
| tests | Numerical verification |
| examples | Demonstration models |
| data | Research datasets |
| maps | GIS and analytical maps |
| models | Hydrological and hydraulic models |
| results | Simulation results |
| checkpoints | Research development milestones |

## Development Roadmap

- [x] Initial DEM processing
- [x] D8 and MFD drainage modelling
- [x] Regional watershed mapping
- [x] Trial 03 catchment delineation
- [x] Expanded DEM development
- [x] Unweighted D8 model verification
- [x] Trial 04 delineation
- [x] Fixed-junction computational domain sensitivity (V2-V5; physical validation pending)
- [x] Experimental HAND modelling (two candidate catchments)
- [ ] Rainfall frequency analysis
- [ ] HEC-HMS integration
- [ ] HEC-RAS integration
- [ ] Historical flood validation

## Citing This Research

Provisional research citation:

Thomas, R. (2026). Penal Basin Flood Research
Framework. GitHub research repository.

## Author

Rheal Thomas

## Licence

Software licensing and third-party data redistribution
permissions remain to be established.

## Disclaimer

This project is under active research and development.
It is not a validated operational flood forecasting
system.

The selected watershed outlet, model completeness,
historical rainfall trends and flood mechanisms
require further validation.







