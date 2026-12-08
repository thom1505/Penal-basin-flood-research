\# CHAPTER 3 — RESEARCH METHODOLOGY



\## An Integrated Computational Framework for Investigating Flooding in the Penal–South Oropouche Region, Trinidad and Tobago



\*\*Researcher:\*\* Rheal Thomas  

\*\*Development status:\*\* December 2026



\## 3.1 Introduction



This research adopts an integrated geospatial, hydrological and hydraulic modelling methodology to investigate the mechanisms contributing to persistent flooding in Penal and the wider South Oropouche region of southern Trinidad.



The research is motivated by the need to understand the interactions between rainfall variability, catchment characteristics, surface runoff, drainage connectivity, land-use changes, infrastructure limitations and downstream hydraulic conditions.



Rather than attributing flooding solely to rainfall magnitude, the study considers flooding as the outcome of multiple interacting processes occurring across a connected watershed system.



The methodology integrates digital elevation modelling, geographic information systems, computational watershed delineation, drainage-network analysis, Height Above the Nearest Drainage (HAND) modelling, rainfall frequency analysis, rainfall-runoff simulation and hydraulic flood modelling.



A central feature of the research is the implementation of a computational verification and stress-testing framework. This framework evaluates the sensitivity of watershed delineation to model boundaries, terrain representation, drainage assumptions and parameter selection before proceeding to more complex hydrological and hydraulic simulations.



\## 3.2 Research Design



The study adopts a quantitative, computational and spatially distributed research design.



The research is organized into the following interconnected phases:



1\. Geospatial data acquisition and preprocessing.

2\. Digital elevation model development.

3\. Surface drainage and flow accumulation modelling.

4\. Pilot catchment delineation.

5\. Catchment physical characterization.

6\. Computational stress testing and domain convergence.

7\. Terrain-based flood susceptibility screening using HAND.

8\. Physical drainage and coastal boundary validation.

9\. Historical rainfall and extreme-event analysis.

10\. Rainfall-runoff modelling using HEC-HMS.

11\. Hydraulic flood modelling using HEC-RAS.

12\. Historical flood validation.

13\. Infrastructure and flood mitigation scenario analysis.



The methodology is iterative. Findings from later stages may require revisions to earlier assumptions, computational boundaries, terrain conditioning or model parameterization.



\## 3.3 Research Hypotheses



The research will investigate the following hypotheses:



| Hypothesis | Proposed investigation |

|---|---|

| H1 | Changes in extreme rainfall characteristics contribute to persistent flooding, independently of annual rainfall totals. |

| H2 | Low-gradient terrain and regional drainage connectivity influence flood accumulation and duration. |

| H3 | Drainage infrastructure limitations contribute to localized flooding and upstream hydraulic restrictions. |

| H4 | Downstream water levels, tidal conditions and backwater effects influence flood severity. |

| H5 | Land-use changes and increasing imperviousness influence surface runoff generation. |

| H6 | Watershed delineation and terrain-based screening are sensitive to computational domain boundaries and drainage-network assumptions. |



These hypotheses are to be evaluated independently and collectively. No assumption is made that annual rainfall has declined or that any single mechanism is the dominant cause of flooding.



\## 3.4 Description of the Study Area



The study focuses on Penal, Debe and surrounding communities within the wider South Oropouche region of Trinidad.



The research area includes residential communities, transportation infrastructure, agricultural areas, river networks, low-lying terrain and surrounding upland contributing areas.



Two pilot catchments were initially established to investigate localized hydrological characteristics and develop the computational methodology.



| Catchment | Area (km²) |

|---|---:|

| Debe — Trial 04 | 21.6711 |

| Penal — Trial 05 | 2.1627 |

| Combined pilot area | 23.8338 |

| Regional contributing area — Trial 09 | 402.4890 |



The regional contributing area represents the computationally delineated watershed upstream of a selected common drainage junction. It is not yet established as the complete physical South Oropouche River Basin.



A study-area location map incorporates terrain elevations, catchment boundaries, roads, streets, waterways, settlements and the spatial relationship between the pilot catchments and regional contributing terrain.



\*\*Figure 3.1: Study-area location and regional watershed context.\*\*



\## 3.5 Data Acquisition



