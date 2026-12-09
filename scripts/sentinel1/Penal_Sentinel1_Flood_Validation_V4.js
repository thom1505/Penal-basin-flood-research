
cd C:\Penal-basin-flood-research

$Code = Get-Clipboard -Raw

if ($Code -notmatch "END OF PENAL SENTINEL-1 VERSION 4") {
    throw "Incorrect clipboard content."
}

$Path = "scripts\sentinel1\Penal_Sentinel1_Flood_Validation_V4.js"

$Code | Set-Content $Path -Encoding UTF8

Get-Item $Path

git add -- $Path

git commit --only -m "Archive original Sentinel-1 V4 computational source" -- $Path

git push origin main

