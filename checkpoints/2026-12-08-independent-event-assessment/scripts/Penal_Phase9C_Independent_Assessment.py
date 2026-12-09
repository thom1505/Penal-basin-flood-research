
# ============================================================
# PENAL BASIN FLOOD RESEARCH FRAMEWORK
# Author: Rheal Thomas
# Phase 9C - Independent Historical Event Assessment
# Development event: 27 November 2022
# Independent event: 16 November 2024
# Frozen terrain baseline: V6B00
# ============================================================

from pathlib import Path
from datetime import datetime
from osgeo import gdal, osr
import numpy as np
import hashlib
import csv
import json

gdal.UseExceptions()

# ============================================================
# 1. CONFIGURATION
# ============================================================

HOME = Path.home()
DOWNLOADS = HOME / "Downloads"

REPO = Path(r"C:\Penal-basin-flood-research")

BASE = (
    DOWNLOADS
    / "Penal_V6B_Channel_Sensitivity"
    / "20261208_095003_124059"
    / "V6B00"
)

HAND = (
    DOWNLOADS
    / "Penal_Regional_HAND"
    / "20261208_095707_426716"
)

TOLERANCE = (
    DOWNLOADS
    / "Penal_Negative_HAND_Tolerance"
    / "20261208_212944_974232"
)

EVENT_2024 = DOWNLOADS / "Penal_Phase9B_20241116"

EVENT_2022 = (
    REPO
    / "checkpoints"
    / "2026-12-08-sentinel1-hand-comparison"
    / "inputs"
)

HEIGHT = 2.0
NEGATIVE_TOLERANCE = 1.0

THRESHOLDS = [100, 500, 1000]

CRS = 32620

NATIVE_PIXEL_KM2 = 0.0009
SAT_PIXEL_KM2 = 0.0001

SAT_GRID = (
    658000.0, 10.0, 0.0,
    1137500.0, 0.0, -10.0
)

EXPECTED_SHAPE = (2350, 3750)

EXPECTED_BASIN_CELLS = 447210
EXPECTED_STRICT_CELLS = 78103
EXPECTED_PRIORITY_CELLS = 90247

EXPECTED_TOLERANCE_HASH = (
    "36026f62f54defa2d05ce14bb1b1ee1f41"
    "ffd3a112cd93ec5b4aada0918b5007"
)

STAMP = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

OUT = (
    DOWNLOADS
    / "Penal_Phase9C_Independent_Assessment"
    / STAMP
)

INPUTS = {}

print("=" * 65)
print("PENAL BASIN FLOOD RESEARCH")
print("PHASE 9C - INDEPENDENT EVENT ASSESSMENT")
print("=" * 65)

# ============================================================
# 2. UTILITY FUNCTIONS
# ============================================================

def require(condition, message):

    if not condition:
        raise RuntimeError(message)

    print("PASS:", message)


def locate(folder, filename):

    folder = Path(folder)

    direct = folder / filename

    if direct.is_file():
        return direct

    matches = list(folder.rglob(filename))

    if len(matches) != 1:
        raise RuntimeError(
            f"Expected one file: {filename}\n"
            f"Search folder: {folder}\n"
            f"Matches: {len(matches)}"
        )

    return matches[0]


def sha256(path):

    digest = hashlib.sha256()

    with open(path, "rb") as f:

        for block in iter(
            lambda: f.read(1024 * 1024), b""
        ):
            digest.update(block)

    return digest.hexdigest()


def register(path):

    path = Path(path)

    require(
        path.is_file(),
        f"Input exists: {path.name}"
    )

    INPUTS[str(path)] = sha256(path)

    return path


def count(mask):

    return int(np.count_nonzero(mask))


def area(pixels):

    return round(pixels * SAT_PIXEL_KM2, 8)


def ratio(numerator, denominator):

    if denominator == 0:
        return None

    return float(numerator / denominator)


def read_csv(path):

    with open(
        path, "r",
        encoding="utf-8-sig",
        newline=""
    ) as f:

        return list(csv.DictReader(f))


def write_csv(path, records):

    require(
        len(records) > 0,
        f"Records available: {path.name}"
    )

    with open(
        path, "w",
        encoding="utf-8",
        newline=""
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(records[0].keys())
        )

        writer.writeheader()
        writer.writerows(records)