The research utilizes remotely sensed terrain information, geospatial datasets, meteorological observations and engineering infrastructure information.



| Dataset | Purpose | Status |

|---|---|---|

| Copernicus GLO-30 elevation model | Terrain and watershed modelling | Acquired |

| Road and street network | Infrastructure context | Acquired; coverage review required |

| River and waterway network | Drainage comparison | Acquired; validation required |

| Settlement locations | Geographic reference | Acquired |

| Coastline and water-body mask | Marine and terrestrial separation | Required |

| Historical rainfall observations | Trend and frequency analysis | Required |

| River discharge observations | Hydrological calibration | Required |

| Historical flood extents | Independent flood validation | Required |

| Soil characteristics | Infiltration and runoff estimation | Required |

| Land-use and land-cover datasets | Runoff and roughness parameters | Required |

| Bridge and culvert geometry | Hydraulic restrictions | Required |

| River cross-sections and bathymetry | Hydraulic model development | Required |

| Coastal water-level observations | Downstream boundary conditions | Required |



Existing OpenStreetMap-derived context layers will be assessed for coverage, positional accuracy, acquisition date and licensing before being used for independent drainage validation.



\## 3.6 Software and Computational Environment



The framework integrates open-source geospatial software, scientific programming libraries and established hydrological and hydraulic modelling applications.



| Software | Application |

|---|---|

| QGIS 3.44.16 | Spatial analysis, visualization and cartography |

| GRASS GIS 8.5.0 | Drainage modelling and watershed delineation |

| GDAL 3.13.3 | Raster processing and spatial transformations |

| Python 3.12.16 | Computational algorithms and automated testing |

| NumPy | Numerical computation and raster analysis |

| Git and GitHub | Version control and reproducibility |

| HEC-HMS | Planned rainfall-runoff modelling |

| HEC-RAS | Planned hydraulic and inundation modelling |



Python and PyQGIS are used to automate data processing, numerical verification, research map generation and structured result reporting.



The computational framework is maintained through a version-controlled GitHub repository.



\## 3.7 Coordinate Reference System and Raster Standardization



All terrain and hydrological datasets are standardized using the WGS 84 / UTM Zone 20N projected coordinate reference system, EPSG:32620.



The projected coordinate system enables distances, catchment areas and drainage lengths to be calculated in metric units.



The terrain model uses a standardized horizontal grid spacing of 30 m.



The area represented by each raster cell is:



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



\## 3.8 Digital Elevation Model Development



\### 3.8.1 Terrain preprocessing



The Copernicus 30 m elevation dataset was acquired and reprojected using GDAL.



Bilinear interpolation was applied during reprojection of the continuous elevation surface.



Preprocessing included:



\- Coordinate reference system transformation.

\- Raster clipping and spatial extent definition.

\- Resolution standardization.

\- NoData identification.

\- Raster alignment verification.

\- Elevation statistics.

\- Computational domain expansion.



The Copernicus dataset represents a digital surface model rather than a surveyed bare-earth terrain model. Consequently, elevations may contain contributions from vegetation, buildings and infrastructure.



This limitation is particularly relevant to low-gradient floodplains and narrow river channels.



\### 3.8.2 Controlled terrain expansion



Initial watershed stress tests revealed that the computational boundaries influenced the delineated contributing area.



A systematic domain expansion experiment was therefore implemented.



| Model | Columns | Rows | Domain area (km²) |

|---|---:|---:|---:|

| V1 | 757 | 626 | 426.4938 |

| V2 | 757 | 826 | 562.7538 |

| V3 | 1,157 | 826 | 860.1138 |

| V4 | 1,357 | 1,026 | 1,253.0538 |

| V5 | 1,557 | 1,026 | 1,437.7338 |



The computational footprint includes all valid raster cells and should not be interpreted as terrestrial watershed area.



The expansion sequence comprised:



\- V2: 6 km northward expansion.

\- V3: 6 km expansion eastwards and westwards.

\- V4: 3 km expansion in all four directions.

\- V5: targeted 6 km eastern expansion.



For the controlled comparisons from V2 onwards, existing overlapping terrain elevations were preserved exactly.



Elevation agreement was evaluated using root mean square error:



RMSE = √\[Σ(z\_new − z\_old)² / N]



