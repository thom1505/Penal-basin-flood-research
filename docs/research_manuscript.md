# Rainfall Variability, Flood Dynamics and Hydrological Resilience in the Penal Basin, South Trinidad

## An Integrated Geospatial, Hydroclimatic and Hydrological Modelling Framework

**Author:** Rheal Thomas  
**Study Area:** Penal / South Oropouche Drainage Basin, Trinidad and Tobago  
**Research Status:** Work in Progress  
**Version:** 0.3.0\
**Date:** 8 December 2026

---

## Abstract

Recurrent flooding in the Penal-Debe region of southern
Trinidad presents persistent challenges for communities,
agriculture, transportation and infrastructure resilience.

This research develops an uncertainty-aware computational
framework integrating watershed delineation, drainage
sensitivity, Height Above the Nearest Drainage (HAND),
infrastructure exposure and satellite radar observations.

A regional contributing watershed of 402.489 km2 was
computationally delineated using a 30 m digital surface
model. HAND classifications were generated using drainage
initiation thresholds of 100, 500 and 1000 contributing cells.

The screening framework combines a strict 2 m
three-threshold HAND consensus with an explicitly
retained 1 m negative HAND uncertainty tolerance.

The resulting investigation-priority footprint comprises
81.2223 km2, or approximately 20.18% of the study watershed.

Sentinel-1A observations from 27 November 2022 informed
framework development. Observations acquired on
16 November 2024 provided an independent temporal
assessment without recalibration.

The proposed framework captured 100% of dual-orbit
radar candidates in both events and 99.15% and 90.87%
of either-orbit candidates in 2022 and 2024 respectively.

At the native 30 m terrain resolution, either-orbit
candidate inclusion was 97.8% and 87.5%, respectively.

The independent event produced 19 missed satellite
candidate pixels occupying five terrain cells and
forming two spatial clusters.

Only one identical candidate pixel and two common
occupied native terrain cells occurred across events.

These results provide preliminary evidence of temporal
and spatial screening transferability within the
study watershed and support further investigation of
uncertainty-aware flood susceptibility screening.

Satellite radar candidates are not verified inundation
observations. The methodology does not estimate validated
flood depths, discharge, annual exceedance probability
or operational flood risk.

Additional events, independent physical observations,
hydroclimatic analysis and hydraulic calibration remain
necessary.

**Keywords:** HAND, Sentinel-1, flood susceptibility,
terrain uncertainty, spatial transferability,
watershed modelling, Penal-Debe, infrastructure resilience.

---

## 1. Introduction

The Penal-Debe region of South Trinidad experiences recurrent flooding affecting residential communities, agricultural production, transportation infrastructure and commercial activities.

The region contains low-lying terrain and watercourses associated with the South Oropouche drainage system.

Preliminary reports suggest approximately 80,000 residents across 33 communities are served by the Penal-Debe Regional Corporation. These figures require verification against official demographic records.

The supplied historical research also identifies a reported estimate of approximately 30 flooding incidents over seven years, comprising 10 major and 20 minor events, with approximately $50 million in economic losses. The original source, reporting period and currency must be confirmed.

Despite recurring flooding, there is a need for a systematic investigation of basin-scale rainfall variability, hydrological response and interacting flood drivers.

---

## 2. Research Problem

A reported decline in annual rainfall in Penal appears inconsistent with recurring severe flooding.

However, declining annual precipitation does not necessarily imply declining flood hazard.

Annual rainfall aggregates can conceal changes in rainfall intensity, storm duration, rainfall concentration and antecedent catchment saturation.

Flood risk may also increase because of changes in:

- Land use and urbanisation.
- Drainage infrastructure.
- River conveyance capacity.
- Sedimentation.
- Downstream water levels.
- Tidal conditions.
- Population and infrastructure exposure.
- Catchment storage and infiltration characteristics.

The relationship between rainfall trends and flood occurrence therefore requires investigation using multiple hydrological and hydraulic variables.

---

## 3. Research Questions

1. Has annual rainfall in the Penal Basin changed significantly since 1981?