def check_crs(ds, name):

    expected = osr.SpatialReference()
    expected.ImportFromEPSG(CRS)

    actual = osr.SpatialReference()
    actual.ImportFromWkt(ds.GetProjection())

    expected.SetAxisMappingStrategy(
        osr.OAMS_TRADITIONAL_GIS_ORDER
    )

    actual.SetAxisMappingStrategy(
        osr.OAMS_TRADITIONAL_GIS_ORDER
    )

    require(
        bool(actual.IsSame(expected)),
        f"{name}: EPSG:32620"
    )


def read_single(path):

    ds = gdal.Open(str(path))

    require(
        ds is not None,
        f"Raster readable: {path.name}"
    )

    require(
        ds.RasterCount == 1,
        f"Single band: {path.name}"
    )

    check_crs(ds, path.name)

    band = ds.GetRasterBand(1)

    values = band.ReadAsArray()

    gt = ds.GetGeoTransform()
    projection = ds.GetProjection()
    nodata = band.GetNoDataValue()

    ds = None

    return values, gt, projection, nodata


def same_grid(shape, gt, expected_shape, expected_gt):

    return (
        shape == expected_shape
        and np.allclose(
            gt, expected_gt,
            atol=1e-7, rtol=0
        )
    )


def write_raster(path, values, gt, projection):

    driver = gdal.GetDriverByName("GTiff")

    ds = driver.Create(
        str(path),
        values.shape[1],
        values.shape[0],
        1,
        gdal.GDT_Byte,
        options=[
            "COMPRESS=LZW",
            "TILED=YES"
        ]
    )

    ds.SetGeoTransform(gt)
    ds.SetProjection(projection)

    band = ds.GetRasterBand(1)

    band.SetNoDataValue(255)
    band.WriteArray(values)
    band.FlushCache()

    ds.FlushCache()
    ds = None

    print("CREATED:", path.name)


# ============================================================
# 3. LOAD FROZEN WATERSHED
# ============================================================

basin_path = register(
    locate(BASE, "Regional_Catchment.tif")
)

basin_raw, native_gt, projection, nd = (
    read_single(basin_path)
)

basin = basin_raw == 1

native_shape = basin.shape

require(
    native_shape == (1026, 1557),
    "Original native raster dimensions"
)

require(
    np.allclose(
        [native_gt[1], native_gt[2],
         native_gt[4], native_gt[5]],
        [30, 0, 0, -30]
    ),
    "Native 30 m grid"
)

require(
    count(basin) == EXPECTED_BASIN_CELLS,
    "Frozen watershed cell count: 447210"
)

print(
    "WATERSHED AREA KM2:",
    count(basin) * NATIVE_PIXEL_KM2
)

# ============================================================
# 4. LOAD ORIGINAL HAND RASTERS
# ============================================================

hand_arrays = []

for threshold in THRESHOLDS:

    path = register(
        locate(
            HAND,
            f"Regional_HAND_{threshold}_Raw.tif"
        )
    )

    values, gt, _, nodata = read_single(path)

    require(
        same_grid(
            values.shape, gt,
            native_shape, native_gt
        ),
        f"HAND {threshold}: native grid alignment"
    )

    require(
        np.all(np.isfinite(values[basin])),
        f"HAND {threshold}: finite watershed values"
    )

    if nodata is not None and np.isfinite(nodata):

        require(
            not np.any(values[basin] == nodata),
            f"HAND {threshold}: no missing basin values"
        )

    hand_arrays.append(values)

h100, h500, h1000 = hand_arrays

negative = basin & (
    (h100 < 0)
    | (h500 < 0)
    | (h1000 < 0)
)

nonnegative = basin & ~negative

require(
    count(negative) == 16760,
    "Original negative HAND union"
)

low100 = basin & (h100 >= 0) & (h100 <= HEIGHT)
low500 = basin & (h500 >= 0) & (h500 <= HEIGHT)
low1000 = basin & (h1000 >= 0) & (h1000 <= HEIGHT)

votes = (
    low100.astype(np.uint8)
    + low500.astype(np.uint8)
    + low1000.astype(np.uint8)
)

strict = nonnegative & (votes == 3)

require(
    count(strict) == EXPECTED_STRICT_CELLS,
    "Original strict consensus: 78103 cells"
)

# ============================================================
# 5. VERIFY FROZEN UNCERTAINTY FRAMEWORK
# ============================================================

tolerance_path = register(
    locate(
        TOLERANCE,
        "Negative_HAND_Tolerance_Classes.tif"
    )
)

require(
    sha256(tolerance_path) == EXPECTED_TOLERANCE_HASH,
    "Frozen tolerance raster SHA-256"
)

tolerance, gt, _, _ = read_single(tolerance_path)

