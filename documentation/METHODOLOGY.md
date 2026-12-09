RESEARCH METHODOLOGY



An Integrated Computational Framework for Investigating Flooding in the Penal–South Oropouche Region, Trinidad and Tobago



Researcher Rheal Thomas   December 2026



Introduction

This research adopts an integrated geospatial, hydrological and hydraulic modelling methodology to investigate the mechanisms contributing to persistent flooding in Penal and the wider South Oropouche region of southern Trinidad.

The research is motivated by the need to understand the interactions between rainfall variability, catchment characteristics, surface runoff, drainage connectivity, land-use changes, infrastructure limitations and downstream hydraulic conditions.


Rather than attributing flooding solely to rainfall magnitude, the study considers flooding as the outcome of multiple interacting processes occurring across a connected watershed system. The methodology integrates digital elevation modelling, geographic information systems, computational watershed delineation, drainage-network analysis, Height Above the Nearest Drainage (HAND) modelling, rainfall frequency analysis, rainfall-runoff simulation and hydraulic flood modelling.


A central feature of the research is the implementation of a computational verification and stress-testing framework. This framework evaluates the sensitivity of watershed delineation to model boundaries, terrain representation, drainage assumptions and parameter selection before proceeding to more complex hydrological and hydraulic simulations.




Research Design

The study adopts a quantitative, computational and spatially distributed research design. The research is organized into the following interconnected phases:



1. Geospatial data acquisition and preprocessing.

2. Digital elevation model development.

3. Surface drainage and flow accumulation modelling.

4. Pilot catchment delineation.

5. Catchment physical characterization.

6. Computational stress testing and domain convergence.

7. Terrain-based flood susceptibility screening using HAND.

8. Physical drainage and coastal boundary validation.

9. Historical rainfall and extreme-event analysis.

10. Rainfall-runoff modelling using HEC-HMS.

11. Hydraulic flood modelling using HEC-RAS.

12. Historical flood validation.

13. Infrastructure and flood mitigation scenario analysis.




Research Hypotheses


The research will investigate the following hypotheses:

H1  Changes in extreme rainfall characteristics contribute to persistent flooding, independently of annual rainfall totals. 

H2  Low-gradient terrain and regional drainage connectivity influence flood accumulation and duration. 

H3  Drainage infrastructure limitations contribute to localized flooding and upstream hydraulic restrictions. 

H4  Downstream water levels, tidal conditions and backwater effects influence flood severity. |

H5  Land-use changes and increasing imperviousness influence surface runoff generation. |

H6  Watershed delineation and terrain-based screening are sensitive to computational domain boundaries and drainage-network assumptions. |




Description of the Study Area


The study focuses on Penal, Debe and surrounding communities within the wider South Oropouche region of Trinidad.
The research area includes residential communities, transportation infrastructure, agricultural areas, river networks, low-lying terrain and surrounding upland contributing areas. Two pilot catchments were initially established to investigate localized hydrological characteristics and develop the computational methodology.



 Catchment | Area (km²)|


 Debe — Trial 04 | 21.6711 

 Penal — Trial 05 | 2.1627 

 Combined pilot area | 23.8338 

 Regional contributing area — Trial 09 | 402.4890 



The study-area location map incorporates terrain elevations, catchment boundaries, roads, streets, waterways, settlements and the spatial relationship between the pilot catchments and regional contributing terrain.





Study-area location and regional watershed context.



Data Acquisition

The research utilizes remotely sensed terrain information, geospatial datasets, meteorological observations and engineering infrastructure information.



Dataset | Purpose | Status |


Copernicus GLO-30 elevation model | Terrain and watershed modelling | Acquired 

Road and street network | Infrastructure context | Acquired; coverage review required 

River and waterway network | Drainage comparison | Acquired; validation required 

Settlement locations | Geographic reference | Acquired 

Coastline and water-body mask | Marine and terrestrial separation | Required 

Historical rainfall observations | Trend and frequency analysis | Required 

River discharge observations | Hydrological calibration | Required 

Historical flood extents | Independent flood validation | Required 

Soil characteristics | Infiltration and runoff estimation | Required 

Land-use and land-cover datasets | Runoff and roughness parameters | Required 

Bridge and culvert geometry | Hydraulic restrictions | Required 

River cross-sections and bathymetry | Hydraulic model development | Required 

Coastal water-level observations | Downstream boundary conditions | Required 


Existing OpenStreetMap-derived context layers will be assessed for coverage, positional accuracy and acquisition  before being used for independent drainage validation.




Software and Computational Environment

The framework integrates open-source geospatial software, scientific programming libraries and established hydrological and hydraulic modelling applications.

Software | Application 

| QGIS 3.44.16 | Spatial analysis, visualization and cartography |

| GRASS GIS 8.5.0 | Drainage modelling and watershed delineation |

| GDAL 3.13.3 | Raster processing and spatial transformations |

| Python 3.12.16 | Computational algorithms and automated testing |

| NumPy | Numerical computation and raster analysis |

| Git and GitHub | Version control and reproducibility |

| HEC-HMS | Planned rainfall-runoff modelling |

| HEC-RAS | Planned hydraulic and inundation modelling |


Python and PyQGIS were used to automate data processing, numerical verification, research map generation and structured result reporting. The computational framework is maintained through a version-controlled GitHub repository.




Coordinate Reference System and Raster Standardization

All terrain and hydrological datasets are standardized using the WGS 84 / UTM Zone 20N projected coordinate reference system, EPSG:32620. The projected coordinate system enables distances, catchment areas and drainage lengths to be calculated in metric units. The terrain model uses a standardized horizontal grid spacing of 30 m. The area represented by each raster cell is:


A\_cell = Δx × Δy

Where:

\- Δx = 30 m

\- Δy = 30 m


Therefore:
A\_cell = 900 m² = 0.0009 km²
Catchment area is calculated from the number of contributing raster cells:
A\_c = N × A\_cell
Where N is the total number of cells draining to the selected outlet.

Raster datasets are checked for consistent coordinate reference systems, grid alignment, dimensions, valid-data masks and spatial extents before analysis.


Digital Elevation Model Development
Terrain preprocessing

The Copernicus 30 m elevation dataset was acquired and reprojected using GDAL. Bilinear interpolation was applied during reprojection of the continuous elevation surface.

Preprocessing included:

Coordinate reference system transformation.

Raster clipping and spatial extent definition.

Resolution standardization.

NoData identification.

Raster alignment verification.

Elevation statistics.

Computational domain expansion.

The Copernicus dataset represents a digital surface model rather than a surveyed bare-earth terrain model. Consequently, elevations may contain contributions from vegetation, buildings and infrastructure. This limitation is particularly relevant to low-gradient floodplains and narrow river channels.



Controlled terrain expansion

Initial watershed stress tests revealed that the computational boundaries influenced the delineated contributing area.



A systematic domain expansion experiment was therefore implemented.



| Model | Columns | Rows | Domain area (km²) |

| V1 | 757 | 626 | 426.4938 |

| V2 | 757 | 826 | 562.7538 |

| V3 | 1,157 | 826 | 860.1138 |

| V4 | 1,357 | 1,026 | 1,253.0538 |

| V5 | 1,557 | 1,026 | 1,437.7338 |



The computational footprint includes all valid raster cells and should not be interpreted as terrestrial watershed area. The expansion sequence comprised:

V2: 6 km northward expansion.
V3: 6 km expansion eastwards and westwards.
V4: 3 km expansion in all four directions.
V5: targeted 6 km eastern expansion.

For the controlled comparisons from V2 onwards, existing overlapping terrain elevations were preserved exactly.
Elevation agreement was evaluated using root mean square error:
RMSE = √\[Σ(z\_new − z\_old)² / N]. A zero overlap RMSE was obtained for the V2–V3, V3–V4 and V4–V5 controlled expansion experiments. This procedure isolates computational domain effects from changes in existing elevation values. Zero overlap RMSE demonstrates identical overlapping data; it does not establish absolute terrain accuracy.



Surface Drainage and Flow Accumulation Modelling
Single-flow direction algorithm



Surface drainage was evaluated using the single-flow direction D8 methodology implemented through GRASS GIS r.watershed. Each nonterminal raster cell is assigned one downstream flow direction among its eight neighboring cells.

GRASS direction code | Direction |

1 | Northeast |

2 | North |

3 | Northwest |

4 | West |

5 | Southwest |

6 | South |

7 | Southeast |

8 | East |



Orthogonal cell-centre distances are 30 m, while diagonal distances are approximately 42.426 m.
The controlled experiments utilized the following settings:



| Parameter | Setting |

| Flow direction | Single-flow direction, D8 |

| Elevation resolution | 30 m |

| Flow-weight raster | None |

| Positive accumulation override | Disabled |

| Convergence parameter | 5 |

| Memory allocation | 300 MB |

| Depression input | None |

| Blocking input | None |

| Basin threshold | Not applied to accumulation and direction generation |


The convergence parameter was retained consistently across experiments, although it relates to multiple-flow direction modelling rather than controlling the selected D8 routing. Negative accumulation values were preserved because they provide information about potentially underestimated contributing areas associated with computational boundary effects.



Flow accumulation

For a complete, unweighted, acyclic D8 drainage network, the graph-based accumulation associated with cell i can be expressed as:

F(i) = 1 + Σ F(j)

Where j represents all cells draining directly into cell i. The theoretical accumulation represents the cell itself and all upstream contributing cells. Independent graph-based traversal was subsequently used to verify the accumulation outputs and investigate discrepancies.




Watershed Delineation and Outlet Selection



Initial catchment delineation was performed using GRASS GIS r.water.outlet. The selected pilot outlets and subsequently identified regional junction are located at the following projected coordinates:

| Location | Easting (m) | Northing (m) |

| Debe pilot outlet | 667113.2329 | 1127608.2913 |

| Penal pilot outlet | 669363.2329 | 1124728.2913 |

| Regional common junction | 665043.2329 | 1128448.2913 |



The pilot outlets were selected through computational drainage analysis and examination of the spatial study area.
Independent upstream traversal was implemented in Python using a reverse D8 graph-search algorithm.
The procedure:

1. Identifies the raster cell corresponding to the outlet coordinates.

2. Examines neighboring cells.

3. Identifies cells whose drainage direction leads to the current cell.

4. Adds previously unvisited contributing cells to a processing queue.

5. Repeats the procedure until no further upstream cells can be identified.

6. Calculates the total contributing area.


Raster-derived catchments were compared against independently reconstructed catchments to verify spatial and numerical agreement. The selected outlets remain candidate hydrological reference points pending independent physical verification.



Catchment Physical Characterization
The pilot catchments were characterized using terrain, morphometric and drainage-network parameters.



Elevation and relief

Minimum, maximum and mean elevations were calculated from all valid terrain cells within each catchment.
Catchment relief was determined as:

R = Z\_max − Z\_min


Terrain slope