2. Have extreme rainfall events changed in frequency, magnitude or duration?

3. How closely do historical flooding incidents correspond with observed and satellite-derived rainfall?

4. What influence do antecedent rainfall and catchment saturation have on flood occurrence?

5. How do river conveyance, drainage limitations and downstream tidal conditions influence flood severity?

6. Can an integrated hydrological and hydraulic modelling framework reproduce historical flooding conditions?

7. Which infrastructure interventions provide the greatest potential reduction in flood risk?

---

## 4. Research Objectives

- Delineate the contributing watershed using digital elevation models and GIS.
- Develop a verified historical flood event inventory for 2016-2026.
- Extract long-term basin rainfall using CHIRPS.
- Compare satellite rainfall with available TTMS observations.
- Conduct statistical rainfall trend analysis.
- Evaluate extreme rainfall frequency and return periods.
- Develop rainfall-runoff models using HEC-HMS.
- Develop hydraulic flood simulations using HEC-RAS.
- Investigate downstream tidal and river boundary conditions.
- Evaluate climate and infrastructure intervention scenarios.
- Develop a reproducible flood resilience assessment framework.

---

## 5. Research Hypotheses

**H1:** Annual rainfall exhibits a statistically significant temporal trend within the study area.

**H2:** Changes in extreme rainfall characteristics are not necessarily consistent with changes in annual rainfall totals.

**H3:** Antecedent rainfall and catchment saturation improve the explanation of flood occurrence relative to daily rainfall alone.

**H4:** River conveyance limitations and downstream boundary conditions contribute to flood severity.

**H5:** Integrated hydrological and hydraulic modelling can identify infrastructure interventions that reduce flood exposure.

These hypotheses have not yet been tested.

---

## 6. Study Area

The proposed study area comprises the Penal watershed and its hydrological relationship with the South Oropouche drainage system in southern Trinidad.

The final study boundary will be established using DEM-based watershed delineation and verified drainage network information.

The Penal administrative boundary must not be assumed to correspond to the hydrological watershed boundary.

### 6.1 Preliminary Flood Hotspots

- Penal Rock Road.
- Clarke Road.
- Goodman Trace.
- Mulchan Trace.
- Suchit Trace.
- S.S. Erin Road.
- Rochard Road.
- Satnarine Trace.
- Batchyia.
- Barrackpore.
- Debe.
- Lowkie Trace.
- Kangawood Road.

---

## 7. Watershed Delineation

### 7.1 Proposed GIS Environment

Software:

- QGIS.
- GRASS GIS.
- Python.
- GeoPandas.
- Rasterio.

Elevation data:

- SRTM digital elevation model.
- Approximate spatial resolution: 30 metres.

Coordinate reference system:

- WGS 84 / UTM Zone 20N.
- EPSG:32620.

### 7.2 Delineation Procedure

1. Obtain digital elevation data.
2. Reproject the DEM.
3. Evaluate and correct DEM depressions where appropriate.
4. Generate flow direction.
5. Generate flow accumulation.
6. Identify the drainage network.
7. Establish and verify the watershed outlet.
8. Snap the outlet to the appropriate drainage cell.
9. Apply GRASS r.water.outlet.
10. Convert the watershed raster to vector format.
11. Calculate catchment area.
12. Verify watershed boundaries using available hydrographic information.

Proposed GRASS tools:

- r.watershed
- r.water.outlet
- r.to.vect

Area calculation in QGIS:

$area / 1000000

### 7.3 Preliminary Delineation Result

An initial extraction of a watershed polygon with DN = 1 produced an area of approximately 2.87 square kilometres.

This polygon represents a preliminary sub-catchment and must not be interpreted as the complete Penal Basin.

The initial pilot work was subsequently extended to a computational regional watershed of 402.489 km2 using baseline V6B00. Physical boundary and outlet verification remain outstanding.

An earlier working estimate suggested a basin area exceeding 100 square kilometres. This estimate remains unverified.

### 7.4 Proposed Watershed Characteristics

Following delineation, the following parameters will be extracted:

- Watershed area.
- Watershed perimeter.
- Maximum elevation.
- Minimum elevation.
- Mean elevation.
- Mean catchment slope.
- Main channel length.
- Drainage density.
- Stream order.
- Time of concentration.
- Catchment shape factor.
- Impervious surface coverage.
- Land-use distribution.
- Soil characteristics.

These parameters will support the hydrological model development.

---

## 8. Historical Flood Inventory

The following inventory was compiled from preliminary newspaper, weather and institutional source leads.

All entries require event-level source verification.

| Event | Reported Meteorological Trigger | Reported Rainfall | Reported Impacts |
|---|---|---|---|
| October 2018 | ITCZ | Not established | Severe nationwide flooding; reported national impacts of 150,000 people and 4,100 households |
| September 2019 | Tropical Storm Karen | Not established | Homes and farms affected in Penal-Debe |
| 10-13 December 2019 | ITCZ | 135.6 mm in Penal-Debe; separate report of 127 mm in two days | 22 areas flooded; water depths of 1.2 m; 15 families evacuated |
| 8 August 2020 | ITCZ thunderstorms | 121 mm in nine hours reported nationally | Flash flooding and landslides; two homes reportedly destroyed |
| 26 October 2022 | ITCZ thunderstorms | Not established | Penal Rock Road, Rochard Road, Satnarine Trace and Clarke Road |
| November 2022 | Prolonged rainfall and saturated soils | Not established | Five major watercourses reportedly flagged, including South Oropouche; 100,000 reportedly at risk |
| 11-14 June 2023 | Trough and tropical wave | 75-100 mm in central and southern areas; isolated totals above 150 mm in Batchyia | 96 flood reports, including 59 in Penal-Debe |
| 17-18 July 2024 | Low-level convergence | Above 75 mm in five to six hours reported in southern areas | Penal, Barrackpore and Debe inundated; two to three feet of water reported inside homes |
| 13-14 August 2024 | Intense rainfall | Not established | Reported impacts to 1,000 homes and 25 businesses |
| 12-14 November 2024 | Heavy showers | Not established | Batchyia cemetery flooded; Rock Road reportedly four feet deep; 1,000 people transported |
| 25 May 2025 | Tropical Wave 1 and ITCZ | Up to 15 mm in many areas; higher in southern and eastern locations | Scotts Road, Penal Rock Road and Goodman Trace |
| 9-13 June 2025 | Tropical Wave 4 and trough | Regional totals of 75 mm to above 200 mm; higher totals in some locations | Penal, Debe, Barrackpore and Siparia affected; water depths of 1-1.5 m reported |
| 15 September 2025 | Adverse weather alert | Not established | Localised flooding including Penal-Debe |
| 25 November 2025 | Adverse weather alert | Not established | Localised street and residential flooding |
| 22 January 2026 | Unseasonal trough | Reported totals of 25-100 mm and rates of 50-100 mm/hr | Lowkie Trace, Charlo Village, Lachoos Road, S.S. Erin Road and Clarke Road |
| July 2026 | ITCZ and saturated soils | Not established | Reported river levels of 80-90 percent capacity and flooding at Kangawood Road |

National and regional rainfall totals must not be treated as measurements of basin-average rainfall.

The inventory is not exhaustive and cannot independently establish an increasing trend in flood frequency.

---

## 9. Rainfall Data Framework

### 9.1 Primary Dataset

Climate Hazards Infrared Precipitation with Stations (CHIRPS).

Proposed characteristics:

- Product: CHIRPS v3.
- Temporal resolution: Daily.
- Spatial resolution: 0.05 degrees.
- Approximate spatial resolution: 5 kilometres.
- Proposed analysis period: 1981 to latest available observations.

The exact product version, temporal coverage and platform availability must be confirmed before extraction.

### 9.2 Secondary Data Sources

- Trinidad and Tobago Meteorological Service.
- Caribbean Catastrophe Risk Insurance Facility.
- Office of Disaster Preparedness and Management.
- Historical weather reports.
- Available local rainfall gauge observations.

### 9.3 Rainfall Extraction