A zero overlap RMSE was obtained for the V2–V3, V3–V4 and V4–V5 controlled expansion experiments.



This procedure isolates computational domain effects from changes in existing elevation values. Zero overlap RMSE demonstrates identical overlapping data; it does not establish absolute terrain accuracy.



\## 3.9 Surface Drainage and Flow Accumulation Modelling



\### 3.9.1 Single-flow direction algorithm



Surface drainage was evaluated using the single-flow direction D8 methodology implemented through GRASS GIS `r.watershed`.



Each nonterminal raster cell is assigned one downstream flow direction among its eight neighboring cells.



| GRASS direction code | Direction |

|---:|---|

| 1 | Northeast |

| 2 | North |

| 3 | Northwest |

| 4 | West |

| 5 | Southwest |

| 6 | South |

| 7 | Southeast |

| 8 | East |



Orthogonal cell-centre distances are 30 m, while diagonal distances are approximately 42.426 m.



The controlled experiments utilized the following settings:



| Parameter | Setting |

|---|---|

| Flow direction | Single-flow direction, D8 |

| Elevation resolution | 30 m |

| Flow-weight raster | None |

| Positive accumulation override | Disabled |

| Convergence parameter | 5 |

| Memory allocation | 300 MB |

| Depression input | None |

| Blocking input | None |

| Basin threshold | Not applied to accumulation and direction generation |



The convergence parameter was retained consistently across experiments, although it relates to multiple-flow direction modelling rather than controlling the selected D8 routing.



Negative accumulation values were preserved because they provide information about potentially underestimated contributing areas associated with computational boundary effects.



\### 3.9.2 Flow accumulation



For a complete, unweighted, acyclic D8 drainage network, the graph-based accumulation associated with cell i can be expressed as:



F(i) = 1 + Σ F(j)



Where j represents all cells draining directly into cell i.



The theoretical accumulation represents the cell itself and all upstream contributing cells.



Independent graph-based traversal was subsequently used to verify the accumulation outputs and investigate discrepancies.



\## 3.10 Watershed Delineation and Outlet Selection



Initial catchment delineation was performed using GRASS GIS `r.water.outlet`.



The selected pilot outlets and subsequently identified regional junction are located at the following projected coordinates:



| Location | Easting (m) | Northing (m) |

|---|---:|---:|

| Debe pilot outlet | 667113.2329 | 1127608.2913 |

| Penal pilot outlet | 669363.2329 | 1124728.2913 |

| Regional common junction | 665043.2329 | 1128448.2913 |



The pilot outlets were selected through computational drainage analysis and examination of the spatial study area.



Independent upstream traversal was implemented in Python using a reverse D8 graph-search algorithm.



The procedure:



1\. Identifies the raster cell corresponding to the outlet coordinates.

2\. Examines neighboring cells.

3\. Identifies cells whose drainage direction leads to the current cell.

4\. Adds previously unvisited contributing cells to a processing queue.

5\. Repeats the procedure until no further upstream cells can be identified.

6\. Calculates the total contributing area.



Raster-derived catchments were compared against independently reconstructed catchments to verify spatial and numerical agreement.



The selected outlets remain candidate hydrological reference points pending independent physical verification.



\## 3.11 Catchment Physical Characterization



The pilot catchments were characterized using terrain, morphometric and drainage-network parameters.



\### 3.11.1 Elevation and relief



Minimum, maximum and mean elevations were calculated from all valid terrain cells within each catchment.



Catchment relief was determined as:



R = Z\_max − Z\_min



\### 3.11.2 Terrain slope



Terrain slope was calculated using the GDAL Horn gradient algorithm and expressed in degrees.



Slope analysis included mean, median, maximum and 95th percentile slopes, together with proportions of low-gradient and steep terrain.



The 2-degree and 15-degree thresholds were adopted as exploratory screening values rather than calibrated flood susceptibility thresholds.



\### 3.11.3 Drainage density



Drainage density was calculated using:



D\_d = L\_t / A\_c



Where:



\- D\_d = drainage density, km/km².

\- L\_t = total extracted drainage-segment length, km.

\- A\_c = catchment area, km².



Drainage networks were evaluated using accumulation thresholds of 100, 500 and 1,000 cells to investigate sensitivity to stream-network representation.



\### 3.11.4 Catchment shape and compactness



