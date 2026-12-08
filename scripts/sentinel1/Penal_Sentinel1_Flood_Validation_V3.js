cd C:\Penal-basin-flood-research

$Folder = ".\scripts\sentinel1"

New-Item -ItemType Directory -Path $Folder -Force | Out-Null

Get-Clipboard -Raw | Set-Content `
    "$Folder\Penal_Sentinel1_Flood_Validation_V3.js" `
    -Encoding UTF8

Get-Item "$Folder\Penal_Sentinel1_Flood_Validation_V3.js"

git add scripts/sentinel1/Penal_Sentinel1_Flood_Validation_V3.js

git commit -m "Add audited Sentinel-1 historical flood classification workflow"

git push origin main

git status