require(
    same_grid(
        tolerance.shape, gt,
        native_shape, native_gt
    ),
    "Tolerance raster native grid alignment"
)

priority = basin & np.isin(
    tolerance, [1, 2, 3, 4, 5, 6]
)

require(
    np.array_equal(
        basin & (tolerance == 1),
        strict
    ),
    "Archived strict consensus reproduced"
)

negative_magnitude = np.maximum(
    np.maximum(-h100, -h500),
    -h1000
)

tolerated = negative & (
    negative_magnitude <= NEGATIVE_TOLERANCE
)

unresolved = negative & ~tolerated

reconstructed_priority = strict | tolerated

require(
    np.array_equal(
        reconstructed_priority,
        priority
    ),
    "Frozen 1 m tolerance rule reproduced"
)

require(
    count(priority) == EXPECTED_PRIORITY_CELLS,
    "Frozen priority area: 90247 cells"
)

require(
    count(tolerated) == 12144,
    "Added uncertainty cells: 12144"
)

require(
    count(unresolved) == 4616,
    "Remaining uncertainty cells: 4616"
)

print(
    "STRICT CONSENSUS KM2:",
    count(strict) * NATIVE_PIXEL_KM2
)

print(
    "PROPOSED PRIORITY AREA KM2:",
    count(priority) * NATIVE_PIXEL_KM2
)

print(
    "UNRESOLVED UNCERTAINTY KM2:",
    count(unresolved) * NATIVE_PIXEL_KM2
)

# ============================================================
# 6. REGISTER SEVEN FIXED SCREENING METHODS
# ============================================================

# Conventional HAND methods exclude their own
# negative HAND values.
#
# Consensus methods require nonnegative HAND
# at all three drainage thresholds.
#
# The proposed framework retains strict
# consensus and adds the frozen uncertainty
# tolerance class.

methods = {

    "HAND_100_2m": low100,

    "HAND_500_2m": low500,

    "HAND_1000_2m": low1000,

    "Any_Threshold_2m":
        nonnegative & (votes >= 1),

    "Majority_Threshold_2m":
        nonnegative & (votes >= 2),

    "Strict_Consensus_2m":
        strict,

    "Proposed_2m_Tolerance_1m":
        priority

}

method_areas = {
    name: count(mask) * NATIVE_PIXEL_KM2
    for name, mask in methods.items()
}

# ============================================================
# 7. EXACT GRID ALIGNMENT
# ============================================================

# Map each 10 m satellite pixel centre
# to its original 30 m terrain cell.
#
# No interpolation of categorical data.

xs = (
    SAT_GRID[0]
    + (np.arange(EXPECTED_SHAPE[1]) + 0.5)
    * 10
)

ys = (
    SAT_GRID[3]
    - (np.arange(EXPECTED_SHAPE[0]) + 0.5)
    * 10
)

native_cols = np.floor(
    (xs - native_gt[0]) / 30
).astype(np.int64)

native_rows = np.floor(
    (native_gt[3] - ys) / 30
).astype(np.int64)

valid_cols = (
    (native_cols >= 0)
    & (native_cols < native_shape[1])
)

valid_rows = (
    (native_rows >= 0)
    & (native_rows < native_shape[0])
)

col_idx = np.clip(
    native_cols, 0, native_shape[1] - 1
)

row_idx = np.clip(
    native_rows, 0, native_shape[0] - 1
)

inside_native = (
    valid_rows[:, None]
    & valid_cols[None, :]
)


def align(mask):

    return (
        mask[row_idx[:, None], col_idx[None, :]]
        & inside_native
    )


basin10 = align(basin)
negative10 = align(negative)
nonnegative10 = align(nonnegative)
strict10 = align(strict)
priority10 = align(priority)
tolerated10 = align(tolerated)
unresolved10 = align(unresolved)

require(
    count(basin10) == 4024890,
    "Exact watershed alignment: 4024890 pixels"
)

require(
    count(priority10) == 812223,
    "Exact frozen priority alignment"
)

require(
    count(strict10) == 702927,
    "Exact strict consensus alignment"
)

aligned_methods = {
    name: align(mask)
    for name, mask in methods.items()
}

# ============================================================
# 8. HISTORICAL EVENT INPUTS
# ============================================================

