from pathlib import Path
from datetime import datetime
import csv
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# PENAL BASIN FLOOD RESEARCH
# Author: Rheal Thomas
# Stage 3: Historical Flood Inventory Analysis
# Version: 0.1.0
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data" / "flood_inventory" / "flood_events_2016_2026.csv"
FIGURES = ROOT / "results" / "figures"
TABLES = ROOT / "results" / "tables"

FIGURES.mkdir(parents=True, exist_ok=True)
TABLES.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# 1. LOAD AND VALIDATE CSV STRUCTURE
# ------------------------------------------------------------

with DATA.open(encoding="utf-8-sig", newline="") as f:
    reader = csv.reader(f)
    header = next(reader)

    for line_no, row in enumerate(reader, start=2):
        if len(row) != len(header):
            raise ValueError(
                f"Incorrect column count on line {line_no}"
            )

df = pd.read_csv(DATA, dtype=str, keep_default_na=False)

required = [
    "event_id",
    "start_date",
    "end_date",
    "date_precision",
    "weather_trigger",
    "rainfall_min_mm",
    "rainfall_max_mm",
    "duration_hours",
    "rainfall_coverage",
    "flood_locations",
    "reported_impact",
    "verification_status",
    "source_url"
]

missing_columns = set(required) - set(df.columns)

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

print("=" * 65)
print("PENAL BASIN FLOOD INVENTORY ANALYSIS")
print("=" * 65)

print(f"Total event records: {len(df)}")

# ------------------------------------------------------------
# 2. DATA QUALITY CHECKS
# ------------------------------------------------------------

issues = []

def add_issue(event_id, severity, message):
    issues.append({
        "event_id": event_id,
        "severity": severity,
        "issue": message
    })

duplicates = df[df["event_id"].duplicated(keep=False)]

for event_id in duplicates["event_id"]:
    add_issue(event_id, "ERROR", "Duplicate event identifier")

for _, row in df.iterrows():

    event_id = row["event_id"]

    if not event_id.strip():
        add_issue(event_id, "ERROR", "Missing event identifier")

    precision = row["date_precision"]

    try:
        if precision == "day":

            start = datetime.strptime(
                row["start_date"], "%Y-%m-%d"
            )

            if row["end_date"]:
                end = datetime.strptime(
                    row["end_date"], "%Y-%m-%d"
                )

                if end < start:
                    add_issue(
                        event_id, "ERROR",
                        "End date precedes start date"
                    )

        elif precision == "month":

            datetime.strptime(row["start_date"], "%Y-%m")

        else:
            add_issue(
                event_id, "ERROR",
                "Unsupported date precision"
            )

    except ValueError:
        add_issue(event_id, "ERROR", "Invalid event date")

    for column in [
        "rainfall_min_mm",
        "rainfall_max_mm",
        "duration_hours"
    ]:

        value = row[column].strip()

        if value:
            try:
                number = float(value)

                if not np.isfinite(number) or number < 0:
                    raise ValueError

                if column == "duration_hours" and number == 0:
                    raise ValueError

            except ValueError:
                add_issue(
                    event_id, "ERROR",
                    f"Invalid numerical value: {column}"
                )

    if not row["source_url"].strip():
        add_issue(
            event_id, "WARNING",
            "Original source URL missing"
        )

    if row["verification_status"].lower() != "verified":
        add_issue(
            event_id, "WARNING",
            "Event source not independently verified"
        )

    if (
        not row["rainfall_min_mm"]
        and not row["rainfall_max_mm"]
    ):
        add_issue(
            event_id, "WARNING",
            "Reported rainfall measurement unavailable"
        )

    if "local attribution pending" in row["flood_locations"].lower():
        add_issue(
            event_id, "WARNING",
            "Local flood attribution unresolved"
        )

audit = pd.DataFrame(
    issues,
    columns=["event_id", "severity", "issue"]
)

audit.to_csv(
    TABLES / "flood_inventory_quality_audit.csv",
    index=False
)

if (audit["severity"] == "ERROR").any():
    print(audit[audit["severity"] == "ERROR"])
    raise ValueError("Resolve data errors before analysis.")

print("Structural validation passed.")

# ------------------------------------------------------------
# 3. PREPARE RESEARCH VARIABLES
# ------------------------------------------------------------

df["year"] = df["start_date"].str[:4].astype(int)

df["rainfall_min_mm"] = pd.to_numeric(
    df["rainfall_min_mm"], errors="coerce"
)

df["rainfall_max_mm"] = pd.to_numeric(
    df["rainfall_max_mm"], errors="coerce"
)

df["duration_hours"] = pd.to_numeric(
    df["duration_hours"], errors="coerce"
)

df["rainfall_report_available"] = (
    df["rainfall_min_mm"].notna()
    | df["rainfall_max_mm"].notna()
)

df["exact_day_available"] = (
    df["date_precision"] == "day"
)

df["source_url_available"] = (
    df["source_url"].str.strip() != ""
)

print("\nDATA COMPLETENESS")
print("-" * 65)

