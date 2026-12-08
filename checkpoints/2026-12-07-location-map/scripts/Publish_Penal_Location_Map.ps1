# Run after inspecting the locally exported QGIS location map.
# Prepares and stages no changes automatically; review and commit explicitly.
$ErrorActionPreference = 'Stop'
Set-Location 'C:\Penal-basin-flood-research'
if (-not (Test-Path '.git')) { throw 'Research repository not found.' }
$dirty = @(git status --porcelain -- README.md CHANGELOG.md)
if ($LASTEXITCODE -ne 0 -or $dirty.Count -gt 0) { throw 'Review and commit existing README/CHANGELOG edits before proceeding.' }
$root = Join-Path $HOME 'Downloads\Penal_Location_Map'
$run = Get-ChildItem -LiteralPath $root -Directory | Sort-Object Name -Descending | Where-Object {
    (Test-Path (Join-Path $_.FullName '00_Penal_Debe_Location_Map.png') -PathType Leaf) -and
    (Test-Path (Join-Path $_.FullName 'location_map_audit.json') -PathType Leaf)
} | Select-Object -First 1
if (-not $run) { throw 'Generate the location map in QGIS first.' }
$png = Join-Path $run.FullName '00_Penal_Debe_Location_Map.png'
$auditPath = Join-Path $run.FullName 'location_map_audit.json'
$audit = Get-Content $auditPath -Raw | ConvertFrom-Json
if ($audit.regional_cells -ne 447210 -or $audit.dpi -ne 300 -or $audit.source_v5_run -ne '20261207_223242_732889') { throw 'Unexpected map provenance.' }
$py = Join-Path $HOME 'Downloads\Penal_Location_Map.py'
if (-not (Test-Path $py -PathType Leaf)) { throw 'Downloaded Python script not found.' }
$relative = 'checkpoints/2026-12-07-location-map'
# Allow recovery of the partial checkpoint if it has not yet been published.
if (Test-Path $relative) { Write-Host 'Existing checkpoint detected; checking source files before resuming.' }
$readme = Get-Content README.md -Raw
$match = [regex]::Matches($readme,'(?m)^## Research Map Gallery[ \t]*\r?$')
if ($match.Count -ne 1) { throw 'Expected exactly one Research Map Gallery heading.' }
if ($readme.Contains('00_Penal_Debe_Location_Map.png')) { throw 'Map already listed.' }
New-Item -ItemType Directory -Force -Path "$relative/maps","$relative/scripts","$relative/results" | Out-Null
# Preserve any existing map, audit and Python code if identical to the source.
function Copy-VerifiedFile($source, $destination) {
    if (Test-Path -LiteralPath $destination) {
        $sourceHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
        $destinationHash = (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash
        if ($sourceHash -ne $destinationHash) {
            throw "Existing file differs from source: $destination"
        }
    } else {
        Copy-Item -LiteralPath $source -Destination $destination
    }
}
Copy-VerifiedFile $png "$relative/maps/00_Penal_Debe_Location_Map.png"
Copy-VerifiedFile $auditPath "$relative/results/location_map_audit.json"
Copy-VerifiedFile $py "$relative/scripts/Penal_Location_Map.py"
# Replace the faulty publication script with this corrected version.
Copy-Item -LiteralPath $PSCommandPath -Destination "$relative/scripts/Publish_Penal_Location_Map.ps1" -Force

# Collect hashes completely before opening the manifest for writing.
$manifest = Join-Path $relative 'results/sha256.csv'
$manifestFullPath = [System.IO.Path]::GetFullPath((Join-Path (Get-Location).Path $manifest))
$checkpointFullPath = (Resolve-Path -LiteralPath $relative).Path
$hashRows = @(Get-ChildItem -LiteralPath "$relative/maps","$relative/scripts","$relative/results" -File | Where-Object {
    $_.FullName -ne $manifestFullPath
} | ForEach-Object {
    [pscustomobject]@{
        File = $_.FullName.Substring($checkpointFullPath.Length + 1).Replace('\','/')
        Bytes = $_.Length
        SHA256 = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
    }
})
if ($hashRows.Count -lt 4) { throw 'Checkpoint files missing; manifest not written.' }
$hashRows | Export-Csv -LiteralPath $manifest -NoTypeInformation -Encoding UTF8
Write-Host "Manifest generated: $($hashRows.Count) files (manifest itself excluded)."
$section = @'

### Figure 00 - Study area location: Penal and Debe

The location map places the V5 fixed-junction contributing area (Trial 09, **402.4890 km2**) in southern Trinidad, with the Debe and Penal pilot catchments, mapped roads, settlements and rivers, and Copernicus 30 m surface elevation. The inset locates the pilot areas at a larger scale.

![Penal-Debe study area location](checkpoints/2026-12-07-location-map/maps/00_Penal_Debe_Location_Map.png)

[Map generation script](checkpoints/2026-12-07-location-map/scripts/Penal_Location_Map.py) | [Map audit](checkpoints/2026-12-07-location-map/results/location_map_audit.json)

Context: [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Existing context layers may have limited coverage beyond the original study extent. Numerical catchment boundaries and surface elevations do not establish the physical watershed outlet or flood extent.
'@
$index = $match[0].Index + $match[0].Length
# Insert after the heading, preserving all existing gallery entries.
$updated = $readme.Insert($index, "`r`n" + $section + "`r`n")
$updated | Set-Content README.md -Encoding UTF8
Add-Content CHANGELOG.md -Encoding UTF8 -Value @'

## 2026-12-07 - Study area location map

- Added Figure 00 ahead of the existing research atlas: Trial 09 and pilot catchments, topography, mapped roads, settlements, waterways and pilot locator inset.
- Preserved all existing figures and recorded map provenance and context-coverage limitations.
- Physical watershed, coastline and outlet validation remain outstanding.
'@
Write-Host "LOCATION MAP CHECKPOINT PREPARED: $relative" -ForegroundColor Green
Write-Host 'Review the map, attribution and README diff before staging or pushing.'
git status --short