events = [

    {
        "name": "2022-11-27",
        "role": "development",
        "folder": EVENT_2022,

        "raster":
            "Penal_Sentinel1_Classification_V4.tif",

        "audit":
            "Penal_Computational_Audit_V4.csv",

        "sensitivity":
            "Penal_Threshold_Sensitivity_V4.csv",

        "expected_classes":
            [8233338, 524, 986, 1323],

        "expected_common": 8236171
    },

    {
        "name": "2024-11-16",
        "role": "independent",
        "folder": EVENT_2024,

        "raster":
            "Penal_Phase9B_Classification_20241116.tif",

        "audit":
            "Penal_Phase9B_Computational_Audit_20241116.csv",

        "sensitivity":
            "Penal_Phase9B_Threshold_Sensitivity_20241116.csv",

        "expected_classes":
            [8234876, 821, 375, 99],

        "expected_common": 8236171
    }

]

# ============================================================
# 9. SATELLITE RASTER INTEGRITY AUDIT
# ============================================================

def audit_event(event):

    raster_path = register(
        locate(
            event["folder"],
            event["raster"]
        )
    )

    audit_path = register(
        locate(
            event["folder"],
            event["audit"]
        )
    )

    sensitivity_path = register(
        locate(
            event["folder"],
            event["sensitivity"]
        )
    )

    ds = gdal.Open(str(raster_path))

    check_crs(ds, event["name"])

    require(
        (
            ds.RasterYSize,
            ds.RasterXSize
        ) == EXPECTED_SHAPE,
        f'{event["name"]}: correct raster dimensions'
    )

    require(
        ds.RasterCount == 9,
        f'{event["name"]}: nine export bands'
    )

    require(
        np.allclose(
            ds.GetGeoTransform(),
            SAT_GRID,
            atol=1e-7,
            rtol=0
        ),
        f'{event["name"]}: exact satellite grid'
    )

    for b in range(1, 10):

        band = ds.GetRasterBand(b)

        require(
            band.DataType == gdal.GDT_Byte,
            f'Band {b}: Byte'
        )

        require(
            band.GetNoDataValue() == 255,
            f'Band {b}: NoData 255'
        )

    data = ds.ReadAsArray()
    ds = None

    mf, ef, mv, ev, cv, ag, both, either, pw = data

    common = cv == 1

    errors = {

        "binary_values": count(
            (mv > 1)
            | (ev > 1)
            | (cv > 1)
            | (pw > 1)
        ),

        "common_validity": count(
            common != ((mv == 1) & (ev == 1))
        ),

        "morning_nodata": count(
            (mf != 255) != (mv == 1)
        ),

        "evening_nodata": count(
            (ef != 255) != (ev == 1)
        ),

        "morning_values": count(
            (mv == 1) & (mf > 1)
        ),

        "evening_values": count(
            (ev == 1) & (ef > 1)
        ),

        "agreement_nodata": count(
            (ag != 255) != common
        ),

        "agreement_reconstruction": count(
            common & (
                ag != (
                    mf.astype(np.int16)
                    + 2 * ef.astype(np.int16)
                )
            )
        ),

        "agreement_values": count(
            common & (ag > 3)
        ),

        "both_reconstruction": count(
            both != np.where(
                common, ag == 3, 255
            )
        ),

        "either_reconstruction": count(
            either != np.where(
                common, (ag > 0) & (ag <= 3), 255
            )
        ),

        "permanent_water_error": count(
            (pw == 1)
            & ((mv == 1) | (ev == 1))
        )

    }

    require(
        sum(errors.values()) == 0,
        f'{event["name"]}: zero raster integrity errors'
    )

    classes = [
        count(ag == n)
        for n in range(4)
    ]

    require(
        classes == event["expected_classes"],
        f'{event["name"]}: original class counts reproduced'
    )

    require(
        count(common) == event["expected_common"],
        f'{event["name"]}: common coverage reproduced'
    )

    require(
        sum(classes) == count(common),
        f'{event["name"]}: class partition reconciled'
    )

    audit_rows = read_csv(audit_path)

    require(
        len(audit_rows) == 1,
        "One computational audit record"
    )

    cloud_audit = audit_rows[0]

    audit_checks = {

        "total_pixels": 8812500,

        "common_pixels": count(common),

        "class0_pixels": classes[0],

        "class1_pixels": classes[1],

        "class2_pixels": classes[2],

        "class3_pixels": classes[3],

        "total_integrity_errors": 0,

        "residual_pixels": 0,

        "computational_audit_passed": 1

    }

    for field, expected in audit_checks.items():

        require(
            field in cloud_audit,
            f"Cloud audit field: {field}"
        )

        value = cloud_audit[field]

        if str(value).lower() == "true":
            value = 1

        require(
            float(value) == expected,
            f"Cloud audit reconciled: {field}"
        )

    sensitivity = read_csv(sensitivity_path)

    require(
        len(sensitivity) == 8,
        "Eight radar sensitivity records"
    )

    for orbit, flood in [(156, mf), (164, ef)]:

        records = [
            row for row in sensitivity
            if int(float(row["orbit"])) == orbit
        ]

        counts = {
            abs(float(row["threshold_db"])):
            int(float(row["candidate_pixels"]))
            for row in records
        }

        require(
            len(records) == 4
            and set(counts) == {2, 3, 4, 5},
            f"Orbit {orbit}: complete sensitivity records"
        )

        require(
            counts[2] >= counts[3]
            >= counts[4] >= counts[5],
            f"Orbit {orbit}: threshold monotonicity"
        )

        require(
            counts[3] == count(flood == 1),
            f"Orbit {orbit}: central threshold reconciled"
        )

        require(
            all(
                float(row["reference_dates"]) >= 4
                and float(row["event_vv_limit_db"]) == -15
                and float(row["smoothing_radius_m"]) == 30
                and float(row["scale_m"]) == 10
                for row in records
            ),
            f"Orbit {orbit}: reference and frozen settings"
        )

    return data, {
        "event": event["name"],
        "role": event["role"],
        "classes": classes,
        "common_pixels": count(common),
        "integrity_errors": errors,
        "cloud_audit_reconciled": True
    }