print("Exact-day records:", df["exact_day_available"].sum())
print("Month-level records:", (df["date_precision"] == "month").sum())
print("Records with rainfall values:", df["rainfall_report_available"].sum())
print("Records without rainfall values:", (~df["rainfall_report_available"]).sum())
print("Records with source URLs:", df["source_url_available"].sum())

# ------------------------------------------------------------
# 4. ANNUAL INVENTORY RECORD COUNTS
# ------------------------------------------------------------

annual = (
    df.groupby("year")
    .size()
    .reindex(range(2016, 2027), fill_value=0)
    .rename("record_count")
    .reset_index()
)

annual.to_csv(
    TABLES / "annual_flood_inventory_counts.csv",
    index=False
)

print("\nANNUAL INVENTORY COUNTS")
print(annual.to_string(index=False))

plt.figure(figsize=(12, 6))

plt.bar(
    annual["year"],
    annual["record_count"],
    edgecolor="black"
)

plt.title("Preliminary Penal Basin Flood Inventory: 2016-2026")
plt.xlabel("Year")
plt.ylabel("Number of inventory records")
plt.xticks(annual["year"], rotation=45)
plt.grid(axis="y", alpha=0.25)

plt.figtext(
    0.5, 0.01,
    "Incomplete and unverified inventory; zero records do not imply zero floods.",
    ha="center",
    fontsize=9
)

plt.tight_layout(rect=[0, 0.05, 1, 1])

plt.savefig(
    FIGURES / "annual_flood_inventory.png",
    dpi=300
)

plt.close()

# ------------------------------------------------------------
# 5. REPORTED FLOOD LOCATIONS
# ------------------------------------------------------------

locations = (
    df[["event_id", "flood_locations"]]
    .assign(
        location=lambda x: x["flood_locations"].str.split(";")
    )
    .explode("location")
)

locations["location"] = locations["location"].str.strip()

locations = locations[
    ~locations["location"].str.lower().isin(
        ["", "unknown", "local attribution pending"]
    )
]

locations = locations.drop_duplicates(
    subset=["event_id", "location"]
)

hotspots = (
    locations.groupby("location")["event_id"]
    .nunique()
    .sort_values(ascending=False)
    .rename("event_mentions")
    .reset_index()
)

hotspots.to_csv(
    TABLES / "reported_flood_locations.csv",
    index=False
)

print("\nRECURRING REPORTED LOCATIONS")
print(hotspots.head(15).to_string(index=False))

top = hotspots.head(15).sort_values("event_mentions")

if not top.empty:

    plt.figure(figsize=(11, 8))

    plt.barh(
        top["location"],
        top["event_mentions"],
        edgecolor="black"
    )

    plt.xlabel("Number of event records mentioning location")
    plt.title("Frequently Reported Flood Locations")
    plt.grid(axis="x", alpha=0.25)
    plt.tight_layout()

    plt.savefig(
        FIGURES / "reported_flood_locations.png",
        dpi=300
    )

    plt.close()

# ------------------------------------------------------------
# 6. RAINFALL DATA COMPLETENESS
# ------------------------------------------------------------

available = int(df["rainfall_report_available"].sum())
unavailable = len(df) - available

plt.figure(figsize=(8, 6))

plt.bar(
    ["Reported values", "No reported values"],
    [available, unavailable],
    edgecolor="black"
)

plt.ylabel("Number of event records")
plt.title("Historical Rainfall Data Availability")
plt.tight_layout()

plt.savefig(
    FIGURES / "rainfall_data_availability.png",
    dpi=300
)

plt.close()

# ------------------------------------------------------------
# 7. EXPORT ANALYSIS-READY INVENTORY
# ------------------------------------------------------------

df.to_csv(
    ROOT / "data" / "processed" / "flood_inventory_processed.csv",
    index=False
)

# ------------------------------------------------------------
# 8. EXPORT RESEARCH SUMMARY
# ------------------------------------------------------------

summary = pd.DataFrame({
    "metric": [
        "Total event records",
        "Exact-day records",
        "Month-level records",
        "Records with reported rainfall",
        "Records without reported rainfall",
        "Records with source URLs",
        "Verified event records",
        "Structural errors",
        "Data quality warnings"
    ],
    "value": [
        len(df),
        df["exact_day_available"].sum(),
        (df["date_precision"] == "month").sum(),
        available,
        unavailable,
        df["source_url_available"].sum(),
        (df["verification_status"].str.lower() == "verified").sum(),
        (audit["severity"] == "ERROR").sum(),
        (audit["severity"] == "WARNING").sum()
    ]
})

summary.to_csv(
    TABLES / "flood_inventory_summary.csv",
    index=False
)

print("\nRESEARCH SUMMARY")
print(summary.to_string(index=False))

print("\nAnalysis complete.")
print(f"Figures saved to: {FIGURES}")
print(f"Tables saved to: {TABLES}")

print("\nRESEARCH LIMITATION:")
print("Inventory record counts are not verified flood frequencies.")
print("Reported rainfall is not necessarily basin-average rainfall.")
print("Location mentions are not geocoded flood observations.")
print("No causal or temporal trend conclusions are established.")