Terrain slope was calculated using the GDAL Horn gradient algorithm and expressed in degrees. Slope analysis included mean, median, maximum and 95th percentile slopes, together with proportions of low-gradient and steep terrain.The 2-degree and 15-degree thresholds were adopted as exploratory screening values rather than calibrated flood susceptibility thresholds.



Drainage density

Drainage density was calculated using:

D\_d = L\_t / A\_c


Where:

D\_d = drainage density, km/km².

L\_t = total extracted drainage-segment length, km.

A\_c = catchment area, km².

Drainage networks were evaluated using accumulation thresholds of 100, 500 and 1,000 cells to investigate sensitivity to stream-network representation.



Catchment shape and compactness

The compactness coefficient was calculated using:

K\_c = P / \[2√(πA\_c)]

Where P is catchment perimeter. Raster-derived perimeter and compactness results are interpreted in relation to the 30 m grid resolution.


Longest upstream flow path

The longest drainage path terminating at each pilot outlet was determined using D8 graph traversal and accumulated orthogonal and diagonal distances.The path gradient was calculated from the elevation difference between the upstream starting point and the outlet, divided by the path length.

| Parameter | Debe | Penal |

| Area (km²) | 21.6711 | 2.1627 |

| Perimeter (km) | 31.68 | 10.74 |

| Mean elevation (m) | 17.616 | 17.765 |

| Relief (m) | 63.009 | 43.800 |

| Mean slope (degrees) | 4.194 | 4.168 |

| Longest upstream path (km) | 11.8694 | 3.2922 |

| Mean path gradient (%) | 0.4973 | 1.1872 |

| Compactness coefficient | 1.92 | 2.06 |

| Drainage density at 500 cells (km/km²) | 1.4055 | 1.3558 |


These parameters provide preliminary inputs for subsequent hydrological modelling.



Computational Stress Testing and Model Convergence

Stress-testing framework

A computational stress-testing framework was developed to evaluate watershed model consistency before accepting the regional delineation.The framework examines:

Raster alignment.

Catchment area conservation.

Accumulation agreement.

Upstream and downstream connectivity.

Drainage cycles.

Catchment overlap.

Pilot catchment containment.

Boundary intersections.

Boundary clearance.

Negative accumulation.

Sensitivity to computational domain expansion.

Spatial convergence.



Spatial convergence

Successive watershed delineations were compared using percentage area change:

ΔA% = 100 × (A\_new − A\_old) / A\_old

Spatial agreement was evaluated using the Jaccard similarity coefficient:

J = |B\_old ∩ B\_new| / |B\_old ∪ B\_new|

Where B\_old and B\_new represent the contributing-cell sets from successive computational domains.

The Jaccard coefficient was expressed as a percentage.



Numerical acceptance criteria



The research adopted the following preliminary acceptance criteria:



| Criterion | Acceptance requirement |

|---|---|

| Regional signed accumulation | Positive |

| Accumulation discrepancy | Zero cells |

| Negative accumulation within regional watershed | Zero cells |

| Regional boundary intersections | Zero cells |

| Area change | Less than 1% |

| Jaccard agreement | At least 99% |

| Pilot catchment containment | 100% |

| Pilot catchment overlap | Zero |

| Common downstream junction | Retained |

| Detected downstream cycles | Zero |

| Pilot geometry stability | 100% for the final comparison |



These criteria constitute research-specific computational tolerances rather than universal engineering standards.



Domain convergence results


| Model | Regional area (km²) | Area change (%) | Jaccard agreement (%) |
| V2 | 350.8704 | — | — |

| V3 | 398.0376 | 13.4429 | 88.1501 |

| V4 | 402.4881 | 1.1181 | 98.8943 |

| V5 | 402.4890 | 0.000224 | 99.999776 |



The V5 model passed all 11 numerical acceptance checks for the V4–V5 comparison. Only one additional contributing raster cell was identified, representing 900 m². The two original pilot catchments retained complete spatial agreement. A particularly significant finding was that a watershed could contain no negative accumulation flags and no computational boundary intersections while remaining sensitive to further domain expansion. Consequently, watershed acceptance requires explicit spatial convergence testing rather than reliance on boundary-intersection checks alone. V5 was adopted as the provisional numerical baseline for subsequent physical validation.



Height Above the Nearest Drainage Modelling

Theoretical basis


HAND is a terrain-normalization technique that expresses local elevation relative to the drainage cell to which a location is hydrologically connected. The approach is based on the methodology developed by Nobre et al. (2011). For each contributing cell i:

HAND\_i = Z\_i − Z\_d(i)

Where:

Z\_i = surface elevation of cell i.
Z\_d(i) = elevation of the first designated downstream drainage cell along the flow path.



HAND differs from absolute elevation because it incorporates the spatial relationship between terrain and its associated drainage network.


Computational implementation


A custom Python algorithm was developed to propagate drainage reference elevations upstream through the D8 network. Designated drainage cells were identified using accumulation thresholds. Two pilot scenarios were evaluated:

| Scenario | Threshold (cells) | Contributing area threshold (km²) |

| HAND 100 | 100 | 0.09 |

| HAND 500 | 500 | 0.45 |



All 26,482 pilot catchment cells were assigned a drainage reference elevation under both scenarios. Raw negative HAND values were retained for uncertainty investigation. Although the original screening rasters clipped negative values to zero, subsequent sensitivity analysis explicitly excluded these flagged cells from the low-relative-height agreement classes.


HAND sensitivity assessment

A 2 m relative-height threshold was adopted for exploratory sensitivity analysis.



| Classification | Area (km²) | Percentage |

|---|---:|---:|

| Above 2 m in both scenarios | 15.4053 | 64.636 |