# ============================================================
# 10. EVALUATION METRICS
# ============================================================

def evaluate_method(
    event, domain_name, domain,
    method_name, screen,
    reference_name, reference
):

    screened = domain & screen

    candidates = domain & reference

    captured = screened & candidates

    total = count(domain)

    selected = count(screened)

    positives = count(candidates)

    hits = count(captured)

    missed = positives - hits

    inclusion = ratio(hits, positives)

    screening_fraction = ratio(selected, total)

    enrichment = None

    if inclusion is not None and screening_fraction:

        enrichment = (
            inclusion / screening_fraction
        )

    return {

        "event": event["name"],

        "event_role": event["role"],

        "domain": domain_name,

        "method": method_name,

        "radar_reference": reference_name,

        "domain_pixels": total,

        "domain_km2": area(total),

        "screened_pixels": selected,

        "screened_km2": area(selected),

        "screened_pct": (
            screening_fraction * 100
            if screening_fraction is not None
            else None
        ),

        "candidate_pixels": positives,

        "candidate_km2": area(positives),

        "captured_pixels": hits,

        "missed_pixels": missed,

        "candidate_inclusion_pct": (
            inclusion * 100
            if inclusion is not None
            else None
        ),

        "spatial_enrichment": enrichment,

        "candidate_density_proxy_pct": (
            100 * hits / selected
            if selected else None
        ),

        "candidate_iou_proxy": ratio(
            hits,
            selected + positives - hits
        ),

        "physical_validation_completed": False

    }


# ============================================================
# 11. PROCESS BOTH HISTORICAL EVENTS
# ============================================================

all_results = []
event_reports = []
uncertainty_results = []

agreement_outputs = {}

for event in events:

    print("\n" + "=" * 65)
    print("ASSESSING:", event["name"])
    print("=" * 65)

    data, audit = audit_event(event)

    mf, ef, mv, ev, cv, ag, both, either, pw = data

    whole_common = basin10 & (cv == 1)

    legacy_common = whole_common & nonnegative10

    references = {

        "morning": ag == 1,
        "evening": ag == 2,
        "both": ag == 3,
        "either": (ag >= 1) & (ag <= 3)

    }

    # Morning and evening references include
    # the shared dual-orbit detections.

    references["morning"] = (
        (ag == 1) | (ag == 3)
    )

    references["evening"] = (
        (ag == 2) | (ag == 3)
    )

    domains = {

        "whole_watershed_common":
            whole_common,

        "nonnegative_common":
            legacy_common

    }

    for domain_name, domain in domains.items():

        for method_name, screen in aligned_methods.items():

            for reference_name, reference in references.items():

                row = evaluate_method(
                    event,
                    domain_name,
                    domain,
                    method_name,
                    screen,
                    reference_name,
                    reference
                )

                all_results.append(row)

    # Track candidate distribution across
    # mutually exclusive uncertainty categories.

    zones = {

        "strict_consensus": strict10,

        "tolerated_negative": tolerated10,

        "unresolved_negative": unresolved10,

        "remaining_nonnegative":
            nonnegative10 & ~strict10

    }

    require(
        sum(count(zone & basin10) for zone in zones.values())
        == count(basin10),
        "Uncertainty zones reconcile watershed area"
    )

    for ref_name, reference in references.items():

        target = whole_common & reference

        total = count(target)

        zone_total = 0

        for zone_name, zone in zones.items():

            hits = count(target & zone)

            zone_total += hits

            uncertainty_results.append({

                "event": event["name"],

                "radar_reference": ref_name,

                "zone": zone_name,

                "zone_observed_km2":
                    area(count(zone & whole_common)),

                "candidate_pixels": hits,

                "candidate_share_pct":
                    100 * hits / total
                    if total else None

            })

        require(
            zone_total == total,
            f"Candidate zones reconciled: {ref_name}"
        )

    audit.update({

        "watershed_pixels": count(basin10),

        "watershed_common_pixels":
            count(whole_common),

        "watershed_common_coverage_pct":
            100 * count(whole_common) / count(basin10),

        "nonnegative_common_pixels":
            count(legacy_common),

        "watershed_candidate_counts": {
            name: count(ref & whole_common)
            for name, ref in references.items()
        }

    })

    event_reports.append(audit)

    agreement_outputs[event["name"]] = np.where(
        whole_common,
        ag,
        255
    ).astype(np.uint8)

    print("WATERSHED CANDIDATES:")
    print(
        json.dumps(
            audit["watershed_candidate_counts"],
            indent=2
        )
    )

    del data, mf, ef, mv, ev, cv, ag
    del both, either, pw