The compactness coefficient was calculated using:



K\_c = P / \[2√(πA\_c)]



Where P is catchment perimeter.



Raster-derived perimeter and compactness results are interpreted in relation to the 30 m grid resolution.



\### 3.11.5 Longest upstream flow path



The longest drainage path terminating at each pilot outlet was determined using D8 graph traversal and accumulated orthogonal and diagonal distances.



The path gradient was calculated from the elevation difference between the upstream starting point and the outlet, divided by the path length.



| Parameter | Debe | Penal |

|---|---:|---:|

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



\## 3.12 Computational Stress Testing and Model Convergence



\### 3.12.1 Stress-testing framework



A computational stress-testing framework was developed to evaluate watershed model consistency before accepting the regional delineation.



The framework examines:



\- Raster alignment.

\- Catchment area conservation.

\- Accumulation agreement.

\- Upstream and downstream connectivity.

\- Drainage cycles.

\- Catchment overlap.

\- Pilot catchment containment.

\- Boundary intersections.

\- Boundary clearance.

\- Negative accumulation.

\- Sensitivity to computational domain expansion.

\- Spatial convergence.



\### 3.12.2 Spatial convergence



Successive watershed delineations were compared using percentage area change:



ΔA% = 100 × (A\_new − A\_old) / A\_old



Spatial agreement was evaluated using the Jaccard similarity coefficient:



J = |B\_old ∩ B\_new| / |B\_old ∪ B\_new|



Where B\_old and B\_new represent the contributing-cell sets from successive computational domains.



The Jaccard coefficient was expressed as a percentage.



\### 3.12.3 Numerical acceptance criteria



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



\### 3.12.4 Domain convergence results



| Model | Regional area (km²) | Area change (%) | Jaccard agreement (%) |

|---|---:|---:|---:|

| V2 | 350.8704 | — | — |

| V3 | 398.0376 | 13.4429 | 88.1501 |

| V4 | 402.4881 | 1.1181 | 98.8943 |

| V5 | 402.4890 | 0.000224 | 99.999776 |



The V5 model passed all 11 numerical acceptance checks for the V4–V5 comparison.



Only one additional contributing raster cell was identified, representing 900 m².



The two original pilot catchments retained complete spatial agreement.



A particularly significant finding was that a watershed could contain no negative accumulation flags and no computational boundary intersections while remaining sensitive to further domain expansion.



Consequently, watershed acceptance requires explicit spatial convergence testing rather than reliance on boundary-intersection checks alone.



V5 was adopted as the provisional numerical baseline for subsequent physical validation.



\## 3.13 Height Above the Nearest Drainage Modelling



\### 3.13.1 Theoretical basis



HAND is a terrain-normalization technique that expresses local elevation relative to the drainage cell to which a location is hydrologically connected.



The approach is based on the methodology developed by Nobre et al. (2011).



For each contributing cell i:



HAND\_i = Z\_i − Z\_d(i)



Where:



\- Z\_i = surface elevation of cell i.

\- Z\_d(i) = elevation of the first designated downstream drainage cell along the flow path.



HAND differs from absolute elevation because it incorporates the spatial relationship between terrain and its associated drainage network.



\### 3.13.2 Computational implementation



A custom Python algorithm was developed to propagate drainage reference elevations upstream through the D8 network.



Designated drainage cells were identified using accumulation thresholds.



Two pilot scenarios were evaluated:



| Scenario | Threshold (cells) | Contributing area threshold (km²) |

|---|---:|---:|

| HAND 100 | 100 | 0.09 |

| HAND 500 | 500 | 0.45 |



All 26,482 pilot catchment cells were assigned a drainage reference elevation under both scenarios.



Raw negative HAND values were retained for uncertainty investigation.



Although the original screening rasters clipped negative values to zero, subsequent sensitivity analysis explicitly excluded these flagged cells from the low-relative-height agreement classes.



\### 3.13.3 HAND sensitivity assessment



A 2 m relative-height threshold was adopted for exploratory sensitivity analysis.



| Classification | Area (km²) | Percentage |

|---|---:|---:|

| Above 2 m in both scenarios | 15.4053 | 64.636 |

| Within 2 m in both scenarios | 6.6186 | 27.770 |

| Within 2 m — HAND 100 only | 1.2591 | 5.283 |