| Within 2 m in both scenarios | 6.6186 | 27.770 |

| Within 2 m — HAND 100 only | 1.2591 | 5.283 |

| Within 2 m — HAND 500 only | 0.0261 | 0.110 |

| Negative HAND uncertainty | 0.5247 | 2.201 |



The mean absolute difference between scenarios was 1.7373 m across non-flagged cells, with a maximum absolute difference of approximately 14.9778 m. Independent computational reproduction successfully reproduced all six stored HAND and sensitivity rasters. The HAND outputs represent relative terrain-height screening rather than validated flood depths or inundation probabilities. Regional HAND development will follow physical drainage verification and terrain-conditioning experiments.



Physical Drainage and Coastal Boundary Validation

Despite computational convergence, physical drainage validation remains necessary.The modelled route downstream of the common junction consists of 460 cells with a total length of approximately 18.4175 km.
Of these cells, 281 have surface elevations at or below zero.The route terminates at the western computational boundary with a negative drainage direction code of −4.This termination represents a computational grid exit and is not evidence of a physically verified river mouth.



The following procedures are proposed:

1. Obtain independent coastline and water-body classification datasets.

2. Identify marine cells without removing legitimate low-lying terrestrial terrain.

3. Compare computed drainage paths with mapped and surveyed river channels.

4. Establish the actual receiving channels and coastal discharge locations.

5. Evaluate channel connectivity at roads, bridges and culverts.

6. Compare raw and hydrologically conditioned terrain.

7. Repeat watershed delineation and convergence testing following terrain corrections.

8. Evaluate tidal and backwater effects separately within the hydraulic model.



Land–ocean masking will be treated as a controlled sensitivity experiment rather than automatically assuming that all zero or negative elevations represent marine areas.



Historical Rainfall and Extreme-Event Analysis — Planned


Historical rainfall observations will be acquired from relevant meteorological and water-resource authorities, supplemented where appropriate by independently evaluated gridded precipitation products.



Quality-control procedures will include:

Missing-data assessment.

Record-length evaluation.

Temporal consistency checks.

Identification of potential station relocations and inhomogeneities.

Comparison between neighboring stations.

Assessment of temporal and spatial representativeness.


Annual rainfall totals, seasonal rainfall, extreme daily rainfall, event duration, antecedent rainfall and rainfall intensity will be investigated.



The proposed statistical analysis includes:

Mann–Kendall trend testing.

Sen's slope estimation.

Extreme precipitation indices.

Annual maximum rainfall analysis.

Intensity–duration–frequency relationships.

Generalized Extreme Value or other defensible probability distributions.

Confidence intervals and uncertainty assessment.



Temporal autocorrelation and record quality will be considered when interpreting trend significance. The objective is to establish whether flood-producing rainfall characteristics have changed, independently of any observed change in annual rainfall totals. Subdaily rainfall observations will be required for reliable short-duration intensity analysis.


Hydrological Modelling Using HEC-HMS — Planned

Following physical watershed validation, the regional contributing area will be subdivided into hydrologically meaningful modelling units. Sub-basins, reaches and junctions will be defined using drainage connectivity, terrain characteristics, land use, soil properties and available observations.



The HEC-HMS model will incorporate:

Precipitation inputs.

Rainfall losses and infiltration.

Surface runoff transformation.

Baseflow where relevant.

Channel routing.

Catchment storage.



Candidate loss methods include SCS Curve Number and Green–Ampt infiltration, subject to data availability and suitability.Candidate runoff transformation methods include SCS and Clark unit hydrographs. Channel routing alternatives will be evaluated according to channel geometry, observed travel times and hydraulic characteristics. Model parameters will be calibrated using observed rainfall-runoff events and assessed using independent validation events where sufficient observations are available.The resulting discharge hydrographs will provide upstream and lateral inflow boundary conditions for HEC-RAS.



Hydraulic Modelling Using HEC-RAS — Planned



A one-dimensional, two-dimensional or coupled hydraulic model will be developed according to channel geometry, floodplain connectivity and available terrain information.



The hydraulic model will represent:



\- River channels.

\- Floodplain terrain.

\- Surface roughness.

\- Bridges and culverts.

\- Drainage structures.

\- Embankments.

\- Floodplain storage.

\- Upstream discharge hydrographs.

\- Downstream tidal or water-level conditions.



Particular attention will be given to backwater effects, hydraulic restrictions and interactions between the regional drainage system and localized infrastructure.



Numerical sensitivity testing will evaluate mesh resolution, computational time step, roughness parameters, boundary conditions and hydraulic structure representation.



The model will be used to estimate flood extent, depth, velocity, duration and hydraulic restrictions after suitable calibration and validation.



\## 3.18 Model Calibration and Independent Validation — Planned



Computational verification and physical validation will be treated as separate processes.



Verification establishes that the algorithms operate consistently and reproduce expected numerical results.



Validation establishes the degree to which model outputs represent observed physical processes.



Historical flood events will be selected using available rainfall records, river observations, satellite imagery, flood reports, high-water marks and field evidence.Calibration and validation datasets will be separated wherever practicable.



Proposed hydrological evaluation metrics include:

Nash–Sutcliffe efficiency.

Kling–Gupta efficiency.

Root mean square error.

Peak discharge error.

Peak timing error.

Runoff volume bias.



Spatial flood validation will include:

Critical Success Index.

Probability of detection.

False alarm ratio.

Observed versus simulated flood extent.

Water-depth and water-level errors where observations exist.



Observational uncertainty, satellite detection limitations and differences in flood observation timing will be documented.



