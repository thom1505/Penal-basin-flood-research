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

## Research Map Gallery

The Penal Basin Flood Research Framework incorporates
an eight-map computational research atlas generated
directly from GIS datasets using QGIS, GRASS GIS,
GDAL and Python.

### Research Summary

| Research parameter | Result |
|---|---:|
| Expanded terrain domain | 562.7538 km2 |
| Terrain resolution | 30 m |
| Debe Trial 04 catchment | 21.6711 km2 |
| Penal Trial 05 catchment | 2.1627 km2 |
| Combined candidate catchment area | 23.8338 km2 |
| Catchment overlap | 0% |
| HAND computational coverage | 100% |
| Shared downstream drainage cells | 230 |
| Consistent low-relative-height terrain | 6.6186 km2 |
| Flagged HAND uncertainty | 0.5247 km2 |
| Mean absolute HAND difference | 1.7373 m |

### Figure 01 - Regional Watershed Analysis

Regional D8 sub-basins, drainage networks, roads, settlements and verified candidate catchment boundaries.

![Regional Watershed Analysis](checkpoints/2026-12-07-hand-atlas/maps/01_Regional_Watersheds.png)


### Figure 02 - Regional Terrain Elevation

Expanded 30 m Copernicus surface elevation model used to investigate regional topographic controls.

![Regional Terrain Elevation](checkpoints/2026-12-07-hand-atlas/maps/02_Terrain_Elevation.png)


### Figure 03 - Catchment Terrain Slope

Terrain gradient distribution and identification of low-gradient areas within the candidate catchments.

![Catchment Terrain Slope](checkpoints/2026-12-07-hand-atlas/maps/03_Terrain_Slope.png)


### Figure 04 - Hydrological Drainage Connectivity

Candidate outlets, longest upstream flow paths and modelled shared downstream drainage routes.

![Hydrological Drainage Connectivity](checkpoints/2026-12-07-hand-atlas/maps/04_Drainage_Connectivity.png)


### Figure 05 - HAND 100 Terrain Screening

Relative terrain elevation using a stream initiation threshold of 100 cells or 0.09 km2.

![HAND 100 Terrain Screening](checkpoints/2026-12-07-hand-atlas/maps/05_HAND_100.png)


### Figure 06 - HAND 500 Terrain Screening

Relative terrain elevation using a stream initiation threshold of 500 cells or 0.45 km2.

![HAND 500 Terrain Screening](checkpoints/2026-12-07-hand-atlas/maps/06_HAND_500.png)


### Figure 07 - HAND Sensitivity and Uncertainty

Identification of 6.6186 km2 of consistent low-relative-height terrain and 0.5247 km2 of flagged elevation uncertainty.

![HAND Sensitivity and Uncertainty](checkpoints/2026-12-07-hand-atlas/maps/07_HAND_Sensitivity_2m.png)


### Figure 08 - HAND Model Sensitivity Magnitude

Spatial distribution of absolute differences between the HAND 100 and HAND 500 scenarios.

![HAND Model Sensitivity Magnitude](checkpoints/2026-12-07-hand-atlas/maps/08_HAND_Absolute_Difference.png)


### Scientific limitations

The catchments have been numerically verified but
require independent physical validation.

The HAND maps represent experimental relative terrain
height screening, not validated flood depths, flood
probabilities or inundation extents.

The regional watershed backdrop uses the original
D8 domain. Candidate catchment boundaries use the
expanded V2 model.

Further research will incorporate historical rainfall,
observed flood extents, drainage infrastructure,
HEC-HMS and HEC-RAS.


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




