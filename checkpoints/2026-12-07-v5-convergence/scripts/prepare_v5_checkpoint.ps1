# Prepare a new, separate checkpoint. No commit/push or raw data redistribution.
$ErrorActionPreference = 'Stop'
$repo = 'C:\Penal-basin-flood-research'
$d = Join-Path $HOME 'Downloads'
$base = Join-Path $d 'Penal_Research_Atlas'
$v5 = Join-Path $d 'Penal_V5_Convergence\20261207_223242_732889'
$mapRoot = Join-Path $d 'Penal_V5_Research_Atlas'
$run = Get-ChildItem $mapRoot -Directory | Sort-Object Name -Descending | Where-Object { (Test-Path (Join-Path $_.FullName 'map_manifest.csv')) -and (Test-Path (Join-Path $_.FullName 'map_audit.json')) } | Select-Object -First 1
if (-not $run) { throw 'Run the V5 map builder in QGIS first.' }
$relative = 'checkpoints/2026-12-07-v5-convergence'
Set-Location $repo
if (-not (Test-Path '.git')) { throw 'Repository not found.' }
if (Test-Path $relative) { throw 'Checkpoint already exists. Review existing files instead of overwriting.' }
$dirty = git status --porcelain -- README.md CHANGELOG.md
if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'Review and commit existing README/CHANGELOG edits before proceeding.' }
$readme = Get-Content README.md -Raw
$pattern = '(?ms)^## (?:Research Map Gallery|Regional Watershed Map|Regional catchments and HAND research atlas)[ \t]*\r?\n.*?(?=^## [^#]|\z)'
if ([regex]::Matches($readme,$pattern).Count -ne 1) { throw 'Expected one existing map gallery section; inspect README before replacing.' }
$old = @(Import-Csv (Join-Path $base 'map_manifest.csv'))
$new = @(Import-Csv (Join-Path $run.FullName 'map_manifest.csv'))
$items = @()
foreach ($i in $old) { $items += [pscustomobject]@{ID=[int]$i.map; Source=(Join-Path $base $i.relative_file); DPI=$i.dpi} }
foreach ($i in $new) { $items += [pscustomobject]@{ID=[int]$i.map; Source=(Join-Path $run.FullName $i.relative_file); DPI=$i.dpi} }
if ($items.Count -ne 11 -or (($items.ID | Sort-Object -Unique) -join ',') -ne '1,2,3,4,5,6,7,8,9,10,11') { throw 'Expected exactly 11 distinct atlas maps.' }
foreach ($i in $items) { if (-not (Test-Path $i.Source -PathType Leaf)) { throw "Missing map $($i.Source)" } }
$audit = Get-Content (Join-Path $run.FullName 'map_audit.json') -Raw | ConvertFrom-Json
$r = Get-Content (Join-Path $v5 'convergence_results.json') -Raw | ConvertFrom-Json
if (-not $r.numerical_criteria_passed -or $r.V5.Regional.cells -ne 447210 -or $audit.source_v5_run -ne '20261207_223242_732889') { throw 'V5 result mismatch.' }
$results = @(
    @{Source=(Join-Path $d 'Penal_Stress_Test\20261207_215023_418115\stress_test_results.json'); Name='V2_Trial06_Stress_Test.json'},
    @{Source=(Join-Path $d 'Penal_V2_V3_Stress_Test\20261207_221532\stress_test_results.json'); Name='V2_V3_Comparison.json'},
    @{Source=(Join-Path $d 'Penal_V3_V4_Stress_Test\20261207_222059\convergence_results.json'); Name='V3_V4_Comparison.json'},
    @{Source=(Join-Path $d 'Penal_V3_V4_Stress_Test\20261207_222059\spatial_diagnostic_results.json'); Name='V4_Spatial_Diagnostic.json'},
    @{Source=(Join-Path $v5 'convergence_results.json'); Name='V4_V5_Comparison.json'},
    @{Source=(Join-Path $v5 'grass_parameters.json'); Name='V5_GRASS_Parameters.json'},
    @{Source=(Join-Path $run.FullName 'map_audit.json'); Name='V5_Map_Audit.json'},
    @{Source=(Join-Path $base 'HAND_Sensitivity_Statistics.csv'); Name='HAND_Sensitivity_Statistics.csv'}
)
foreach ($i in $results) { if (-not (Test-Path $i.Source -PathType Leaf)) { throw "Missing evidence: $($i.Source)" } }
$code = @('Penal_V5_Convergence.py','build_v5_maps.py','build_atlas.py','reproduce_hand.py','stress_test.py','test_stress_test.py','prepare_v5_checkpoint.ps1')
foreach ($f in $code) { if (-not (Test-Path (Join-Path $PSScriptRoot $f))) { throw "Missing script: $f" } }
$titles = @('Pilot regional watershed analysis','Regional terrain elevation','Terrain slope','Pilot drainage connectivity','HAND 100 screening','HAND 500 screening','HAND sensitivity','HAND absolute difference','Trial 09 regional watershed partition','V2-V5 cumulative convergence','Downstream route elevation audit')
$names = @('01_Regional_Watersheds.png','02_Terrain_Elevation.png','03_Terrain_Slope.png','04_Drainage_Connectivity.png','05_HAND_100.png','06_HAND_500.png','07_HAND_Sensitivity_2m.png','08_HAND_Absolute_Difference.png','09_Trial09_Regional_Partition.png','10_V2_V5_Domain_Convergence.png','11_Coastal_Route_Elevation_Audit.png')
New-Item -ItemType Directory -Path "$relative/maps","$relative/results","$relative/scripts" -Force | Out-Null
foreach ($i in $items) { Copy-Item -LiteralPath $i.Source -Destination "$relative/maps/$($names[$i.ID-1])" }
foreach ($i in $results) { Copy-Item -LiteralPath $i.Source -Destination "$relative/results/$($i.Name)" }
foreach ($f in $code) { Copy-Item (Join-Path $PSScriptRoot $f) "$relative/scripts/" }
Copy-Item (Join-Path $PSScriptRoot 'REGIONAL_CONVERGENCE.md') "$relative/README.md"
Copy-Item (Join-Path $PSScriptRoot 'RESEARCH_RESULTS.md') "$relative/PILOT_HAND_RESULTS.md"
Copy-Item (Join-Path $PSScriptRoot 'analysis_inputs.txt') "$relative/results/pilot_input_inventory.txt"
# Hash the available primary V5 and previous change inputs; no raw rasters copied.
$inputPaths = @(Get-ChildItem $v5 -File | Where-Object {$_.Extension -in '.tif','.gpkg'})
$inputPaths += @(Get-Item (Join-Path $d 'Penal_V2_V3_Stress_Test\20261207_221532\V2_V3_Watershed_Change.tif'),(Join-Path $d 'Penal_V3_V4_Stress_Test\20261207_222059\V3_V4_Watershed_Change.tif'))
$inputPaths | ForEach-Object { [pscustomobject]@{File=$_.Name; Run=$_.Directory.Name; Bytes=$_.Length; SHA256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash} } | Export-Csv "$relative/results/input_sha256.csv" -NoTypeInformation
$items | Sort-Object ID | ForEach-Object { [pscustomobject]@{Map=$_.ID; File=$names[$_.ID-1]; DPI=$_.DPI; SHA256=(Get-FileHash "$relative/maps/$($names[$_.ID-1])" -Algorithm SHA256).Hash} } | Export-Csv "$relative/results/map_manifest.csv" -NoTypeInformation
$gallery = @"
## Research Map Gallery