Flood Mitigation and Infrastructure Scenarios — Planned


Following calibration and validation, the modelling framework will be applied to alternative engineering and land-management scenarios.Proposed scenarios include:



| Scenario | Investigation |

| Existing infrastructure | Baseline flood behavior |

| Drainage maintenance | Effects of reduced obstruction and restored capacity |

| Culvert improvements | Changes in hydraulic restrictions |

| Bridge improvements | Reduction of localized backwater effects |

| Channel rehabilitation | Changes in conveyance and water levels |

| Detention and retention | Reduction of runoff peaks |

| Land-use changes | Effects of increased or reduced imperviousness |

| Extreme rainfall | Sensitivity to flood-producing events |

| Elevated downstream water levels | Coastal and tidal interactions |

| Combined interventions | Integrated flood mitigation performance |



Scenario performance will be evaluated using changes in flood depth, inundation extent, flood duration, affected infrastructure and residual flood risk. Where suitable cost information becomes available, the analysis may support prioritization of capital improvement projects.



Research Reproducibility and Version Control

The research framework is maintained using Git and GitHub.The repository incorporates computational algorithms, research maps, documentation, numerical results and historical checkpoints.



Reproducibility procedures include:

Preservation of original terrain inputs.

Versioned model domains.

Documented processing parameters.

Independent numerical verification.

Automated computational tests.

Structured JSON and CSV results.

File-integrity checks using SHA-256.

Version-controlled scripts.

Consistent cartographic outputs.

Explicit documentation of model failures and corrective actions.



Raw data redistribution remains subject to relevant licensing and access permissions. The repository is intended to support transparent scientific development and progressive verification of the modelling framework.



Methodological Limitations

The principal limitations identified at the current research stage are: The use of a 30 m digital surface model rather than high-resolution surveyed bare-earth terrain. Unverified physical drainage connectivity and coastal outlet locations. Incomplete representation of small drains, culverts and other hydraulic structures. Potential sensitivity to terrain conditioning and drainage initiation thresholds. Absence of independently validated regional flood extents. Outstanding rainfall, discharge and downstream water-level observations. Uncalibrated HAND screening thresholds.

The numerical convergence of the selected regional watershed does not independently establish its physical accuracy or suitability for operational flood forecasting.These limitations will be addressed progressively through independent data acquisition, physical validation and sensitivity analysis.



Expected Research Contribution


The research aims to develop a reproducible computational framework that integrates terrain analysis, numerical watershed verification, hydrological modelling, hydraulic simulation and engineering scenario assessment.The primary methodological contribution is the systematic incorporation of computational stress testing and spatial convergence analysis into watershed development before flood simulation.

This approach is intended to reduce the risk of accepting incomplete or boundary-sensitive catchment models and to provide a transparent foundation for investigating interacting flood mechanisms.The resulting framework is expected to support evidence-based flood management, drainage infrastructure assessment and future engineering interventions in the Penal–South Oropouche region.



References



1\. Nobre, A. D., et al. (2011). Height Above the Nearest Drainage — a hydrologically relevant new terrain model. \*Journal of Hydrology\*, 404, 13–29. https://doi.org/10.1016/j.jhydrol.2011.03.051



2\. GRASS GIS. \*r.watershed — Hydrological parameters and watershed analysis\*. https://grass.osgeo.org/grass-stable/manuals/r.watershed.html



3\. GRASS GIS. \*r.water.outlet — Watershed basin delineation\*. https://grass.osgeo.org/grass-stable/manuals/r.water.outlet.html



4\. Copernicus Data Space Ecosystem. \*Copernicus Digital Elevation Model documentation\*. https://documentation.dataspace.copernicus.eu/Data/Others/CCM.html



5\. US Army Corps of Engineers, Hydrologic Engineering Center. \*HEC-HMS documentation\*. https://www.hec.usace.army.mil/confluence/hmsdocs



6\. US Army Corps of Engineers, Hydrologic Engineering Center. \*HEC-RAS documentation\*. https://www.hec.usace.army.mil/confluence/rasdocs



7\. Thomas, R. (2026). \*Penal Basin Flood Research Framework\*. Research software repository. https://github.com/thom1505/Penal-basin-flood-research

<!-- RESEARCH_UPDATE_20261208_START -->

Historical Drainage Evidence Integration

Historical research by Sangster, Bisnath, Maharajh
and Sammy (2020) was incorporated as contextual
evidence of drainage problems in Penal/Debe.

Candidate name-based matches were identified
for 11 of 15 historical maintenance locations.

The matching rate was 73.33%.

These records provide contextual infrastructure
evidence, but require independent location and
field verification.

The historical monthly rainfall climatology
cannot establish chronological rainfall trends.

Coastal Boundary Sensitivity Analysis

The V5 downstream route contained 460 cells
and extended approximately 18.4175 km.

The Copernicus Water Body Mask was aligned
to the V5 terrain grid using nearest-neighbour
resampling.

Ocean-classified cells were excluded while
preserving the remaining terrain elevations.

Unweighted D8 drainage modelling was repeated
as the V6-A experiment.

The corrected downstream route contains
190 cells and extends approximately 6.9623 km.

The original route was shortened by 11.4551 km,
equivalent to approximately 62.2%.

The pre-ocean route remained spatially unchanged.

The candidate endpoint is located at:

- CRS: EPSG:32620
- Easting: 661653.2329 m
- Northing: 1131748.2913 m
- WBM classification: river
- DSM elevation: 0 m

The endpoint is adjacent to an ocean-class cell.
This is numerical coastal boundary correction,
not physical verification of the river mouth.