Use the verified watershed polygon to calculate spatially averaged rainfall.

Proposed outputs include:

- Daily rainfall.
- Monthly rainfall.
- Annual rainfall.
- Wet-season rainfall.
- Dry-season rainfall.
- Maximum daily rainfall.
- Consecutive wet days.
- Consecutive dry days.
- Antecedent rainfall accumulations.
- Rainfall anomalies.

Antecedent rainfall windows:

- 1 day.
- 3 days.
- 7 days.
- 14 days.
- 30 days.

### 9.4 Rainfall Validation

CHIRPS-derived rainfall will be compared with available rainfall gauge observations.

Proposed performance measures:

- Mean Bias.
- Mean Absolute Error.
- Root Mean Square Error.
- Pearson Correlation.
- Percentage Bias.

The analysis will distinguish between point-scale gauge observations and spatially averaged satellite rainfall.

---

## 10. Statistical Analysis

### 10.1 Trend Analysis

Proposed methods:

- Mann-Kendall trend test.
- Sen's slope estimator.
- Seasonal Mann-Kendall test.
- Change-point analysis.
- Moving averages.
- Rainfall anomaly analysis.

Statistical significance will initially be assessed at the 95 percent confidence level.

Serial correlation, missing observations and incomplete years will be considered before interpreting statistical results.

### 10.2 Extreme Rainfall Analysis

Proposed extreme rainfall indicators:

- RX1day: Maximum one-day rainfall.
- RX5day: Maximum consecutive five-day rainfall.
- R95p: Rainfall from very wet days.
- R99p: Rainfall from extremely wet days.
- R20mm: Number of days with rainfall of at least 20 mm.
- CDD: Consecutive dry days.
- CWD: Consecutive wet days.

### 10.3 Frequency Analysis

Candidate probability distributions:

- Gumbel distribution.
- Generalized Extreme Value distribution.

Proposed return periods:

- 2 years.
- 5 years.
- 10 years.
- 25 years.
- 50 years.
- 100 years.

Daily CHIRPS data can support daily rainfall frequency analysis.

Sub-daily intensity-duration-frequency curves require suitable sub-daily rainfall observations or independently validated temporal disaggregation.

Confidence intervals and uncertainty associated with extrapolation to long return periods will be assessed.

---

## 11. Flood Event Validation

Historical flood dates will be compared with extracted rainfall observations.

The proposed analysis will investigate:

- Rainfall on the event date.
- Rainfall during the preceding three days.
- Rainfall during the preceding seven days.
- Rainfall during the preceding fourteen days.
- Available river water levels.
- Available downstream tidal conditions.
- Reported flood depths.
- Reported flood duration.

Flood events will also be compared with non-flood rainfall events to assess whether rainfall alone explains reported flood occurrence.

The analysis must account for incomplete flood reporting and uncertainty in reported event dates.

---

## 12. Hydrological Modelling

### 12.1 HEC-HMS

The proposed rainfall-runoff model will evaluate:

- Rainfall losses.
- Infiltration.
- Surface runoff.
- Catchment storage.
- Peak discharge.
- Time to peak.
- Hydrograph characteristics.

Candidate modelling methods include:

- SCS Curve Number.
- Green-Ampt infiltration.
- SCS Unit Hydrograph.
- Clark Unit Hydrograph.
- Muskingum routing.

Final model selection will depend on available observations, catchment characteristics and calibration requirements.

### 12.2 Model Calibration

Where suitable observed data become available, model performance may be assessed using:

- Nash-Sutcliffe Efficiency.
- Kling-Gupta Efficiency.
- Root Mean Square Error.
- Percentage Bias.
- Peak discharge error.
- Timing error.

No calibrated model currently exists.

### 12.3 Sensitivity Analysis

The following model parameters will be investigated:

- Curve Number.
- Initial abstraction.
- Infiltration rate.
- Catchment roughness.
- Lag time.
- Storage coefficient.
- Channel routing parameters.
- Antecedent moisture conditions.

---

## 13. Hydraulic Modelling