# ============================================================
# 12. VERIFY ORIGINAL DEVELOPMENT PERFORMANCE
# ============================================================

require(
    len(all_results) == 112,
    "112 comparison records generated"
)

def find_result(event, method, reference, domain):

    matches = [

        row for row in all_results

        if row["event"] == event

        and row["method"] == method

        and row["radar_reference"] == reference

        and row["domain"] == domain

    ]

    require(
        len(matches) == 1,
        f"Unique result: {event} {method} {reference}"
    )

    return matches[0]


primary_domain = "whole_watershed_common"

original_both = find_result(

    "2022-11-27",

    "Proposed_2m_Tolerance_1m",

    "both",

    primary_domain

)

original_either = find_result(

    "2022-11-27",

    "Proposed_2m_Tolerance_1m",

    "either",

    primary_domain

)

require(
    original_both["candidate_pixels"] == 1310
    and original_both["captured_pixels"] == 1310,
    "2022 dual-orbit benchmark reproduced"
)

require(
    original_either["candidate_pixels"] == 2588
    and original_either["captured_pixels"] == 2566,
    "2022 either-orbit benchmark reproduced"
)

require(
    original_both["screened_pixels"] == 812223,
    "2022 frozen priority footprint reproduced"
)

# ============================================================
# 13. INDEPENDENT PERFORMANCE SUMMARY
# ============================================================

comparison = []

for name in methods:

    for reference in ["both", "either"]:

        old = find_result(
            "2022-11-27",
            name,
            reference,
            primary_domain
        )

        new = find_result(
            "2024-11-16",
            name,
            reference,
            primary_domain
        )

        old_rate = old["candidate_inclusion_pct"]
        new_rate = new["candidate_inclusion_pct"]

        comparison.append({

            "method": name,

            "radar_reference": reference,

            "native_screening_km2":
                method_areas[name],

            "development_observed_screening_km2":
                old["screened_km2"],

            "independent_observed_screening_km2":
                new["screened_km2"],

            "development_candidates":
                old["candidate_pixels"],

            "independent_candidates":
                new["candidate_pixels"],

            "development_captured":
                old["captured_pixels"],

            "independent_captured":
                new["captured_pixels"],

            "development_inclusion_pct":
                old_rate,

            "independent_inclusion_pct":
                new_rate,

            "change_percentage_points":
                new_rate - old_rate
                if old_rate is not None
                and new_rate is not None
                else None,

            "development_enrichment":
                old["spatial_enrichment"],

            "independent_enrichment":
                new["spatial_enrichment"]

        })

# ============================================================
# 14. CREATE OUTPUT DIRECTORY
# ============================================================

OUT.mkdir(parents=True, exist_ok=False)

RESULTS = OUT / "results"
FIGURES = OUT / "figures"

RESULTS.mkdir()
FIGURES.mkdir()

write_csv(
    RESULTS / "Phase9C_All_Comparisons.csv",
    all_results
)

write_csv(
    RESULTS / "Phase9C_Event_Comparison.csv",
    comparison
)

write_csv(
    RESULTS / "Phase9C_Uncertainty_Distribution.csv",
    uncertainty_results
)

