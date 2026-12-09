# Historical Sentinel-1 and Multi-Threshold HAND Comparison

**Researcher:** Rheal Thomas

**Computational checkpoint:** 8 December 2026

**Historical flood event:** 27 November 2022

## Research configuration

- Sentinel-1A relative orbits 156 and 164
- Terrain baseline V6B00
- Satellite pixel spacing: 10 m
- Native HAND resolution: 30 m
- CRS: EPSG:32620
- HAND drainage thresholds: 100, 500 and 1000 cells
- HAND screening height: 0–2 m
- Central radar change threshold: -3 dB

## Computational verification

| Parameter | Result |
|---|---:|
| Regional watershed area | 402.489 km2 |
| Original watershed cells | 447,210 |
| Aligned watershed pixels | 4,024,890 |
| Evaluation area | 387.405 km2 |
| Evaluation coverage | 96.2523% |
| Negative HAND exclusion | 15.084 km2 |
| Comparative experiments | 24 |
| New research figures | 4 |
| Computational audit | PASS |

## Historical satellite observations

| Observation | Candidate pixels | Area (ha) |
|---|---:|---:|
| Morning | 1089 | 10.89 |
| Evening | 1355 | 13.55 |
| Both | 765 | 7.65 |
| Either | 1679 | 16.79 |

These values refer to the common eligible watershed evaluation domain.

## Comparative results

| Method | Screened area (km2) | Both capture | Either capture | Both enrichment |
|---|---:|---:|---:|---:|
| HAND 100 | 99.8811 | 100% | 98.81% | 3.8787 |
| HAND 500 | 79.7490 | 100% | 99.05% | 4.8578 |
| HAND 1000 | 72.2799 | 100% | 99.05% | 5.3598 |
| Strict consensus | 70.2927 | 100% | 98.69% | 5.5113 |
| Majority consensus | 79.6707 | 100% | 99.05% | 4.8626 |
| Inclusive consensus | 101.9466 | 100% | 99.17% | 3.8001 |

## Principal findings

Strict three-threshold HAND consensus screened 18.1445%
of eligible terrain while capturing all 765 eligible
dual-orbit radar candidate pixels.

It captured 1657 of 1679 either-orbit candidate pixels.

Relative to HAND 100, strict consensus reduced the
screened terrain area by approximately 29.62% without
losing eligible dual-orbit candidates.

All six methods captured every eligible dual-orbit
candidate. Strict consensus distinguished itself through
its smaller screened area rather than greater recall.

Candidate capture enrichment is a descriptive measure
of spatial concentration, not a statistical significance test.

## Research figures

### Historical satellite candidate observations

![Sentinel-1 agreement](maps/23_Regional_Sentinel1_Agreement_V4.png)

### HAND and Sentinel-1 comparison

![HAND satellite comparison](maps/24_HAND_Sentinel1_Comparison_V4.png)

### Regional HAND consensus

![Regional HAND](maps/25_Regional_HAND_Aligned_V4.png)

### Comparative performance

![Comparative performance](maps/26_HAND_Comparative_Performance_V4.png)

## Scientific limitations

- Radar classifications are exploratory flood candidates.
- Satellite non-detection does not establish absence of flooding.
- The reported capture fractions are not flood prediction accuracy.
- Negative HAND areas were excluded from the evaluation.
- Only one historical event was investigated.
- Resampling does not improve the native terrain resolution.
- Physical flood validation remains outstanding.
- Additional historical events and independent inundation
  evidence are required to evaluate generalizability.

## Reproducibility

The checkpoint preserves verified satellite inputs,
comparison rasters, statistical reports, maps and file hashes.

The original terrain inputs remain associated with the
V6B00 computational baseline.

The scripts directory contains source files where available.
The exact executed source must be retained for full reproducibility.
