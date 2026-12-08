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

## Regional Watershed Map

![Regional Watershed Map](checkpoints/2026-12-07-expanded-d8/maps/Penal_Regional_Watershed_Map.png)

## Regional catchments and HAND research atlas

**Development milestone: 7 December 2026.** Two candidate catchments have been numerically verified; D8 routes converge downstream within the model. Experimental HAND terrain screening and sensitivity analysis have been completed for these catchments.

| Parameter | Result |
|---|---:|
| Debe Trial 04 area (km2) | 21.6711 |
| Penal Trial 05 area (km2) | 2.1627 |
| Combined non-overlapping area (km2) | 23.8338 |
| HAND coverage | 100% of 26482 cells |
| Within 2 m in both HAND scenarios (km2) | 6.6186 |
| Negative raw HAND in either scenario (km2) | 0.5247 |
| Mean absolute HAND difference (m) | 1.7373 |

![Updated regional watershed map](checkpoints/2026-12-07-hand-atlas/maps/01_Regional_Watersheds.png)

![HAND sensitivity map](checkpoints/2026-12-07-hand-atlas/maps/07_HAND_Sensitivity_2m.png)

### Research map suite
- [Map 1](checkpoints/2026-12-07-hand-atlas/maps/01_Regional_Watersheds.png)
- [Map 2](checkpoints/2026-12-07-hand-atlas/maps/02_Terrain_Elevation.png)
- [Map 3](checkpoints/2026-12-07-hand-atlas/maps/03_Terrain_Slope.png)
- [Map 4](checkpoints/2026-12-07-hand-atlas/maps/04_Drainage_Connectivity.png)
- [Map 5](checkpoints/2026-12-07-hand-atlas/maps/05_HAND_100.png)
- [Map 6](checkpoints/2026-12-07-hand-atlas/maps/06_HAND_500.png)
- [Map 7](checkpoints/2026-12-07-hand-atlas/maps/07_HAND_Sensitivity_2m.png)
- [Map 8](checkpoints/2026-12-07-hand-atlas/maps/08_HAND_Absolute_Difference.png)

[Methods, results, limitations and reproduction instructions](checkpoints/2026-12-07-hand-atlas/README.md) | [HAND statistics](checkpoints/2026-12-07-hand-atlas/results/HAND_Sensitivity_Statistics.csv)

These maps show modelled relative terrain height, not validated inundation or flood risk. Physical channel connectivity, regional boundary completeness, rainfall trends and hydraulic controls remain unverified.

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
- [ ] Watershed sensitivity analysis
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