# ============================================================
# 15. CREATE RESEARCH RASTERS
# ============================================================

priority_classes = np.full(
    EXPECTED_SHAPE,
    255,
    dtype=np.uint8
)

priority_classes[basin10] = 0

priority_classes[strict10] = 1

priority_classes[tolerated10] = 2

priority_classes[unresolved10] = 3

write_raster(

    RESULTS / "Phase9C_Frozen_Priority_10m.tif",

    priority_classes,

    SAT_GRID,

    projection

)

for name, values in agreement_outputs.items():

    write_raster(

        RESULTS / (
            "Phase9C_Satellite_Agreement_"
            + name.replace("-", "")
            + ".tif"
        ),

        values,

        SAT_GRID,

        projection

    )

# ============================================================
# 16. CREATE RESEARCH FIGURES
# ============================================================

figure_error = None

try:

    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from matplotlib.patches import Patch

    names = list(methods.keys())

    labels = [

        "HAND 100",

        "HAND 500",

        "HAND 1000",

        "Any threshold",

        "Majority",

        "Strict consensus",

        "Proposed framework"

    ]

    # Figure 36: independent event performance

    fig = Figure(figsize=(12, 7))

    FigureCanvasAgg(fig)

    ax = fig.add_subplot(111)

    y = np.arange(len(names))

    for reference, offset in [
        ("both", -0.18),
        ("either", 0.18)
    ]:

        values = [

            next(
                row["independent_inclusion_pct"]

                for row in comparison

                if row["method"] == name

                and row["radar_reference"] == reference
            )

            for name in names

        ]

        numeric = [
            np.nan if value is None else value
            for value in values
        ]

        ax.barh(
            y + offset,
            numeric,
            height=0.32,
            label=reference
        )

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()

    ax.set_xlim(0, 105)

    ax.set_xlabel("Radar candidate inclusion (%)")

    ax.set_title(
        "Independent Event Screening Performance\n"
        "16 November 2024"
    )

    ax.grid(axis="x", alpha=0.2)
    ax.legend()
    fig.tight_layout()

    fig.savefig(
        FIGURES / "36_Independent_Event_Performance.png",
        dpi=220
    )

    # Figure 37: screening footprint versus inclusion

    fig = Figure(figsize=(11, 7))

    FigureCanvasAgg(fig)

    ax = fig.add_subplot(111)

    for row in comparison:

        if row["radar_reference"] != "either":
            continue

        x = row["independent_observed_screening_km2"]
        yval = row["independent_inclusion_pct"]

        if yval is None:
            continue

        ax.scatter(x, yval, s=55)

        ax.annotate(
            row["method"],
            (x, yval),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=8
        )

    ax.set_xlabel("Observed screening area (km2)")

    ax.set_ylabel("Either-orbit candidate inclusion (%)")

    ax.set_title(
        "Independent Event Screening Efficiency"
    )

    ax.set_ylim(0, 105)
    ax.grid(alpha=0.25)
    fig.tight_layout()

    fig.savefig(
        FIGURES / "37_Independent_Screening_Efficiency.png",
        dpi=220
    )

    # Figure 38: spatial assessment

    fig = Figure(figsize=(12, 9))

    FigureCanvasAgg(fig)

    ax = fig.add_subplot(111)

    cmap = ListedColormap([

        "#dddddd",

        "#2878b5",

        "#e7a43b",

        "#a34b9c"

    ])

    cmap.set_bad("#ffffff")

    norm = BoundaryNorm(
        [-0.5, 0.5, 1.5, 2.5, 3.5],
        cmap.N
    )

    mapped = np.ma.masked_equal(
        priority_classes,
        255
    )

    extent = [

        SAT_GRID[0],

        SAT_GRID[0] + EXPECTED_SHAPE[1] * 10,

        SAT_GRID[3] - EXPECTED_SHAPE[0] * 10,

        SAT_GRID[3]

    ]

    ax.imshow(
        mapped,
        cmap=cmap,
        norm=norm,
        extent=extent,
        interpolation="nearest"
    )

    agreement2024 = agreement_outputs["2024-11-16"]

    for code, color, label, size in [

        (1, "#282828", "Morning only", 5),

        (2, "#39c6cf", "Evening only", 5),

        (3, "#e32636", "Both observations", 12)

    ]:

        rr, cc = np.where(
            agreement2024 == code
        )

        ax.scatter(
            xs[cc],
            ys[rr],
            c=color,
            s=size,
            label=label,
            alpha=0.85
        )

    handles, labels_map = ax.get_legend_handles_labels()

    terrain_legend = [

        Patch(color="#dddddd", label="Remaining area"),

        Patch(color="#2878b5", label="Strict consensus"),

        Patch(color="#e7a43b", label="Tolerated uncertainty"),

        Patch(color="#a34b9c", label="Unresolved uncertainty")

    ]

    ax.legend(
        handles=terrain_legend + handles,
        loc="best",
        fontsize=8
    )

    ax.set_xlabel("UTM Zone 20N Easting (m)")

    ax.set_ylabel("UTM Zone 20N Northing (m)")

    ax.set_title(
        "Frozen Flood Investigation Framework\n"
        "Independent Sentinel-1 Event: 16 November 2024"
    )

    fig.tight_layout()

    fig.savefig(
        FIGURES / "38_Independent_Event_Spatial_Assessment.png",
        dpi=220
    )

    print("THREE RESEARCH FIGURES CREATED")