The WBM belongs to the same product family
as the Copernicus DSM and is not independent
coastline evidence.

SWOT Satellite Data Acquisition

The Surface Water and Ocean Topography
(SWOT) mission was incorporated as an
additional observational research component.

The NASA Level 2 High Resolution Raster
100 m Version D product was selected for
initial water surface elevation screening.

The catalogue search covered the V5 domain.

| Product | Reported granules |
|---|---:|
| Pixel Cloud | 373 |
| 100 m Raster | 234 |
| River Single Pass | 1440 |
| Sea Surface Height | 114 |

These counts identify candidate datasets,
not verified local water measurements.

Three raster granules were downloaded
and evaluated:

- 5 August 2023, pass 423, tile 086F.
- 9 September 2023, pass 242, tile 068F.
- 9 September 2023, pass 242, tile 069F.

## 3.26 Satellite Quality-Control Methodology

Scientific variables evaluated include:

- Water surface elevation (WSE).
- WSE summary quality.
- Bitwise quality flags.
- Reported WSE uncertainty.
- Water area and water-area quality.
- Water fraction.
- Number of contributing WSE pixels.
- Geoid and geolocation metadata.

The summary quality classifications are:

| Flag | Classification |
|---:|---|
| 0 | Good |
| 1 | Suspect |
| 2 | Degraded |
| 3 | Bad |

Nominal WSE candidates require good quality,
finite non-fill elevation, finite nonnegative
reported uncertainty and positive contributing
WSE pixel count.

Water-area quality is evaluated separately.

The native 100 m observations are preserved
without interpolation to the 30 m terrain grid.

Raster dimensions are determined dynamically.
Spatial resolution, CRS and scientific variable
alignment are checked before processing.

## 3.27 Computational Verification

The August satellite extraction was independently
checked using 200 sampled observations.

Results:

- Water elevation mismatches: zero.
- Summary quality mismatches: zero.
- Maximum sampled coordinate discrepancy:
  approximately 7.36e-10 m.

All 80 suspect-quality corridor observations
contained classification and geolocation
uncertainty flags.

The five degraded corridor observations
contained low-coherence water flags.

This establishes sampled computational
consistency, not physical measurement accuracy.

## 3.28 Comparative Satellite Observation Results

| Region | August nominal | September 068F | September 069F |
|---|---:|---:|---:|
| Domain | 0 | 12533 | 16335 |
| Non-ocean | 0 | 84 | 482 |
| Regional catchment | 0 | 0 | 116 |
| Debe | 0 | 0 | 3 |
| Penal | 0 | 0 | 0 |
| Drainage corridor | 0 | 0 | 29 |

The September 069F granule produced 29 nominal
WSE observations within 120 m of the corrected
drainage route.

Of these, 27 reported uncertainty of 0.25 m
or less, and all 29 reported uncertainty
of 0.50 m or less.

The observed corridor WSE ranged from
-0.349 m to 0.748 m, with a median of
-0.035 m.

Median reported uncertainty was 0.114 m.

Differences between acquisitions cannot be
attributed solely to satellite observation
geometry because acquisition dates, coverage
and environmental conditions also differ.

## 3.29 Native Pixel Footprint Screening

The full 100 m footprints were evaluated
against the aligned Copernicus Water Body Mask.

Strict exploratory selection required:

1. Nominal WSE quality.
2. Reported uncertainty not exceeding 0.25 m.
3. Full footprint within the computational domain.
4. No ocean-class overlap.
5. Some river-class overlap.

| Indicator | Count |
|---|---:|
| Nominal corridor candidates | 29 |
| Ocean footprint overlap | 2 |
| River footprint overlap | 15 |
| Strict exploratory candidates | 11 |
| Joint nominal WSE and water-area quality | 0 |

The exploratory retention rate was 37.93%.

The water-area quality result is an independent
quality check rather than a sequential filter.

The static WBM does not establish river conditions
on the satellite acquisition date.

The 11 observations are not yet accepted
hydraulic calibration measurements.

## 3.30 Longitudinal Water Elevation Analysis

Satellite observations are projected onto the
fixed 6.9623 km pre-ocean drainage route.

Chainage represents the nearest point on
the computational drainage route.

Nearby tributaries or adjacent water bodies
may result in incorrect reach attribution.

Figures 15-17 document observation distribution,
the longitudinal WSE profile and footprint
screening.

No independently verified water-surface slope,
flood depth or discharge has been established.

## 3.31 Vertical Datum Reconciliation - Planned

Before integrating satellite observations with
HEC-RAS, the vertical references must be
reconciled.

The investigation will evaluate:

- Product-specific geoid reference.
- Permanent-tide conventions.
- Geophysical corrections already applied.
- Local survey and tide-gauge datums.
- Systematic vertical offsets.
- Satellite observation representativeness.

Corrections must not be applied twice.

Satellite WSE must not be directly subtracted
from DSM elevations to estimate flood depth
without suitable terrain and datum validation.

## 3.32 Satellite Data Assimilation - Planned

Following development and calibration of a
hydraulic baseline, ensemble data assimilation
will be investigated.

An Ensemble Kalman Filter is one candidate
method for observation-informed state estimation.

The experimental design will compare:

- Baseline hydraulic simulation.
- Observation-informed hydraulic simulation.
- Independent withheld validation observations.
- Water-level error and bias.
- Flood extent agreement.
- Parameter and boundary-condition uncertainty.

Assimilation and independent validation
datasets must be separated.

Improvement in model performance must be
demonstrated rather than assumed.

No data assimilation has yet been performed.

