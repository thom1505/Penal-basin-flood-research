# Penal Basin Flood Research Framework

### Integrated Geospatial, Hydrological and Uncertainty-Aware Flood Susceptibility Research

![Python](https://img.shields.io/badge/Python-3.12-blue)
![QGIS](https://img.shields.io/badge/QGIS-3.44-green)
![GRASS GIS](https://img.shields.io/badge/GRASS_GIS-8.5-green)
![Sentinel-1](https://img.shields.io/badge/Satellite-Sentinel--1-blue)
![Status](https://img.shields.io/badge/Computational_Audit-Passed-green)

**Principal Researcher:** Rheal Thomas

**Study Area:** Penal-Debe, Trinidad and Tobago

**Last Updated:** 8 December 2026

## Introduction - Addressing Recurrent Flooding in Southern Trinidad

For many years, communities within Penal, Debe and the wider
South Oropouche River Basin have experienced recurrent flooding,
resulting in damage to homes, loss of personal possessions,
destruction of agricultural crops, business disruption and
restricted access to essential public services.

For affected families, flooding represents a recurring financial
burden, a threat to livelihoods and personal safety, and an
obstacle to sustainable community development.

Flood events documented in 2022, 2024, 2025 and January 2026
demonstrate the continuing relevance of this problem.

Despite ongoing drainage maintenance and mitigation interventions,
there remains a need for a comprehensive understanding of the
watershed and the interacting factors contributing to flooding.

Rainfall intensity, upstream runoff, terrain characteristics,
river connectivity, drainage infrastructure, land-use changes
and downstream hydraulic conditions may collectively influence
the extent and severity of flooding.

### Purpose of the Research

The Penal Basin Flood Research Framework was developed to
address this challenge through an integrated, scientifically
informed and reproducible engineering approach.

The framework combines geospatial analysis, computational
hydrology, digital terrain modelling, satellite observations,
infrastructure mapping and uncertainty assessment.

The research examines a regional contributing watershed of
402.489 square kilometres, extending the investigation beyond
individual communities and isolated drainage channels.

### How the Framework Can Assist

The framework is intended to support engineers, planners,
regional corporations, disaster management agencies and
infrastructure authorities in:

- Identifying potentially flood-susceptible communities.
- Understanding upstream and downstream drainage connectivity.
- Screening roads and other infrastructure for potential exposure.
- Prioritizing rivers, drains, culverts and bridges for investigation.
- Supporting rainfall-runoff and hydraulic model development.
- Evaluating proposed flood mitigation interventions.
- Prioritizing field surveys and monitoring investments.
- Supporting long-term capital infrastructure planning.
- Strengthening climate adaptation and disaster preparedness.

The objective is to provide an evidence-based foundation for
coordinated watershed management rather than relying exclusively
on reactive interventions following flood events.

### Current Research Achievements

The research has completed 120 HAND screening-height comparisons
and 16 negative HAND tolerance experiments.

A significant finding was that negative HAND terrain represents
only 3.75% of the regional watershed but contains approximately
41.60% of the historical dual-orbit radar candidates.

The refined uncertainty-aware screening framework prioritizes
81.2223 square kilometres, approximately 20.18% of the watershed,
while including all 1310 dual-orbit radar candidate pixels
identified for the historical event of 27 November 2022.

Independent assessment using Sentinel-1 observations
acquired on 16 November 2024 retained the same
screening configuration without recalibration.

The framework included 100% of dual-orbit candidates
and 90.87% of either-orbit candidates in the independent
event, while prioritizing 20.18% of the study watershed.

These findings demonstrate the potential to focus engineering
investigations and limited technical and financial resources
on priority areas.

The results are exploratory and event-informed. Independent
physical validation, additional historical event testing and
hydraulic calibration remain necessary.

### Long-Term Vision

The ultimate objective is not simply to produce flood maps.

It is to develop a practical engineering decision-support
framework that contributes to reducing recurring flood losses,
protecting vulnerable communities, strengthening infrastructure
resilience and supporting more effective public investment.

Although the initial case study focuses on Penal-Debe,
the methodology is being developed with the longer-term
ambition of supporting other flood-prone watersheds throughout
Trinidad and Tobago and the wider Caribbean.

### Documented Flooding and Community Impacts

- [ODPM - November 2022 flood response](https://odpm.gov.tt/2022/12/18/odpms-riverine-flood-adverse-weather-coordination-report/)
- [November 2022 - Agricultural flood losses](https://newsday.co.tt/2022/11/12/penal-farmer-warns-of-high-produce-prices-after-flooding/)
- [November 2024 - Flood impacts in Penal](https://newsday.co.tt/2024/11/14/flood-stress-in-penal/)
- [June 2025 - Flash flooding in Penal](https://newsday.co.tt/2025/06/11/penal-hit-by-street-flash-flooding/)
- [November 2025 - Recurring flooding and mitigation](https://newsday.co.tt/2025/11/20/flash-flooding-in-penal-corporation-says-mitigation-works-coming/)
- [January 2026 - Further reported flooding](https://newsday.co.tt/2026/01/23/no-major-damage-after-jan-22-flash-flooding/)


## Research at a Glance

| Research Indicator | Current Result |
|---|---:|
| Regional watershed | 402.489 km2 |
| Native terrain cells | 447210 |
| HAND assignments verified | 1341630 |
| Comparative sensitivity experiments | 120 |
| Mapped road-way length | 1189.40 km |
| Road-way length in strict HAND class | 277.70 km |
| Negative HAND terrain | 15.084 km2 |
| Full Phase 8C investigation area | 85.3767 km2 |
| Refined Phase 8D investigation area | 81.2223 km2 |
| Watershed prioritized (Phase 8D) | 20.18% |
| Dual-orbit radar candidates included | 1310 of 1310 |
| Either-orbit radar candidates included | 2566 of 2588 |
| Historical satellite events assessed | 2 |
| Independent dual-orbit inclusion | 84 of 84 |
| Independent either-orbit inclusion | 189 of 208 |
| Independent native-cell inclusion (either orbit) | 87.5% |
| Phase 9C comparative records | 112 |
| Historical missed pixels investigated | 41 |
| Computational verification | Passed |
| Independent physical validation | Outstanding |


<!-- NEGATIVE_HAND_TOLERANCE_8D -->

## Phase 8D - Negative HAND Tolerance Sensitivity

Sixteen comparative experiments assessed eight negative
HAND tolerance scenarios against dual-orbit and
either-orbit satellite candidate definitions.

The experiment retained the original terrain elevations,
drainage network and HAND values.

| Tolerance (m) | Combined area (km2) | Both included | Either included |
|---|---:|---:|---:|
| 0 | 70.2927 | 58.40% | 64.03% |
| 0.1 | 73.4202 | 64.35% | 71.68% |
| 0.25 | 76.2867 | 75.11% | 82.69% |
| 0.5 | 78.7536 | 90.92% | 93.32% |
| 0.75 | 80.2575 | 99.08% | 98.38% |
| 1 | 81.2223 | 100.00% | 99.15% |
| 2 | 83.3463 | 100.00% | 99.15% |
| All negative | 85.3767 | 100.00% | 99.15% |


### Principal findings

A 1 m maximum negative HAND tolerance was the smallest
tested tolerance retaining all 1310 dual-orbit candidates.

The refined investigation area is 81.2223 km2,
approximately 20.18% of the regional watershed.

It includes 100% of dual-orbit candidates and 99.15%
of either-orbit candidates for the historical event
of 27 November 2022.

Compared with the unrestricted Phase 8C framework,
the refined screen reduces the prioritized area by
4.1544 km2 without losing additional radar candidates.

The additional negative HAND uncertainty area is
reduced from 15.0840 to 10.9296 km2.

The maximum absolute negative HAND magnitude at
dual-orbit candidate cells is approximately 0.76045 m.

### Scientific limitations

The 1 m tolerance is an exploratory screening
parameter, not a verified DEM accuracy threshold.

The remaining 4.1544 km2 of negative HAND terrain
retains its unresolved uncertainty classification.

The selected parameters were informed by the same
historical event used for evaluation.

At this development stage, independent historical
event testing was outstanding. Phase 9C subsequently
completed one independent temporal assessment.
Physical validation and additional events remain outstanding.

![Tolerance sensitivity](checkpoints/2026-12-08-negative-hand-tolerance/figures/35_Negative_HAND_Tolerance_Tradeoff.png)

[Phase 8D research checkpoint](checkpoints/2026-12-08-negative-hand-tolerance/README.md)


<!-- INDEPENDENT_ASSESSMENT_9CD -->

## Independent Historical Event Assessment - Phases 9C and 9D

The uncertainty-aware HAND screening framework has now
been evaluated against two historical Sentinel-1A events:
27 November 2022 and 16 November 2024.

The 2022 event informed framework development.
The 2024 event was assessed without recalibration.

### Frozen research configuration

| Parameter | Retained configuration |
|---|---:|
| Terrain baseline | V6B00 |
| Regional watershed | 402.489 km2 |
| Native terrain resolution | 30 m |
| Satellite export grid | 10 m |
| HAND drainage thresholds | 100, 500, 1000 cells |
| Strict HAND screening height | 2 m |
| Negative HAND tolerance | 1 m |
| Investigation-priority area | 81.2223 km2 |
| Watershed prioritized | 20.18% |

### Independent screening performance

| Indicator | 2022 development | 2024 independent |
|---|---:|---:|
| Dual-orbit candidate pixels | 1310 | 84 |
| Dual-orbit pixels captured | 1310 | 84 |
| Dual-orbit inclusion | 100% | 100% |
| Either-orbit candidate pixels | 2588 | 208 |
| Either-orbit pixels captured | 2566 | 189 |
| Either-orbit inclusion | 99.15% | 90.87% |
| Dual-orbit spatial enrichment | 4.9554 | 4.9554 |
| Either-orbit spatial enrichment | 4.9133 | 4.5027 |
| Common watershed observation coverage | 100% | 100% |

Phase 9C completed 112 comparative experimental records
across seven screening methods, four radar references,
two evaluation domains and two historical events.

For the independent event, the proposed framework
captured 189 either-orbit pixels compared with 188
for conventional HAND 100, while reducing the
screening footprint by approximately 22.35%.

Strict consensus retained higher spatial enrichment,
illustrating a trade-off between candidate inclusion
and investigation area.

### Native-resolution assessment

| Indicator | 2022 | 2024 |
|---|---:|---:|
| Dual-orbit occupied terrain cells | 246 | 17 |
| Dual-orbit cells captured | 246 | 17 |
| Native dual-orbit inclusion | 100% | 100% |
| Either-orbit occupied terrain cells | 500 | 40 |
| Either-orbit cells captured | 489 | 35 |
| Native either-orbit inclusion | 97.8% | 87.5% |
| Missed native cells | 11 | 5 |

Native-cell aggregation reduces the risk of interpreting
multiple satellite pixels within the same terrain cell
as independent observations.

Spatial dependence nevertheless remains.

### Spatial missed-candidate investigation

Phase 9D examined all 41 missed historical candidate
pixels using the original terrain and drainage information.

All 19 independent-event missed pixels occurred in
nonnegative HAND terrain and were evening-only detections.

These pixels occupied five native terrain cells and
formed two eight-neighbour spatial clusters.

Three missed pixels occurred within 30 m of the
priority footprint. The other 16 occurred more
than 100 m away.

The maximum independent-event distance to the
priority footprint was approximately 207.81 m.

These exceptions require further investigation.
Potential explanations include local surface ponding,
unrepresented drainage, terrain limitations and
radar classification uncertainty.

No causal mechanism has been established.

### Cross-event spatial transferability

Only one identical satellite candidate pixel and
two common occupied native terrain cells occurred
across the two historical events.

The spatial overlap was therefore very limited.

The retained screening framework demonstrated
preliminary temporal and spatial transferability,
despite the different candidate distributions.

### Scientific significance and limitations

The proposed methodology provides a computationally
reproducible means of prioritizing areas for further
engineering investigation.

The 2024 event provides independent temporal testing,
but it remains within the same regional watershed.

Radar candidates are not field-verified flood labels.
Radar non-detection does not establish flood absence.

Neither the 2 m HAND height nor the 1 m negative
HAND tolerance represents a validated flood-depth
or DEM-accuracy threshold.

Additional independent events, other watersheds,
rainfall records, field surveys and hydraulic modelling
are required before operational predictive reliability
can be established.

### Research evidence

- [Phase 9C independent assessment](./checkpoints/2026-12-08-independent-event-assessment/README.md)
- [Phase 9D missed-candidate investigation](./checkpoints/2026-12-08-missed-candidate-investigation/README.md)

### Current development priorities

- [x] Independent historical satellite assessment
- [x] Native terrain-cell performance assessment
- [x] Spatial missed-candidate investigation
- [x] Cross-event spatial overlap assessment
- [ ] Historical rainfall and acquisition timing analysis
- [ ] Rainfall frequency and extreme-event analysis
- [ ] Systematic scientific literature and novelty review
- [ ] Independent physical terrain and outlet verification
- [ ] HEC-HMS rainfall-runoff modelling
- [ ] HEC-RAS hydraulic modelling
- [ ] Hydraulic calibration and validation
- [ ] Infrastructure mitigation scenarios

<!-- INDEPENDENT_ASSESSMENT_9CD_END -->

## Latest Research Maps

### Regional Study Area

![Study area](checkpoints/2026-12-07-location-map/maps/00_Penal_Debe_Location_Map.png)

### Uncertainty-Aware Flood Susceptibility Screening

![Negative HAND investigation](checkpoints/2026-12-08-negative-hand-investigation/figures/33_Negative_HAND_Radar_Overlap.png)

### Whole-Watershed Investigation Priority

![Whole watershed assessment](checkpoints/2026-12-08-negative-hand-investigation/figures/34_Whole_Watershed_Priority.png)

### Infrastructure Exposure Screening

![Infrastructure screening](checkpoints/2026-12-08-final-computational/maps/21_Regional_Infrastructure_Screening.png)


### Independent November 2024 Screening Performance

![Independent performance](checkpoints/2026-12-08-independent-event-assessment/figures/36_Independent_Event_Performance.png)

### Independent Screening Efficiency

![Screening efficiency](checkpoints/2026-12-08-independent-event-assessment/figures/37_Independent_Screening_Efficiency.png)

### Independent Spatial Assessment

![Independent spatial assessment](checkpoints/2026-12-08-independent-event-assessment/figures/38_Independent_Event_Spatial_Assessment.png)

### Native Terrain-Cell Performance

![Native cell performance](checkpoints/2026-12-08-missed-candidate-investigation/figures/40_Native_Cell_Performance.png)

### Missed-Candidate Spatial Distribution

![Missed candidate distribution](checkpoints/2026-12-08-missed-candidate-investigation/figures/41_Missed_Candidate_Spatial_Distribution.png)

## Scientific Documents and Results

- [Research manuscript](docs/research_manuscript.md)
- [Phase 9C independent assessment](checkpoints/2026-12-08-independent-event-assessment/README.md)
- [Phase 9D spatial investigation](checkpoints/2026-12-08-missed-candidate-investigation/README.md)
- [Detailed methodology](documentation/METHODOLOGY.md)
- [Regional computational audit](checkpoints/2026-12-08-final-computational/README.md)
- [Sentinel-1 satellite comparison](checkpoints/2026-12-08-sentinel1-hand-comparison/README.md)
- [120 HAND sensitivity experiments](checkpoints/2026-12-08-hand-height-sensitivity/README.md)
- [Negative HAND investigation](checkpoints/2026-12-08-negative-hand-investigation/README.md)
- [NASA SWOT investigation](checkpoints/2026-12-08-swot-screening/README.md)

## Scientific Integrity

The research is computationally audited but remains
exploratory. Satellite radar candidates are not
independently verified flood inundation.

The uncertainty-aware framework was developed using
the evaluated historical event. Additional events,
physical observations and hydraulic calibration
are required to establish predictive reliability.

This repository is not an operational flood forecasting
or validated flood-risk assessment system.

---

## Earlier Research Development and Technical History

The following material documents earlier research stages.
Some historical milestones have since been superseded.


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

The repository is public and does not require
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

<!-- RESEARCH_UPDATE_20261208_START -->

## Latest Research Findings - 8 December 2026

### Computational Watershed Convergence

The V5 regional contributing area converged to
402.4890 km2 at the fixed upstream junction.

| Model | Regional area (km2) |
|---|---:|
| V2 | 350.8704 |
| V3 | 398.0376 |
| V4 | 402.4881 |
| V5 | 402.4890 |

The V4-V5 comparison passed all 11 numerical tests,
with 99.999776% spatial agreement.

### Historical Drainage Evidence

Historical research by Sangster et al. (2020)
was incorporated into the investigation.

- 15 historical drainage maintenance locations.
- 11 candidate locations matched by name.
- Four locations remain unmatched.
- Matching success: 73.33%.

These matches require manual confirmation and do
not constitute physical flood validation.

### V6-A Coastal Boundary Sensitivity

The Copernicus Water Body Mask was introduced
to investigate artificial offshore drainage
continuation.

| Parameter | V5 | V6-A |
|---|---:|---:|
| Downstream route cells | 460 | 190 |
| Route length (km) | 18.4175 | 6.9623 |
| Ocean route vertices | 270 | 0 |
| Terminal direction | -4 | -2 |

The ocean-mask experiment reduced the downstream
route length by approximately 62.2%.

The pre-ocean drainage route was preserved.
The corrected endpoint remains a candidate
coastal outlet, not a physically verified mouth.

### SWOT Satellite Observation Research

NASA SWOT satellite data were incorporated to
investigate potential water surface elevation
constraints for future hydraulic modelling.

| SWOT product | Catalogue granules |
|---|---:|
| Pixel Cloud | 373 |
| 100 m Raster | 234 |
| River Single Pass | 1440 |
| Sea Surface Height | 114 |

Catalogue counts do not represent confirmed
local measurements or unique flood events.

### Comparative Satellite Quality Assessment

| Region | August 086F | September 068F | September 069F |
|---|---:|---:|---:|
| Domain nominal WSE | 0 | 12533 | 16335 |
| Non-ocean nominal WSE | 0 | 84 | 482 |
| Regional watershed | 0 | 0 | 116 |
| Debe | 0 | 0 | 3 |
| Penal | 0 | 0 | 0 |
| Drainage corridor | 0 | 0 | 29 |

August acquisition: 5 August 2023, pass 423.

September acquisitions: 9 September 2023, pass 242.

Granules are evaluated separately to avoid
double-counting overlapping observations.

### Satellite Footprint Screening

| Indicator | Result |
|---|---:|
| Nominal corridor observations | 29 |
| Footprints overlapping ocean | 2 |
| Footprints overlapping river cells | 15 |
| Strict exploratory candidates | 11 |
| Strict screening retention | 37.93% |
| Joint nominal WSE and water-area quality | 0 |
| Median corridor WSE uncertainty | 0.114 m |

The 11 retained observations are exploratory
candidates, not validated hydraulic measurements.

### Figure 15 - SWOT Observation Distribution

![SWOT Observation Distribution](checkpoints/2026-12-08-swot-screening/maps/15_SWOT_Observation_Distribution.png)

### Figure 16 - Longitudinal Water Surface Elevation

![SWOT Longitudinal Profile](checkpoints/2026-12-08-swot-screening/maps/16_SWOT_Longitudinal_WSE_Profile.png)

### Figure 17 - Satellite Footprint Screening

![SWOT Footprint Screening](checkpoints/2026-12-08-swot-screening/maps/17_SWOT_Footprint_Screening.png)

### Research Evidence

- [SWOT research checkpoint](checkpoints/2026-12-08-swot-screening/README.md)
- [Satellite footprint results](checkpoints/2026-12-08-swot-screening/results/SWOT_corridor_summary.json)
- [September observation audit](checkpoints/2026-12-08-swot-screening/results/September_069F_Audit.json)
- [Complete methodology](documentation/METHODOLOGY.md)

### Updated Research Roadmap

- [x] Computational watershed convergence
- [x] Pilot HAND sensitivity investigation
- [x] Historical drainage evidence screening
- [x] Numerical ocean-mask sensitivity experiment
- [x] SWOT satellite data acquisition
- [x] Satellite quality-control verification
- [x] Comparative satellite observation analysis
- [x] Native pixel footprint screening
- [x] Satellite research figures 15-17
- [ ] Independent physical outlet validation
- [ ] Vertical datum reconciliation
- [ ] Higher-resolution SWOT PIXC investigation
- [x] Two historical Sentinel-1 event assessments
- [ ] Additional independent events
- [x] Regional multi-threshold HAND modelling
- [ ] Rainfall frequency and trend analysis
- [ ] HEC-HMS rainfall-runoff modelling
- [ ] HEC-RAS hydraulic modelling
- [ ] Independent hydraulic calibration and validation
- [ ] Ensemble data assimilation
- [ ] Infrastructure mitigation scenarios

Numerical verification does not establish physical
accuracy. No flood-depth estimation or satellite
data assimilation has yet been performed.

<!-- RESEARCH_UPDATE_20261208_END -->


<!-- FINAL_COMPUTATIONAL_20261208_START -->
## Final computational checkpoint — 8 December 2026

See [the final computational checkpoint](checkpoints/2026-12-08-final-computational/README.md) for reports, verification records, figures and source code. The V6B00 ocean-excluded, unburned terrain is the retained numerical baseline; no physical validation or flood-risk estimate is claimed.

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

<!-- FINAL_COMPUTATIONAL_20261208_END -->

## Historical Sentinel-1 Comparison

The 27 November 2022 Sentinel-1A event comparison
was computationally completed on 8 December 2026.

The strict three-threshold HAND consensus captured
100% of eligible dual-orbit radar candidates while
screening approximately 18.14% of eligible terrain.

This is an exploratory satellite comparison and not
independently validated flood prediction accuracy.

[View the satellite research checkpoint, results and maps](checkpoints/2026-12-08-sentinel1-hand-comparison/README.md)

