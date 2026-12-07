# Penal Basin Flood Research Framework

## Overview

A reproducible hydrological and hydraulic research
framework for investigating flooding, rainfall variability,
drainage characteristics and infrastructure vulnerability
in Penal and the South Oropouche region, Trinidad and Tobago.

## Research Objectives

- Investigate historical rainfall variability and extremes.
- Assess relationships between rainfall and persistent flooding.
- Delineate and validate contributing watersheds.
- Evaluate topographic and drainage characteristics.
- Investigate infrastructure and hydraulic constraints.
- Assess climate and land-use scenarios.
- Develop reproducible flood-modelling workflows.

## Research Capabilities

### Implemented

- Copernicus 30 m digital elevation model processing
- Coordinate transformation to EPSG:32620
- D8 and MFD flow accumulation
- Drainage direction modelling
- Watershed delineation
- Stream network extraction
- Road and waterway mapping
- Boundary uncertainty diagnostics
- Computational domain expansion
- Unweighted D8 flow accumulation verification

### Planned

- Watershed sensitivity analysis
- HAND flood susceptibility modelling
- Rainfall frequency and extreme-event analysis
- HEC-HMS rainfall-runoff modelling
- HEC-RAS hydraulic modelling
- Infrastructure impact assessment
- Climate scenario simulation
- Historical flood validation

## Current Research Results

| Parameter | Result |
|---|---:|
| Original DEM footprint | 426.4938 km2 |
| Expanded DEM footprint | 562.7538 km2 |
| DEM resolution | 30 m |
| Northern extension | 6 km |
| Expanded raster cells | 625282 |
| Valid terrain coverage | 100% |
| Overlap elevation RMSE | 0.082073 m |
| Trial 03 catchment | 19.8081 km2 |
| Original outlet accumulation | -21885 |
| Expanded outlet accumulation | +24079 |
| Expected Trial 04 area | 21.6711 km2 |

Trial 04 remains pending. The physical suitability
of the selected outlet requires verification.

## Software Environment

- QGIS 3.44.16
- GRASS GIS 8.5.0
- GDAL 3.13.3
- Python 3.12.16
- NumPy
- Git and GitHub

Planned modelling software:

- HEC-HMS
- HEC-RAS

## Installation

Clone the repository:

    git clone https://github.com/thom1505/Penal-basin-flood-research.git

Open the available GIS datasets using QGIS.
Access to the private repository requires authorization.

## Repository Organization

The proposed development structure includes:

- data: source and processed datasets
- documentation: methodology and technical reports
- scripts: reproducible computational workflows
- tests: numerical verification
- examples: demonstration models
- maps: geographical and analytical outputs
- models: hydrological and hydraulic models
- results: simulations and sensitivity analysis
- checkpoints: versioned research milestones

## Documentation

See the checkpoints directory for research progress,
numerical results and outstanding validation requirements.

## Research Limitations

This framework is under active development.

The Copernicus elevation product is a digital surface
model and is not a substitute for surveyed channel geometry.

Positive flow accumulation does not establish complete
watershed accuracy.

The original flow weighting configuration requires verification.

Historical rainfall trends and flood mechanisms remain
research hypotheses requiring empirical validation.

## Author

Rheal Thomas

## Development Status

Experimental research framework.
Not a validated operational flood forecasting system.

## Licence

Project software licensing and third-party data
redistribution permissions are to be established.