### Latest milestone: V5 regional numerical convergence

At the fixed upstream junction, Trial 09 delineates **402.4890 km2**. All 11 numerical acceptance tests passed for V4-V5; only one cell was added (0.000224% area variation, 99.999776% Jaccard agreement). The pilot catchments retained 100% spatial agreement. This is not physical validation of the entire South Oropouche watershed or its coastal outlet.

| Version | Regional contributing area (km2) |
|---|---:|
| V2 | 350.8704 |
| V3 | 398.0376 |
| V4 | 402.4881 |
| V5 | 402.4890 |

[Regional methods, results and limitations]($relative/README.md) | [V4-V5 numerical results]($relative/results/V4_V5_Comparison.json) | [Pilot HAND results]($relative/PILOT_HAND_RESULTS.md)

"@
foreach ($id in @(9,10,11,1,2,3,4,5,6,7,8)) {
    $title = $titles[$id-1]; $name = $names[$id-1]; $num = '{0:D2}' -f $id
    $gallery += "`r`n### Figure $num - $title`r`n`r`n"
    if ($id -eq 1) { $gallery += 'Historical pilot atlas (figures 01-08), based on earlier domains; not the final regional delineation.' + "`r`n`r`n" }
    $gallery += "![$title]($relative/maps/$name)`r`n`r`n"
}
$gallery += 'The downstream route still ends at a computational grid exit. Independent coastline, mapped channels, outlet and flood validation remain outstanding. HAND maps are terrain screening, not flood depths or probabilities.' + "`r`n`r`n"
# Match evaluator prevents accidental interpretation of replacement-string tokens.
$updated = [regex]::Replace($readme,$pattern,[System.Text.RegularExpressions.MatchEvaluator]{param($m) $gallery})
$updated = $updated.Replace('- [ ] Watershed sensitivity analysis','- [x] Fixed-junction computational domain sensitivity (V2-V5; physical validation pending)')
$updated | Set-Content README.md -Encoding UTF8
Add-Content CHANGELOG.md -Encoding UTF8 -Value @'

## 2026-12-07 - V5 fixed-junction convergence

- Preserved original pilot catchments and HAND numerical reproducibility results.
- Documented regional growth from 350.8704 to 402.4890 km2 and the 11/11 V4-V5 numerical acceptance results.
- Added 11-map gallery, source scripts, available diagnostic results and SHA-256 input manifests.
- Coastal outlet, independent physical watershed and flood validation remain outstanding.
'@
Write-Host "CHECKPOINT PREPARED: $relative" -ForegroundColor Green
Write-Host 'Review all maps and attribution. No raw GIS datasets copied, no commit or push performed.'
git status --short
