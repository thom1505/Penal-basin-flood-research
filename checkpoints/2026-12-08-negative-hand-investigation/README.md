# Penal Basin Negative HAND Investigation

Researcher: Rheal Thomas

Computational checkpoint: 8 December 2026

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
- Only one historical event has been assessed.
- Radar candidate detection is not independent flood ground truth.
- The combined framework was developed using the evaluated event.
- Negative HAND is retained as an uncertainty class.
- Additional historical events and physical observations are required.
- No original terrain inputs were modified.

## Diagnostic figures

![32_Negative_HAND_Magnitude](figures/32_Negative_HAND_Magnitude.png)

![33_Negative_HAND_Radar_Overlap](figures/33_Negative_HAND_Radar_Overlap.png)

![34_Whole_Watershed_Priority](figures/34_Whole_Watershed_Priority.png)

## Source provenance

Exact executed source not yet preserved.