| Within 2 m — HAND 500 only | 0.0261 | 0.110 |

| Negative HAND uncertainty | 0.5247 | 2.201 |



The mean absolute difference between scenarios was 1.7373 m across non-flagged cells, with a maximum absolute difference of approximately 14.9778 m.



Independent computational reproduction successfully reproduced all six stored HAND and sensitivity rasters.



The HAND outputs represent relative terrain-height screening rather than validated flood depths or inundation probabilities.



Regional HAND development will follow physical drainage verification and terrain-conditioning experiments.



\## 3.14 Physical Drainage and Coastal Boundary Validation



Despite computational convergence, physical drainage validation remains necessary.



The modelled route downstream of the common junction consists of 460 cells with a total length of approximately 18.4175 km.



Of these cells, 281 have surface elevations at or below zero.



The route terminates at the western computational boundary with a negative drainage direction code of −4.



This termination represents a computational grid exit and is not evidence of a physically verified river mouth.



The following procedures are proposed:



1\. Obtain independent coastline and water-body classification datasets.

2\. Identify marine cells without removing legitimate low-lying terrestrial terrain.

3\. Compare computed drainage paths with mapped and surveyed river channels.

4\. Establish the actual receiving channels and coastal discharge locations.

5\. Evaluate channel connectivity at roads, bridges and culverts.

6\. Compare raw and hydrologically conditioned terrain.

7\. Repeat watershed delineation and convergence testing following terrain corrections.

8\. Evaluate tidal and backwater effects separately within the hydraulic model.



Land–ocean masking will be treated as a controlled sensitivity experiment rather than automatically assuming that all zero or negative elevations represent marine areas.



\## 3.15 Historical Rainfall and Extreme-Event Analysis — Planned



Historical rainfall observations will be acquired from relevant meteorological and water-resource authorities, supplemented where appropriate by independently evaluated gridded precipitation products.



Quality-control procedures will include:



\- Missing-data assessment.

\- Record-length evaluation.

\- Temporal consistency checks.

\- Identification of potential station relocations and inhomogeneities.

\- Comparison between neighboring stations.

\- Assessment of temporal and spatial representativeness.



Annual rainfall totals, seasonal rainfall, extreme daily rainfall, event duration, antecedent rainfall and rainfall intensity will be investigated.



The proposed statistical analysis includes:



\- Mann–Kendall trend testing.

\- Sen's slope estimation.

\- Extreme precipitation indices.

\- Annual maximum rainfall analysis.

\- Intensity–duration–frequency relationships.

\- Generalized Extreme Value or other defensible probability distributions.

\- Confidence intervals and uncertainty assessment.



Temporal autocorrelation and record quality will be considered when interpreting trend significance.



The objective is to establish whether flood-producing rainfall characteristics have changed, independently of any observed change in annual rainfall totals.



Subdaily rainfall observations will be required for reliable short-duration intensity analysis.



\## 3.16 Hydrological Modelling Using HEC-HMS — Planned



Following physical watershed validation, the regional contributing area will be subdivided into hydrologically meaningful modelling units.



Sub-basins, reaches and junctions will be defined using drainage connectivity, terrain characteristics, land use, soil properties and available observations.



The HEC-HMS model will incorporate:



\- Precipitation inputs.

\- Rainfall losses and infiltration.

\- Surface runoff transformation.

\- Baseflow where relevant.

\- Channel routing.

\- Catchment storage.



Candidate loss methods include SCS Curve Number and Green–Ampt infiltration, subject to data availability and suitability.



Candidate runoff transformation methods include SCS and Clark unit hydrographs.



Channel routing alternatives will be evaluated according to channel geometry, observed travel times and hydraulic characteristics.



Model parameters will be calibrated using observed rainfall-runoff events and assessed using independent validation events where sufficient observations are available.



The resulting discharge hydrographs will provide upstream and lateral inflow boundary conditions for HEC-RAS.



\## 3.17 Hydraulic Modelling Using HEC-RAS — Planned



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



Historical flood events will be selected using available rainfall records, river observations, satellite imagery, flood reports, high-water marks and field evidence.



Calibration and validation datasets will be separated wherever practicable.



Proposed hydrological evaluation metrics include:



\- Nash–Sutcliffe efficiency.