except Exception as exc:

    figure_error = str(exc)

    print("FIGURE GENERATION WARNING:", figure_error)

# ============================================================
# 17. RESEARCH REPORT AND PROVENANCE
# ============================================================

report = {

    "phase": "9C",

    "author": "Rheal Thomas",

    "terrain_baseline": "V6B00",

    "development_event": "2022-11-27",

    "independent_event": "2024-11-16",

    "hand_threshold_cells": THRESHOLDS,

    "hand_height_m": HEIGHT,

    "negative_hand_tolerance_m":
        NEGATIVE_TOLERANCE,

    "native_watershed_cells": count(basin),

    "native_watershed_km2":
        count(basin) * NATIVE_PIXEL_KM2,

    "strict_consensus_km2":
        count(strict) * NATIVE_PIXEL_KM2,

    "proposed_priority_km2":
        count(priority) * NATIVE_PIXEL_KM2,

    "remaining_uncertainty_km2":
        count(unresolved) * NATIVE_PIXEL_KM2,

    "method_native_areas_km2": method_areas,

    "comparison_records": len(all_results),

    "event_reports": event_reports,

    "primary_comparison": comparison,

    "development_benchmark_reproduced": True,

    "parameters_recalibrated": False,

    "physical_validation_completed": False,

    "figure_generation_error": figure_error,

    "limitations": [

        "Radar candidates are not ground-truth flood labels.",

        "Non-detection does not establish absence of flooding.",

        "Negative HAND classes represent terrain uncertainty.",

        "Satellite pixels within terrain cells are spatially dependent.",

        "The 2024 acquisition may not coincide with peak inundation.",

        "The independent experiment tests spatial screening transferability."

    ],

    "input_sha256": INPUTS

}

report["output_sha256"] = {

    str(path.relative_to(OUT)): sha256(path)

    for path in sorted(OUT.rglob("*"))

    if path.is_file()

}

report_path = (
    RESULTS / "Phase9C_Independent_Assessment_Report.json"
)

with open(
    report_path,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        report,
        f,
        indent=2,
        allow_nan=False
    )

# ============================================================
# 18. FINAL CONSOLE SUMMARY
# ============================================================

print("\n" + "=" * 65)
print("PHASE 9C - FINAL RESULTS")
print("=" * 65)

for row in comparison:

    if row["method"] == "Proposed_2m_Tolerance_1m":

        print(
            json.dumps(
                row,
                indent=2
            )
        )

print("\nALL HISTORICAL EVENT REPORTS:")

print(
    json.dumps(
        event_reports,
        indent=2
    )
)

print("\nINDEPENDENT METHOD COMPARISON:")

for row in comparison:

    print(
        row["method"],
        "|",
        row["radar_reference"],
        "| Area:",
        row["independent_observed_screening_km2"],
        "| Candidates:",
        row["independent_candidates"],
        "| Captured:",
        row["independent_captured"],
        "| Inclusion %:",
        row["independent_inclusion_pct"],
        "| Enrichment:",
        row["independent_enrichment"]
    )

print("=" * 65)
print("PHASE 9C COMPUTATIONAL ASSESSMENT COMPLETE")
print("2022 DEVELOPMENT BENCHMARK REPRODUCED")
print("2024 INDEPENDENT EVENT EVALUATED")
print("112 COMPARISON RECORDS")
print("NO TERRAIN RECALIBRATION")
print("PHYSICAL VALIDATION REMAINS OUTSTANDING")
print("=" * 65)

print("OUTPUT FOLDER:")
print(OUT)

# ============================================================
# END OF PHASE 9C
# ============================================================