HEC-RAS will be investigated as a platform for evaluating river conveyance, floodplain inundation and downstream boundary effects.

Proposed simulation components:

- River cross-sections.
- Channel geometry.
- Manning roughness coefficients.
- Bridges and culverts.
- Floodplain topography.
- Upstream discharge hydrographs.
- Downstream water levels.
- Tidal boundary conditions.
- One-dimensional and two-dimensional flow.

Potential outputs include:

- Flood extent.
- Flood depth.
- Flow velocity.
- Water surface elevation.
- Inundation duration.
- Infrastructure exposure.
- Flood hazard maps.

### 13.1 Coupled Hydrological and Hydraulic Framework

HEC-HMS will generate discharge hydrographs from rainfall and catchment characteristics.

These hydrographs will provide upstream boundary conditions for HEC-RAS.

HEC-RAS will assess the hydraulic response of the river and floodplain system.

The integrated framework will investigate how catchment runoff interacts with river geometry, infrastructure restrictions and downstream boundary conditions.

---

## 14. Compound Flooding

The research will investigate the potential interactions between:

- Local rainfall.
- Upstream river discharge.
- Catchment saturation.
- Restricted drainage.
- High downstream water levels.
- Tidal backwater.
- River sedimentation.
- Infrastructure bottlenecks.

A compound flooding framework will be developed to evaluate whether combinations of these drivers produce greater flood impacts than individual drivers.

These interactions remain hypotheses requiring modelling and observational evidence.

---

## 15. Climate and Infrastructure Scenarios

The proposed framework will assess:

- Increased rainfall intensity.
- Increased antecedent moisture.
- Reduced river conveyance.
- Drainage obstruction.
- Sedimentation.
- Land-use change.
- Elevated downstream water levels.
- Tidal backwater.
- Drainage improvements.
- Detention and retention storage.
- Culvert capacity upgrades.
- Nature-based flood mitigation.

Scenario assumptions will be documented and subjected to sensitivity analysis.

---

## 16. Flood Resilience Framework

The long-term objective is to develop an integrated decision-support framework connecting:

Rainfall hazard
    -> Catchment response
    -> River discharge
    -> Hydraulic inundation
    -> Infrastructure exposure
    -> Flood consequences
    -> Mitigation performance
    -> Capital investment prioritisation

This framework may support comparative evaluation of structural and non-structural flood mitigation interventions.

### 16.1 Proposed Capital Improvement Assessment

Potential interventions include:

- River channel rehabilitation.
- Culvert replacement.
- Bridge hydraulic improvements.
- Detention basins.
- Retention ponds.
- Drainage network upgrades.
- Floodplain restoration.
- Pumping infrastructure.
- Tidal control structures.
- Flood monitoring and early-warning systems.

Interventions will be evaluated using available evidence on:

- Flood depth reduction.
- Flood extent reduction.
- Reduction in exposed infrastructure.
- Reduction in flood duration.
- Capital cost.
- Maintenance requirements.
- Environmental impacts.
- Long-term climate resilience.

---

## 17. Preliminary Observations

The initial historical inventory identifies several recurring flood locations.

Reported rainfall totals vary substantially between events.

The supplied research identifies a reported decreasing rainfall trend in Penal and a contrasting increasing rainfall trend at Piarco.

These reported trends have not yet been independently verified.

Historical flood reports also identify potential river overtopping, drainage constraints and antecedent wetness as contributing factors.

These observations motivate investigation of rainfall intensity, antecedent moisture, river conveyance and downstream hydraulic conditions.

They do not yet demonstrate causation or statistically significant temporal trends.

---


<!-- SENTINEL1_HAND_20261208_START -->

### 17.1 Completed Regional Terrain and Satellite Comparison

The regional computational watershed baseline V6B00
contains 447210 terrain cells and covers 402.489 km2.

The strict 2 m HAND consensus identifies 70.2927 km2
of consistently low terrain across the three drainage
initiation thresholds.

A historical Sentinel-1 comparison was completed for
27 November 2022.

The common eligible domain was 387.405 km2 after
excluding 15.084 km2 of negative HAND terrain.

