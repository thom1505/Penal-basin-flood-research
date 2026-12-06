# Rainfall Variability, Flood Dynamics and Hydrological Resilience in the Penal Basin, South Trinidad

## An Integrated Geospatial, Hydroclimatic and Hydrological Modelling Framework

**Author:** Rheal Thomas  
**Study Area:** Penal / South Oropouche Drainage Basin, Trinidad and Tobago  
**Research Status:** Work in Progress  
**Version:** 0.1.0  
**Date:** 6 December 2026  

---

## Abstract

Flooding represents a recurring environmental, economic and infrastructure challenge in the Penal-Debe region of southern Trinidad.

Preliminary research suggests an apparent paradox between a reported decreasing trend in annual rainfall in Penal and recurring severe flooding throughout the region.

This research proposes an integrated framework combining digital elevation model-based watershed delineation, historical flood event reconstruction, satellite-derived rainfall analysis, statistical hydroclimatic trend assessment, hydrological modelling and hydraulic simulation.

A preliminary inventory comprising 16 reported flood events between 2016 and 2026 has been assembled. These records provide an initial basis for examining the relationships between precipitation, antecedent catchment conditions, river capacity, drainage infrastructure and downstream boundary conditions.

The central hypothesis is that flood severity cannot be adequately explained by annual or daily rainfall totals alone. Rainfall intensity, antecedent soil moisture, catchment characteristics, river water levels, tidal backwater and drainage capacity may interact to produce nonlinear flood responses.

The research will develop a reproducible computational framework for investigating these relationships and supporting evidence-based flood mitigation, climate adaptation and infrastructure investment.

The current findings remain preliminary and require independent source verification, statistical analysis and model validation.

**Keywords:** Flood resilience, CHIRPS, Penal Basin, South Oropouche, rainfall variability, HEC-HMS, HEC-RAS, climate change, compound flooding.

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

The full contributing watershed remains to be delineated.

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

## 18. Limitations

- The complete watershed boundary is not yet established.
- Individual flood event references remain unverified.
- Newspaper reporting may introduce selection and reporting bias.
- Satellite rainfall may underestimate local convective extremes.
- Local rainfall gauge availability remains uncertain.
- No discharge observations have been supplied.
- River cross-sections and bathymetry remain unavailable.
- Tidal boundary records must be obtained.
- Infrastructure and land-use datasets require compilation.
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
| 3 | Watershed delineation | In progress |
| 4 | Rainfall extraction | Pending |
| 5 | Rainfall validation | Pending |
| 6 | Hydroclimatic trend analysis | Pending |
| 7 | Extreme rainfall frequency analysis | Pending |
| 8 | HEC-HMS hydrological modelling | Pending |
| 9 | HEC-RAS hydraulic modelling | Pending |
| 10 | Compound flooding assessment | Pending |
| 11 | Climate resilience assessment | Pending |
| 12 | Capital improvement prioritisation | Pending |
| 13 | Sensitivity and uncertainty analysis | Pending |
| 14 | Scientific manuscript preparation | Pending |

---

## Research Integrity Statement

This repository contains preliminary unpublished research material.

Reported historical observations have not all been independently verified. No statistical findings, calibrated model results or causal conclusions should be inferred from the proposed methodology.

All future results will be accompanied by documented datasets, reproducible computational procedures and appropriate uncertainty assessment.