## 3.33 Updated Scientific Limitations

The research remains subject to:

- DSM terrain accuracy and vegetation effects.
- Incomplete independent hydrography.
- Unverified physical coastal outlet.
- Static water-body classification.
- Narrow river and mixed-pixel effects.
- Sparse satellite observation timing.
- Unresolved vertical reference differences.
- Absence of joint nominal WSE and water-area
  quality within the investigated corridor.
- Outstanding river gauge and tidal records.
- Outstanding hydraulic calibration.

The research provides computationally screened
observational evidence, not an operational
flood forecasting system.

## 3.34 Reproducibility and Research Evidence

The SWOT checkpoint includes scientific results,
Python processing scripts, observation profiles,
research figures and SHA-256 file hashes.

[SWOT research checkpoint](../checkpoints/2026-12-08-swot-screening/README.md)

## Additional References

SWOT. Level 2 Water Mask Raster Image 100m
Data Product, Version D. NASA PO.DAAC.
https://doi.org/10.5067/SWOT-RASTER-D

Sangster, N., Bisnath, J., Maharajh, A.,
and Sammy, A. (2020). Investigation of the
watercourses and measures to alleviate flooding
in the Penal/Debe region. IConETech-2020,
pp. 441-452.
https://doi.org/10.47412/CHIF9112

<!-- RESEARCH_UPDATE_20261208_END -->


<!-- FINAL_COMPUTATIONAL_20261208_START -->
## Final integrated terrain and infrastructure screening (8 December 2026)

See [final checkpoint](../checkpoints/2026-12-08-final-computational/README.md) for exact run reports and limitations.

- Coastal exclusion: preserve land DSM values, mask WBM ocean class 1, and rerun unweighted GRASS D8. The V5 pre-ocean route has 190 cells and length 6,962.346 m; the end is 7.946 m from OSM coastline and 15.654 m from the nearest mapped Godineau River line. These are planar proximity metrics, not a surveyed outlet. CRS equivalence, exact dimensions and pixel geometry were required; permitted origin discrepancy was 1 mm (observed 0.035868 mm); no resampling in the alignment audit.
- Independent geographic alignment: union planar buffers of mapped lines at 30, 60, 120 m before intersecting the route; all-waterway alignment 53.6201%, 58.8594%, 66.8324%. OSM completeness and lineage are not established.
- Channel conditioning: lower selected OSM river cells by 0, 0.5, 1, 2 and 3 m on the same grid and ocean mask; 3,469 river cells selected. Recompute fixed-outlet catchments and route metrics. Nonzero scenarios fail to preserve Debe and/or regional contributing areas. At 0.5 m, the fixed Debe contributing area falls to one cell. Alternative outlets within 30, 60 and 120 m are diagnostic only, ranked by Jaccard similarity; at 0.5 m the best Debe alternative is 108.17 m away and recovers 80.52% of control cells. Retain V6B00. Lowering is hypothetical, not bathymetry; reuse of conditioning lines for alignment is not independent validation.
- Regional HAND: first downstream threshold cell, including self, on the D8 graph clipped at the fixed regional junction. Thresholds 100/500/1000 cells equal 0.09/0.45/0.90 km². Retain raw elevation differences; negative values take precedence over low-HAND votes and remain separately flagged. Evaluate 0.5/1/2/3/5 m. The 2 m consensus contains 78,103 all-three-low cells, 10,420 two-low, 24,751 one-low, 317,176 none-low and 16,760 negative-in-any cells. No prediction of flood depth, probability or inundation extent.
- Infrastructure: single archived OSM country PBF, source URL and SHA-256 recorded. Convert with GDAL OSM lines and points; select specified highway and place types. Split projected straight road segments at raster boundaries, use half-open cell membership, sum mapped way lengths by class/category. Distinct overlapping ways may double count; bridges may be elevated; place nodes are not population or settlement footprints. Source coverage unverified.
- Final audit: verify original PBF, HAND, consensus and infrastructure hashes; check all 15 catchment masks and Jaccard results, ocean exclusion and pilot partition; verify every regional D8 edge and local accumulation conservation; independently check 1,341,630 reference assignments and elevations; reconstruct all five consensus rasters; reconcile 74,011 exported road segments and place locations. No fresh GRASS simulation, independent PBF re-extraction or independent geoid recomputation in this final audit. Visual map review, source completeness, vertical datum reconciliation and physical flood validation remain outstanding.

<!-- FINAL_COMPUTATIONAL_20261208_END -->

<!-- SENTINEL1_HAND_20261208_START -->

## Historical Sentinel-1 and HAND Comparative Methodology

### Research purpose

The experiment evaluates whether multi-threshold HAND
consensus concentrates event-specific radar candidates
within a smaller terrain-screening domain.

It does not constitute a hydraulic flood simulation.

### Satellite acquisition

- Platform: Sentinel-1A
- Product: COPERNICUS/S1_GRD
- Acquisition mode: IW
- Polarizations: VV and VH
- Event date: 27 November 2022
- Descending relative orbit: 156
- Ascending relative orbit: 164

The event acquisitions began at approximately 09:52 UTC
and 22:18 UTC, corresponding to approximately 05:52
and 18:18 in Trinidad and Tobago.

The two viewing geometries were processed separately.

Seven reference acquisition dates were available for each
orbit between September and November 2022.

A minimum of four valid reference observations per pixel
was required.

The reference conditions were not independently confirmed
to be flood-free.

### Radar preprocessing

Daily mosaics were constructed independently by orbit.

Backscatter was transformed from logarithmic decibel
values into linear radar power before applying spatial
mean smoothing with a 30 m radius.