### 17.2 Satellite Candidate Distribution

| Observation | Candidate pixels | Candidate area (ha) |
|---|---:|---:|
| Morning / descending | 1089 | 10.89 |
| Evening / ascending | 1355 | 13.55 |
| Both | 765 | 7.65 |
| Either | 1679 | 16.79 |

The comparison results concern the eligible evaluation
domain rather than the entire rectangular satellite export.

### 17.3 Comparative HAND Results

| Method | Screened area (km2) | Both capture | Either capture | Both enrichment |
|---|---:|---:|---:|---:|

| HAND_100 | 99.8811 | 100.00% | 98.81% | 3.8787 |
| HAND_500 | 79.7490 | 100.00% | 99.05% | 4.8578 |
| HAND_1000 | 72.2799 | 100.00% | 99.05% | 5.3598 |
| Consensus_All | 70.2927 | 100.00% | 98.69% | 5.5113 |
| Consensus_Majority | 79.6707 | 100.00% | 99.05% | 4.8626 |
| Consensus_Any | 101.9466 | 100.00% | 99.17% | 3.8001 |


All six methods captured every eligible dual-orbit
candidate.

Strict consensus achieved this using the smallest
screened area.

It captured 1657 of 1679 either-orbit candidate
pixels and achieved approximately 5.51 times the
area-proportional dual-orbit capture expectation.

Compared with HAND 100, it reduced the screened
area by approximately 29.62%.

Compared with HAND 1000, its screened area was
approximately 2.75% smaller, while capturing six
fewer either-orbit candidate pixels.

The strict-consensus dual-orbit precision proxy was
approximately 0.109%.

This small value illustrates the difference between
a broad susceptibility screen and sparse event-specific
radar observations.

The results must not be interpreted as demonstrating
100% flood prediction accuracy.

### 17.4 Research Figures

![Historical satellite candidates](../checkpoints/2026-12-08-sentinel1-hand-comparison/maps/23_Regional_Sentinel1_Agreement_V4.png)

**Figure:** Historical Sentinel-1 candidate agreement.

![HAND comparison](../checkpoints/2026-12-08-sentinel1-hand-comparison/maps/24_HAND_Sentinel1_Comparison_V4.png)

**Figure:** Strict HAND consensus and dual-orbit candidates.

![Regional HAND alignment](../checkpoints/2026-12-08-sentinel1-hand-comparison/maps/25_Regional_HAND_Aligned_V4.png)

**Figure:** Multi-threshold regional HAND consensus.

![Comparative performance](../checkpoints/2026-12-08-sentinel1-hand-comparison/maps/26_HAND_Comparative_Performance_V4.png)

**Figure:** Candidate capture versus terrain screened.

### 17.5 Discussion

The results suggest that agreement across multiple
drainage initiation thresholds may support more
selective terrain-based flood susceptibility screening.

The strongest evidence concerns spatial concentration
and reduction of screened area, not greater
dual-orbit recall.

The individual HAND 1000 result was already close
to strict consensus performance.

Additional experiments are required to establish
whether the incremental improvement is practically
important and transferable across other flood events.

### 17.6 Publication and Validation Requirements

Further investigation should include:

- Independent georeferenced flood observations.
- Additional historical flood events.
- HAND screening-height sensitivity.
- Satellite classification uncertainty.
- Investigation of negative HAND exclusions.
- Spatial clustering and dependence.
- Comparison with existing HAND methodologies.
- Independent testing rather than repeated tuning
  against the same historical event.

### 17.7 Research Data Availability

[Complete satellite comparison checkpoint](../checkpoints/2026-12-08-sentinel1-hand-comparison/README.md)

The checkpoint contains comparative statistics,
satellite inputs, computational rasters and figures.

The study remains an exploratory susceptibility
screening investigation.

Physical validation and hydraulic calibration
remain outstanding.

<!-- SENTINEL1_HAND_20261208_END -->

---