\- Kling–Gupta efficiency.

\- Root mean square error.

\- Peak discharge error.

\- Peak timing error.

\- Runoff volume bias.



Spatial flood validation will include:



\- Critical Success Index.

\- Probability of detection.

\- False alarm ratio.

\- Observed versus simulated flood extent.

\- Water-depth and water-level errors where observations exist.



Observational uncertainty, satellite detection limitations and differences in flood observation timing will be documented.



\## 3.19 Flood Mitigation and Infrastructure Scenarios — Planned



Following calibration and validation, the modelling framework will be applied to alternative engineering and land-management scenarios.



Proposed scenarios include:



| Scenario | Investigation |

|---|---|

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



Scenario performance will be evaluated using changes in flood depth, inundation extent, flood duration, affected infrastructure and residual flood risk.



Where suitable cost information becomes available, the analysis may support prioritization of capital improvement projects.



\## 3.20 Research Reproducibility and Version Control



The research framework is maintained using Git and GitHub.



The repository incorporates computational algorithms, research maps, documentation, numerical results and historical checkpoints.



Reproducibility procedures include:



\- Preservation of original terrain inputs.

\- Versioned model domains.

\- Documented processing parameters.

\- Independent numerical verification.

\- Automated computational tests.

\- Structured JSON and CSV results.

\- File-integrity checks using SHA-256.

\- Version-controlled scripts.

\- Consistent cartographic outputs.

\- Explicit documentation of model failures and corrective actions.



Raw data redistribution remains subject to relevant licensing and access permissions.



The repository is intended to support transparent scientific development and progressive verification of the modelling framework.



\## 3.21 Methodological Limitations



The principal limitations identified at the current research stage are:



\- The use of a 30 m digital surface model rather than high-resolution surveyed bare-earth terrain.

\- Unverified physical drainage connectivity and coastal outlet locations.

\- Incomplete representation of small drains, culverts and other hydraulic structures.

\- Potential sensitivity to terrain conditioning and drainage initiation thresholds.

\- Absence of independently validated regional flood extents.

\- Outstanding rainfall, discharge and downstream water-level observations.

\- Uncalibrated HAND screening thresholds.



The numerical convergence of the selected regional watershed does not independently establish its physical accuracy or suitability for operational flood forecasting.



These limitations will be addressed progressively through independent data acquisition, physical validation and sensitivity analysis.



\## 3.22 Expected Research Contribution



The research aims to develop a reproducible computational framework that integrates terrain analysis, numerical watershed verification, hydrological modelling, hydraulic simulation and engineering scenario assessment.



The primary methodological contribution is the systematic incorporation of computational stress testing and spatial convergence analysis into watershed development before flood simulation.



This approach is intended to reduce the risk of accepting incomplete or boundary-sensitive catchment models and to provide a transparent foundation for investigating interacting flood mechanisms.



The resulting framework is expected to support evidence-based flood management, drainage infrastructure assessment and future engineering interventions in the Penal–South Oropouche region.



\## References



1\. Nobre, A. D., et al. (2011). Height Above the Nearest Drainage — a hydrologically relevant new terrain model. \*Journal of Hydrology\*, 404, 13–29. https://doi.org/10.1016/j.jhydrol.2011.03.051



2\. GRASS GIS. \*r.watershed — Hydrological parameters and watershed analysis\*. https://grass.osgeo.org/grass-stable/manuals/r.watershed.html



3\. GRASS GIS. \*r.water.outlet — Watershed basin delineation\*. https://grass.osgeo.org/grass-stable/manuals/r.water.outlet.html



4\. Copernicus Data Space Ecosystem. \*Copernicus Digital Elevation Model documentation\*. https://documentation.dataspace.copernicus.eu/Data/Others/CCM.html



5\. US Army Corps of Engineers, Hydrologic Engineering Center. \*HEC-HMS documentation\*. https://www.hec.usace.army.mil/confluence/hmsdocs



6\. US Army Corps of Engineers, Hydrologic Engineering Center. \*HEC-RAS documentation\*. https://www.hec.usace.army.mil/confluence/rasdocs



7\. Thomas, R. (2026). \*Penal Basin Flood Research Framework\*. Research software repository. https://github.com/thom1505/Penal-basin-flood-research