Filtered power was converted back to decibels.

The median of the smoothed reference observations
provided the reference backscatter.

The central classification rule required both:

- Event VV minus reference VV <= -3 dB.
- Event VV backscatter <= -15 dB.

VH was retained for observation-quality screening and
supporting change analysis but was not a separate
positive classification criterion.

Radar change thresholds of -2, -3, -4 and -5 dB
were investigated.

Historical permanent water was excluded using
JRC Global Surface Water occurrence >= 90%.

### Fixed-grid export

The Version 4 export used WGS 84 / UTM Zone 20N,
EPSG:32620, with 10 m projected pixel spacing.

- West: 658000 m
- East: 695500 m
- South: 1114000 m
- North: 1137500 m
- Raster width: 3750 pixels
- Raster height: 2350 pixels
- Total raster cells: 8812500

The export contained nine byte-encoded bands.

Invalid classifications were explicitly represented
by the value 255.

The two orbit classifications were combined into
four mutually exclusive classes:

- 0: Neither observation detected a candidate.
- 1: Descending observation only.
- 2: Ascending observation only.
- 3: Both observations.

Version 3 was retained as an earlier development
stage but superseded by Version 4 because the
former export exhibited pixel reconciliation
and watershed coverage discrepancies.

The Version 4 processing domain differs from Version 3;
their regional candidate areas are not directly comparable.

### Computational export verification

The cloud computational audit and local QGIS
verification reconciled the exported raster counts.

| Audit parameter | Result |
|---|---:|
| Total raster cells | 8812500 |
| Common eligible cells | 8236171 |
| Neither observation | 8233338 |
| Descending only | 524 |
| Ascending only | 986 |
| Both observations | 1323 |
| Reconciliation residual | 0 |
| Total integrity errors | 0 |

The common classification area across the rectangular
export was 823.6171 km2.

The orbit agreement Jaccard index was approximately
0.467 across this export domain.

Orbit agreement is not a measure of independent
classification accuracy.

### Integration with HAND

The original V6B00 regional watershed contained
447210 cells at 30 m spacing.

Each terrain cell was represented by nine 10 m
comparison pixels using pixel-centre assignment.

The original 402.489 km2 watershed area was preserved.

This alignment does not increase the native resolution
or accuracy of the original terrain observations.

Negative HAND values in any of the three drainage
thresholds were excluded from every comparative method.

The common eligible evaluation area was 387.405 km2,
representing approximately 96.25% of the watershed.

### Comparative classifications

The HAND screening height was 0 to 2 m inclusive.

Six terrain-screening methods were evaluated:

1. HAND 100.
2. HAND 500.
3. HAND 1000.
4. Strict consensus: all three classifications.
5. Majority consensus: at least two classifications.
6. Inclusive consensus: at least one classification.

Four satellite candidate definitions were evaluated:

1. Descending observation.
2. Ascending observation.
3. Candidates detected in both observations.
4. Candidates detected in either observation.

The factorial comparison produced 24 experiments.

### Comparative metrics

Candidate capture fraction:

Number of overlapping candidate pixels divided by
the total number of eligible satellite candidate pixels.

Screened fraction:

Number of HAND-screened pixels divided by the total
number of eligible evaluation pixels.

Candidate capture enrichment:

Candidate capture fraction divided by screened fraction.

Precision proxy, F1 proxy and Intersection over Union
were also calculated.

These metrics quantify spatial correspondence against
exploratory satellite classifications, not ground-truth
flood prediction performance.

### Reproducibility and limitations

The Version 4 checkpoint includes satellite input files,
computational audit statistics, comparison rasters,
24 comparative experiments, four research figures
and a SHA256 manifest.

Exact executed Earth Engine and QGIS source scripts
require separate preservation if not yet archived.

No independent physical flood validation was performed.

Only one historical event was investigated in this original experiment. Phase 9C subsequently assessed the 2024 event.

Vegetation, urban radar scattering, acquisition timing,
antecedent wetness and unresolved classification
uncertainty may influence satellite candidate detection.

Negative HAND terrain is excluded from the comparison.

The 10 m comparison pixels are not independent
statistical terrain samples.

See the complete research checkpoint:

[Sentinel-1 and HAND comparison](../checkpoints/2026-12-08-sentinel1-hand-comparison/README.md)

<!-- SENTINEL1_HAND_20261208_END -->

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


## Independent-event computational methodology

The archived Phase 7J Version 4 radar algorithm was
retained for the November 2024 event.

Sentinel-1A descending relative orbit 156 and ascending
relative orbit 164 were processed independently using
seven reference dates per orbit.

The processing retained the 30 m smoothing radius,
minimum four valid reference dates per pixel, central
backscatter decrease threshold of 3 dB, event VV limit
of -15 dB and permanent-water exclusion.

The nine-band satellite export retained a fixed
3750 by 2350 pixel grid, EPSG:32620, 10 m resolution
and NoData value 255.

Phase 9C independently checked raster integrity and
reconstructed the original watershed and priority
footprints before conducting comparative screening.

Satellite pixel centres were assigned to original
native terrain cells without categorical interpolation.

Phase 9D aggregated candidate pixels into native
terrain cells and eight-neighbour spatial components.

Distance to the priority footprint was calculated as
the minimum planar distance from a satellite pixel
centre to a native priority-cell rectangle.

Drainage reference distances are straight-line
distances, not hydraulic or flow-path distances.

The two historical events do not represent independent
watersheds, and nearby radar pixels remain spatially
dependent.

No screening parameter was adjusted using the
independent-event results.
