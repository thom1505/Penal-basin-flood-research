from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

inventory_path = (
    ROOT / "data" / "flood_inventory"
    / "flood_events_2016_2026.csv"
)

source_path = (
    ROOT / "references"
    / "flood_event_source_register.csv"
)

output = ROOT / "data" / "processed"
tables = ROOT / "results" / "tables"

output.mkdir(parents=True, exist_ok=True)
tables.mkdir(parents=True, exist_ok=True)

# Load original datasets

events = pd.read_csv(
    inventory_path,
    dtype=str,
    keep_default_na=False
)

sources = pd.read_csv(
    source_path,
    dtype=str,
    keep_default_na=False
)

# Validate identifiers

assert events["event_id"].is_unique
assert sources["event_id"].is_unique

assert set(events["event_id"]) == set(sources["event_id"]), (
    "Inventory and source register identifiers do not match."
)

# Preserve the original source field

events = events.rename(
    columns={"source_url": "original_source_url"}
)

# Join the evidence register

merged = events.merge(
    sources,
    on="event_id",
    how="left",
    validate="one_to_one"
)

# Occurrence evidence does not establish rainfall accuracy

merged["rainfall_verification_status"] = "Pending"

merged["basin_membership_status"] = "Pending GIS verification"

merged.loc[
    merged["occurrence_status"] == "Geographic mismatch",
    "basin_membership_status"
] = "Excluded from local flood subset"

# Select source-supported local flooding

supported = merged[
    merged["occurrence_status"] == "Supported"
].copy()

# Select records suitable for preliminary daily rainfall matching

daily_candidates = supported[
    supported["date_precision"] == "day"
].copy()

# Export datasets

merged.to_csv(
    output / "flood_inventory_evidence_joined.csv",
    index=False
)

supported.to_csv(
    output / "source_supported_flood_events.csv",
    index=False
)

daily_candidates.to_csv(
    output / "daily_rainfall_matching_candidates.csv",
    index=False
)

summary = (
    merged.groupby("occurrence_status")
    .size()
    .rename("event_count")
    .reset_index()
)

summary.to_csv(
    tables / "source_verification_summary.csv",
    index=False
)

print("=" * 60)
print("PENAL BASIN SOURCE VERIFICATION")
print("=" * 60)

print("\nOccurrence evidence summary:")
print(summary.to_string(index=False))

print("\nTotal inventory records:", len(merged))

print(
    "Source-supported local events:",
    len(supported)
)

print(
    "Daily rainfall matching candidates:",
    len(daily_candidates)
)

print("\nExcluded or unresolved records:")

print(
    merged.loc[
        merged["occurrence_status"] != "Supported",
        [
            "event_id",
            "occurrence_status",
            "verification_notes"
        ]
    ].to_string(index=False)
)

print("\nIMPORTANT:")
print("Source support refers to reported flood occurrence.")
print("Rainfall measurements still require verification.")
print("Exact watershed membership requires GIS analysis.")
print("No statistical flood trend has been established.")

print("\nSource verification processing complete.")