## 18. Limitations
- The computational regional watershed is established; independent physical boundary and outlet verification remain outstanding.
- Individual flood event references remain unverified.
- Newspaper reporting may introduce selection and reporting bias.
- Satellite rainfall may underestimate local convective extremes.
- Local rainfall gauge availability remains uncertain.
- No discharge observations have been supplied.
- River cross-sections and bathymetry remain unavailable.
- Tidal boundary records must be obtained.
- Preliminary mapped road and settlement exposure screening is complete; source completeness, land use and infrastructure characteristics require further verification.
- Model calibration and validation remain outstanding.
- Daily rainfall data cannot directly resolve sub-daily rainfall intensity.

---

## 19. Expected Research Contributions

The proposed research aims to contribute:

1. A reproducible watershed-scale rainfall and flood assessment.
2. A structured historical flood event database.
3. Long-term hydroclimatic trend assessment.
4. An integrated rainfall-runoff and hydraulic modelling framework.
5. Evaluation of compound flood drivers.
6. Infrastructure resilience and capital investment prioritisation.
7. A transferable methodology for other Caribbean watersheds.

Novelty relative to existing research must be established through a systematic literature review.

---

## 20. Preliminary References

Funk, C. et al. (2015).
The Climate Hazards Infrared Precipitation with Stations -
A new environmental record for monitoring extremes.
Scientific Data, 2, 150066.
DOI: 10.1038/sdata.2015.66

Trinidad and Tobago Meteorological Service.
Climate trends and historical rainfall reports.
Specific documents pending verification.

CCRIF SPC (2025).
Reported Covered Area Rainfall Event, 10-13 June 2025.
Original event briefing pending verification.

Trinidad Guardian, Trinidad Express, Newsday, CNC3,
TT Weather Center and ODPM.
Historical flood event reporting, 2016-2026.
Individual article references pending verification.

---

## 21. Research Development Roadmap

| Stage | Research Component | Status |
|---|---|---|
| 1 | Repository development | Established |
| 2 | Historical flood inventory | Preliminary |
| 3 | Watershed delineation | Computational baseline established |
| 4 | Rainfall extraction | Pending |
| 5 | Rainfall validation | Pending |
| 6 | Hydroclimatic trend analysis | Pending |
| 7 | Extreme rainfall frequency analysis | Pending |
| 8 | HEC-HMS hydrological modelling | Pending |
| 9 | HEC-RAS hydraulic modelling | Pending |
| 10 | Compound flooding assessment | Pending |
| 11 | Climate resilience assessment | Pending |
| 12 | Capital improvement prioritisation | Pending |
| 13 | Sensitivity and uncertainty analysis | Terrain and radar sensitivity completed; further testing required |
| 14 | Scientific manuscript preparation | Draft updated; physical validation and literature review outstanding |

---

## Research Integrity Statement

This repository contains preliminary unpublished research material.

Reported historical observations have not all been independently verified. No statistical findings, calibrated model results or causal conclusions should be inferred from the proposed methodology.

All future results will be accompanied by documented datasets, reproducible computational procedures and appropriate uncertainty assessment.

<!-- HAND_HEIGHT_SENSITIVITY_8B -->

## Phase 8B - HAND Screening-Height Sensitivity

Five screening heights (0.5, 1, 2, 3 and 5 m),
six HAND methods and four satellite candidate definitions
produced 120 comparative experiments.

All 24 previously published 2 m comparisons were reproduced
using the original 387.405 km2 evaluation domain.

| Height (m) | Screened area (km2) | Both capture | Either capture | Both enrichment |
|---:|---:|---:|---:|---:|
| 0.5 | 28.7514 | 63.53% | 62.12% | 8.5601 |
| 1.0 | 45.7911 | 92.16% | 88.09% | 7.7967 |
| 2.0 | 70.2927 | 100.00% | 98.69% | 5.5113 |
| 3.0 | 89.7615 | 100.00% | 99.29% | 4.3159 |
| 5.0 | 122.4585 | 100.00% | 99.94% | 3.1636 |


### Principal findings

The 2 m height was the lowest tested strict-consensus
height capturing all eligible dual-orbit radar candidates.

Increasing the height to 5 m increased screened area
by approximately 74.21% without improving dual-orbit capture.

### Evaluation-domain limitation

Negative HAND terrain occupies 15.084 km2, approximately
3.75% of the regional watershed.

| Observation | Total watershed candidates | Eligible | Excluded |
|---|---:|---:|---:|
| Morning | 1696 | 1089 | 607 |
| Evening | 2202 | 1355 | 847 |
| Both | 1310 | 765 | 545 |
| Either | 2588 | 1679 | 909 |

Approximately 41.60% of dual-orbit candidates were excluded.

The strict 2 m consensus captured 765 of 1310 total
watershed dual-orbit candidates (58.40%), with 545 unassessed.

Its reported 100% capture applies only to eligible candidates.

The 765 eligible dual-orbit candidate pixels occupy
156 native 30 m HAND cells.

The 1679 eligible either-orbit candidate pixels occupy
337 native HAND cells.

These findings justify investigation of negative HAND
terrain and drainage reference elevations.

No universally optimal screening height is established.
Radar candidates are not independently verified inundation.
Physical validation remains outstanding.

[Phase 8B checkpoint](../checkpoints/2026-12-08-hand-height-sensitivity/README.md)

<!-- NEGATIVE_HAND_INVESTIGATION_8C -->

## Phase 8C - Negative HAND Investigation

The original V6B00 drainage network was independently
reconstructed without modifying the terrain inputs.

All 447210 native watershed cells and 447209 directed
connections were reconciled.

The reconstructed network contained 26676 uphill
connections relative to the existing terrain surface,
representing approximately 5.965% of directed edges.

The maximum uphill elevation step was 10.5136 m.

All original drainage reference IDs and raw HAND
values were reproduced.

Negative HAND arises computationally when a terrain
cell is lower than its assigned drainage reference.

The underlying physical cause of the elevation
reversals remains unresolved.

### Negative HAND terrain

- Negative native terrain cells: 16760
- Negative terrain area: 15.084 km2
- Percentage of watershed: 3.7477%
- Dual-orbit radar candidates in negative terrain: 545
- Percentage of whole-watershed dual-orbit candidates: 41.6031%

Of the 545 excluded dual-orbit candidate pixels,
509 were associated with negative HAND at the
1000-cell drainage initiation threshold.

Negative HAND values associated with dual-orbit
candidate cells did not exceed 0.761 m in absolute
magnitude across the individual thresholds.

### Whole-watershed investigation priority

| Policy | Screened area (km2) | Both included | Either included |
|---|---:|---:|---:|
| Strict_2m | 70.2927 | 58.40% | 64.03% |
| Negative_Uncertainty_Only | 15.0840 | 41.60% | 35.12% |
| Combined_Investigation_Priority | 85.3767 | 100.00% | 99.15% |


The combined investigation-priority classification
retains strict 2 m HAND consensus as one class and
negative HAND uncertainty as a separate class.

It prioritizes 85.3767 km2, approximately 21.21%
of the regional contributing watershed.

It includes all 1310 whole-watershed dual-orbit
radar candidate pixels and 2566 of 2588 either-orbit
candidate pixels.

The original negative HAND values remain unchanged.

The combined classification is an event-informed
investigation framework, not a corrected hydraulic
model or independently validated flood prediction.

### Research limitations

- The physical origin of elevation reversals requires investigation.
- At Phase 8C, only the 2022 event had been assessed.
- Radar candidate detection is not independent flood ground truth.
- The combined framework was developed using the evaluated event.
- Negative HAND is retained as an uncertainty class.
- Additional historical events and physical observations are required.
- No original terrain inputs were modified.

[Phase 8C research checkpoint](../checkpoints/2026-12-08-negative-hand-investigation/README.md)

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

[Phase 8D checkpoint](../checkpoints/2026-12-08-negative-hand-tolerance/README.md)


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

- [Phase 9C independent assessment](../checkpoints/2026-12-08-independent-event-assessment/README.md)
- [Phase 9D missed-candidate investigation](../checkpoints/2026-12-08-missed-candidate-investigation/README.md)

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
