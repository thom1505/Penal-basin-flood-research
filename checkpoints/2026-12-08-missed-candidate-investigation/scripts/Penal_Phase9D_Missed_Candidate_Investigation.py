
# ============================================================
# PENAL BASIN FLOOD RESEARCH FRAMEWORK
# Author: Rheal Thomas
# Phase 9D - Spatial Error and Uncertainty Investigation
# Frozen terrain baseline: V6B00
# Development event: 27 November 2022
# Independent event: 16 November 2024
# No model recalibration
# ============================================================

from pathlib import Path
from datetime import datetime
from collections import deque
from osgeo import gdal, osr
import numpy as np
import hashlib
import csv
import json

gdal.UseExceptions()

# ============================================================
# 1. CONFIGURATION
# ============================================================

DOWNLOADS = Path.home() / "Downloads"

REPO = Path(r"C:\Penal-basin-flood-research")

CHECKPOINT = (
    REPO
    / "checkpoints"
    / "2026-12-08-independent-event-assessment"
)

RESULTS_9C = CHECKPOINT / "results"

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

STAMP = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

OUT = (
    DOWNLOADS
    / "Penal_Phase9D_Missed_Candidates"
    / STAMP
)

HEIGHT = 2.0
NEGATIVE_TOLERANCE = 1.0

THRESHOLDS = [100, 500, 1000]

SAT_GRID = (
    658000.0, 10.0, 0.0,
    1137500.0, 0.0, -10.0
)

SAT_SHAPE = (2350, 3750)

INPUT_HASHES = {}

print("=" * 65)
print("PENAL BASIN FLOOD RESEARCH")
print("PHASE 9D - MISSED CANDIDATE INVESTIGATION")
print("=" * 65)

# ============================================================
# 2. UTILITY FUNCTIONS
# ============================================================

def require(condition, message):

    if not condition:
        raise RuntimeError(message)

    print("PASS:", message)


def count(mask):

    return int(np.count_nonzero(mask))


def sha256(path):

    digest = hashlib.sha256()

    with open(path, "rb") as f:

        for block in iter(
            lambda: f.read(1024 * 1024), b""
        ):
            digest.update(block)

    return digest.hexdigest()


def register(path, expected_hash=None):

    path = Path(path)

    require(
        path.is_file(),
        f"Input exists: {path.name}"
    )

    digest = sha256(path)

    INPUT_HASHES[str(path)] = digest

    if expected_hash is not None:

        require(
            digest.lower() == expected_hash.lower(),
            f"Published SHA256: {path.name}"
        )

    return path


def read_raster(path):

    ds = gdal.Open(str(path))

    require(
        ds.RasterCount == 1,
        f"Single band: {path.name}"
    )

    expected = osr.SpatialReference()
    expected.ImportFromEPSG(32620)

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
        f"EPSG:32620: {path.name}"
    )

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


def write_csv(path, records):

    require(
        len(records) > 0,
        f"Records available: {path.name}"
    )

    with open(
        path, "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(records[0].keys())
        )

        writer.writeheader()
        writer.writerows(records)

    print("CREATED:", path.name)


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


def statistics(values):

    values = np.asarray(values, dtype=float)

    values = values[np.isfinite(values)]

    if values.size == 0:
        return None

    return {
        "count": int(values.size),
        "min": float(np.min(values)),
        "median": float(np.median(values)),
        "mean": float(np.mean(values)),
        "p95": float(np.percentile(values, 95)),
        "max": float(np.max(values))
    }


# ============================================================
# 3. LOAD PUBLISHED PHASE 9C REPORT
# ============================================================

report_path = register(
    RESULTS_9C
    / "Phase9C_Independent_Assessment_Report.json"
)

with open(report_path, encoding="utf-8-sig") as f:

    published = json.load(f)

require(
    published["comparison_records"] == 112,
    "Published Phase 9C experiment count"
)

require(
    published["parameters_recalibrated"] is False,
    "Published frozen model configuration"
)

require(
    published["development_benchmark_reproduced"] is True,
    "Published development benchmark"
)

def original_hash(filename):

    matches = [

        value

        for key, value
        in published["input_sha256"].items()

        if key.replace("\\", "/")
        .split("/")[-1] == filename

    ]

    if len(matches) != 1:

        raise RuntimeError(
            f"Published input hash unavailable: {filename}"
        )

    return matches[0]


def output_hash(filename):

    matches = [

        value

        for key, value
        in published["output_sha256"].items()

        if key.replace("\\", "/")
        .split("/")[-1] == filename

    ]

    if len(matches) != 1:

        raise RuntimeError(
            f"Published output hash unavailable: {filename}"
        )

    return matches[0]


# ============================================================
# 4. LOAD ORIGINAL TERRAIN
# ============================================================

basin_file = register(
    BASE / "Regional_Catchment.tif",
    original_hash("Regional_Catchment.tif")
)

raw_basin, native_gt, projection, _ = (
    read_raster(basin_file)
)

basin = raw_basin == 1

NR, NC = basin.shape

require(
    basin.shape == (1026, 1557),
    "Original terrain dimensions"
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
    count(basin) == 447210,
    "Original watershed cell count"
)

def native_raster(path, expected_hash=None):

    path = register(path, expected_hash)

    values, gt, _, nodata = read_raster(path)

    require(
        same_grid(
            values.shape,
            gt,
            basin.shape,
            native_gt
        ),
        f"Native grid alignment: {path.name}"
    )

    require(
        np.all(np.isfinite(values[basin])),
        f"Finite watershed values: {path.name}"
    )

    if nodata is not None and np.isfinite(nodata):

        require(
            not np.any(values[basin] == nodata),
            f"No missing watershed values: {path.name}"
        )

    return values


terrain = native_raster(
    BASE / "Terrain.tif"
)

accumulation = native_raster(
    BASE / "Accumulation.tif"
)

hand = {}

for threshold in THRESHOLDS:

    filename = f"Regional_HAND_{threshold}_Raw.tif"

    hand[threshold] = native_raster(
        HAND / filename,
        original_hash(filename)
    )

h100 = hand[100]
h500 = hand[500]
h1000 = hand[1000]

negative = basin & (
    (h100 < 0)
    | (h500 < 0)
    | (h1000 < 0)
)

nonnegative = basin & ~negative

votes = (

    ((h100 >= 0) & (h100 <= HEIGHT))
    .astype(np.uint8)

    + ((h500 >= 0) & (h500 <= HEIGHT))
    .astype(np.uint8)

    + ((h1000 >= 0) & (h1000 <= HEIGHT))
    .astype(np.uint8)

)

strict = nonnegative & (votes == 3)

max_negative = np.maximum.reduce([
    -h100, -h500, -h1000
])

tolerated = negative & (
    max_negative <= NEGATIVE_TOLERANCE
)

unresolved = negative & ~tolerated

priority = strict | tolerated

require(
    count(strict) == 78103,
    "Original strict consensus"
)

require(
    count(tolerated) == 12144,
    "Original tolerated uncertainty"
)

require(
    count(unresolved) == 4616,
    "Original unresolved uncertainty"
)

require(
    count(priority) == 90247,
    "Frozen priority footprint"
)

tolerance_classes = native_raster(
    TOLERANCE / "Negative_HAND_Tolerance_Classes.tif",
    original_hash("Negative_HAND_Tolerance_Classes.tif")
)

require(
    np.array_equal(
        priority,
        basin & np.isin(
            tolerance_classes,
            [1, 2, 3, 4, 5, 6]
        )
    ),
    "Archived tolerance raster reproduced"
)

# ============================================================
# 5. LOAD PUBLISHED SATELLITE OUTPUTS
# ============================================================

def published_raster(filename):

    path = register(
        RESULTS_9C / filename,
        output_hash(filename)
    )

    values, gt, _, _ = read_raster(path)

    require(
        same_grid(
            values.shape,
            gt,
            SAT_SHAPE,
            SAT_GRID
        ),
        f"Exact satellite grid: {filename}"
    )

    return values


priority10 = published_raster(
    "Phase9C_Frozen_Priority_10m.tif"
)

agreement22 = published_raster(
    "Phase9C_Satellite_Agreement_20221127.tif"
)

agreement24 = published_raster(
    "Phase9C_Satellite_Agreement_20241116.tif"
)

xs = SAT_GRID[0] + (
    np.arange(SAT_SHAPE[1]) + 0.5
) * 10

ys = SAT_GRID[3] - (
    np.arange(SAT_SHAPE[0]) + 0.5
) * 10

native_cols = np.floor(
    (xs - native_gt[0]) / 30
).astype(np.int64)

native_rows = np.floor(
    (native_gt[3] - ys) / 30
).astype(np.int64)

inside = (

    (native_rows[:, None] >= 0)

    & (native_rows[:, None] < NR)

    & (native_cols[None, :] >= 0)

    & (native_cols[None, :] < NC)

)

ri = np.clip(native_rows, 0, NR - 1)
ci = np.clip(native_cols, 0, NC - 1)

def align(mask):

    return (
        mask[ri[:, None], ci[None, :]]
        & inside
    )


basin10 = align(basin)

screen10 = align(priority)

require(
    count(basin10) == 4024890,
    "Exact watershed alignment"
)

require(
    count(screen10) == 812223,
    "Exact priority alignment"
)

require(
    np.array_equal(
        screen10,
        np.isin(priority10, [1, 2])
    ),
    "Published priority raster reproduced"
)

require(
    np.array_equal(
        basin10,
        priority10 != 255
    ),
    "Published watershed boundary reproduced"
)

require(
    np.array_equal(
        align(strict),
        priority10 == 1
    )
    and np.array_equal(
        align(tolerated),
        priority10 == 2
    )
    and np.array_equal(
        align(unresolved),
        priority10 == 3
    ),
    "All published uncertainty zones reproduced"
)

# ============================================================
# 6. BUILD HISTORICAL EVENT MASKS
# ============================================================

events = {}

for year, agreement, expected, expected_missed in [

    (2022, agreement22, 2588, 22),

    (2024, agreement24, 208, 19)

]:

    observed = basin10 & (agreement <= 3)

    candidate = observed & (
        (agreement >= 1)
        & (agreement <= 3)
    )

    captured = candidate & screen10

    missed = candidate & ~screen10

    require(
        count(candidate) == expected,
        f"{year}: published candidate count"
    )

    require(
        count(missed) == expected_missed,
        f"{year}: published missed count"
    )

    require(
        count(captured) + count(missed)
        == count(candidate),
        f"{year}: captured/missed partition"
    )

    require(
        np.array_equal(observed, basin10),
        f"{year}: complete common watershed coverage"
    )

    events[year] = {
        "agreement": agreement,
        "observed": observed,
        "candidate": candidate,
        "captured": captured,
        "missed": missed
    }

require(
    np.all(
        agreement24[events[2024]["missed"]] == 2
    ),
    "All 2024 missed candidates are evening-only"
)

require(
    np.all(
        priority10[events[2024]["missed"]] == 0
    ),
    "All 2024 missed candidates are nonnegative"
)

# ============================================================
# 7. NATIVE TERRAIN-CELL AGGREGATION
# ============================================================

def native_ids(mask):

    rows, cols = np.where(mask)

    return (
        native_rows[rows] * NC
        + native_cols[cols]
    )


def cell_counts(mask):

    return np.bincount(
        native_ids(mask),
        minlength=NR * NC
    )


native_candidate_counts = {}
native_missed_counts = {}

for year, event in events.items():

    native_candidate_counts[year] = (
        cell_counts(event["candidate"])
    )

    native_missed_counts[year] = (
        cell_counts(event["missed"])
    )

    require(
        int(native_candidate_counts[year].sum())
        == count(event["candidate"]),
        f"{year}: native candidate aggregation"
    )

    require(
        int(native_missed_counts[year].sum())
        == count(event["missed"]),
        f"{year}: native missed aggregation"
    )

# ============================================================
# 8. SPATIAL CONNECTED COMPONENTS
# ============================================================

# Eight-neighbour connectivity.
# Adjacent and diagonally adjacent cells
# belong to the same spatial component.

def components(points):

    points = set(
        (int(r), int(c))
        for r, c in points
    )

    groups = []
    labels = {}

    while points:

        first = min(points)

        points.remove(first)

        queue = deque([first])

        group = []

        while queue:

            r, c = queue.popleft()

            group.append((r, c))

            for dr in [-1, 0, 1]:

                for dc in [-1, 0, 1]:

                    if dr == 0 and dc == 0:
                        continue

                    neighbour = (
                        r + dr,
                        c + dc
                    )

                    if neighbour in points:

                        points.remove(neighbour)

                        queue.append(neighbour)

        groups.append(sorted(group))

    groups.sort(
        key=lambda group: (
            -len(group),
            group[0]
        )
    )

    for group_id, group in enumerate(groups, 1):

        for point in group:

            labels[point] = group_id

    return groups, labels


candidate_components = {}
missed_components = {}
native_missed_components = {}

candidate_labels = {}
missed_labels = {}
native_missed_labels = {}

for year, event in events.items():

    groups, labels = components(
        zip(*np.where(event["candidate"]))
    )

    candidate_components[year] = groups
    candidate_labels[year] = labels

    groups, labels = components(
        zip(*np.where(event["missed"]))
    )

    missed_components[year] = groups
    missed_labels[year] = labels

    occupied = np.flatnonzero(
        native_missed_counts[year] > 0
    )

    groups, labels = components(
        zip(occupied // NC, occupied % NC)
    )

    native_missed_components[year] = groups
    native_missed_labels[year] = labels

    require(
        sum(map(len, missed_components[year]))
        == count(event["missed"]),
        f"{year}: missed clusters reconcile"
    )

# ============================================================
# 9. DISTANCE TO FROZEN PRIORITY AREA
# ============================================================

# Exact planar distance from each radar pixel
# centre to the nearest native 30 m priority cell
# rectangle.
#
# Also retain distance to the nearest cell centre.
# These are geometric distances, not flow distances.

pr, pc = np.where(priority)

priority_x = native_gt[0] + (pc + 0.5) * 30

priority_y = native_gt[3] - (pr + 0.5) * 30

def distance_to_priority(x, y):

    dx = np.abs(priority_x - x)
    dy = np.abs(priority_y - y)

    centre_distance = np.hypot(dx, dy)

    edge_distance = np.hypot(
        np.maximum(dx - 15, 0),
        np.maximum(dy - 15, 0)
    )

    nearest = int(np.argmin(edge_distance))

    return {

        "distance_to_priority_footprint_m":
            float(edge_distance[nearest]),

        "distance_to_nearest_priority_centre_m":
            float(np.min(centre_distance)),

        "nearest_priority_native_row":
            int(pr[nearest]),

        "nearest_priority_native_col":
            int(pc[nearest])

    }


candidate_coordinates = {}

for year, event in events.items():

    rr, cc = np.where(event["candidate"])

    candidate_coordinates[year] = (
        xs[cc],
        ys[rr]
    )


def distance_to_other_event(x, y, other_year):

    xx, yy = candidate_coordinates[other_year]

    return float(
        np.min(
            np.hypot(xx - x, yy - y)
        )
    )


# ============================================================
# 10. DRAINAGE REFERENCE INFORMATION
# ============================================================

# Original HAND downstream reference IDs.
# Distances calculated here are straight-line
# distances to the assigned reference cell.

reference_ids = {}

for threshold in THRESHOLDS:

    filename = (
        f"Regional_HAND_{threshold}_ReferenceID.tif"
    )

    reference_ids[threshold] = native_raster(
        HAND / filename
    )

    values = reference_ids[threshold][basin]

    require(
        np.all(values == np.floor(values))
        and np.all(values >= 0)
        and np.all(values < NR * NC),
        f"HAND {threshold}: valid reference IDs"
    )

    ids = values.astype(np.int64)

    require(
        np.all(basin.ravel()[ids]),
        f"HAND {threshold}: references in watershed"
    )


def reference_distance(r, c, threshold):

    ref_id = int(
        reference_ids[threshold][r, c]
    )

    dr, dc = divmod(ref_id, NC)

    return float(
        np.hypot(
            (dr - r) * 30,
            (dc - c) * 30
        )
    )


# ============================================================
# 11. INVESTIGATE INDIVIDUAL MISSED PIXELS
# ============================================================

pixel_records = []
cell_records = []
cluster_records = []

for year, event in events.items():

    other_year = 2024 if year == 2022 else 2022

    rr, cc = np.where(event["missed"])

    for r, c in zip(rr, cc):

        nr = int(native_rows[r])
        nc = int(native_cols[c])

        cell_id = nr * NC + nc

        x = float(xs[c])
        y = float(ys[r])

        heights = [

            float(hand[t][nr, nc])

            for t in THRESHOLDS

        ]

        rec = {

            "event": year,

            "satellite_row": int(r),

            "satellite_col": int(c),

            "easting_m": x,

            "northing_m": y,

            "native_row": nr,

            "native_col": nc,

            "native_cell_id": cell_id,

            "agreement_code":
                int(event["agreement"][r, c]),

            "candidate_cluster_id":
                candidate_labels[year][(int(r), int(c))],

            "missed_cluster_id":
                missed_labels[year][(int(r), int(c))],

            "native_missed_cluster_id":
                native_missed_labels[year][(nr, nc)],

            "terrain_elevation_m":
                float(terrain[nr, nc]),

            "flow_accumulation_raw":
                float(accumulation[nr, nc]),

            "hand_100_m": heights[0],

            "hand_500_m": heights[1],

            "hand_1000_m": heights[2],

            "minimum_hand_m": min(heights),

            "maximum_hand_m": max(heights),

            "hand_votes_at_2m":
                int(votes[nr, nc]),

            "negative_hand":
                bool(negative[nr, nc]),

            "unresolved_negative":
                bool(unresolved[nr, nc]),

            "threshold_exceedance_m":
                max(0.0, max(heights) - HEIGHT),

            "reference_distance_100_m":
                reference_distance(nr, nc, 100),

            "reference_distance_500_m":
                reference_distance(nr, nc, 500),

            "reference_distance_1000_m":
                reference_distance(nr, nc, 1000),

            "missed_pixels_in_native_cell":
                int(native_missed_counts[year][cell_id]),

            "other_event_exact_pixel_candidate":
                bool(events[other_year]["candidate"][r, c]),

            "other_event_same_native_cell_candidate":
                bool(
                    native_candidate_counts[other_year][cell_id]
                    > 0
                ),

            "distance_to_other_event_candidate_m":
                distance_to_other_event(x, y, other_year)

        }

        rec.update(
            distance_to_priority(x, y)
        )

        pixel_records.append(rec)

    # Aggregate missed pixels by native cell

    occupied = np.flatnonzero(
        native_missed_counts[year] > 0
    )

    for cell_id in occupied:

        nr, nc = divmod(int(cell_id), NC)

        selected = [

            record for record in pixel_records

            if record["event"] == year

            and record["native_cell_id"] == cell_id

        ]

        cell_records.append({

            "event": year,

            "native_cell_id": int(cell_id),

            "native_row": nr,

            "native_col": nc,

            "native_cluster_id":
                native_missed_labels[year][(nr, nc)],

            "easting_m":
                float(native_gt[0] + (nc + 0.5) * 30),

            "northing_m":
                float(native_gt[3] - (nr + 0.5) * 30),

            "missed_satellite_pixels":
                len(selected),

            "missed_candidate_area_m2":
                len(selected) * 100,

            "hand_100_m":
                float(h100[nr, nc]),

            "hand_500_m":
                float(h500[nr, nc]),

            "hand_1000_m":
                float(h1000[nr, nc]),

            "terrain_elevation_m":
                float(terrain[nr, nc]),

            "flow_accumulation_raw":
                float(accumulation[nr, nc]),

            "hand_votes_at_2m":
                int(votes[nr, nc]),

            "minimum_priority_distance_m":
                min(
                    item["distance_to_priority_footprint_m"]

                    for item in selected
                ),

            "other_event_native_candidates":
                int(
                    native_candidate_counts[other_year][cell_id]
                )

        })

    # Aggregate missed pixels by 10 m cluster

    for cluster_id, group in enumerate(
        missed_components[year], 1
    ):

        selected = [

            row for row in pixel_records

            if row["event"] == year

            and row["missed_cluster_id"] == cluster_id

        ]

        xx = [xs[c] for r, c in group]

        yy = [ys[r] for r, c in group]

        cluster_records.append({

            "event": year,

            "cluster_id": cluster_id,

            "missed_pixels": len(group),

            "candidate_area_m2":
                len(group) * 100,

            "distinct_native_cells":
                len(set(
                    row["native_cell_id"]

                    for row in selected
                )),

            "centroid_easting_m":
                float(np.mean(xx)),

            "centroid_northing_m":
                float(np.mean(yy)),

            "minimum_priority_distance_m":
                min(
                    row["distance_to_priority_footprint_m"]

                    for row in selected
                ),

            "maximum_priority_distance_m":
                max(
                    row["distance_to_priority_footprint_m"]

                    for row in selected
                ),

            "other_event_exact_pixel_overlap":
                sum(
                    row["other_event_exact_pixel_candidate"]

                    for row in selected
                ),

            "other_event_native_cell_overlap_pixels":
                sum(
                    row["other_event_same_native_cell_candidate"]

                    for row in selected
                )

        })

require(
    len(pixel_records) == 41,
    "All 41 missed historical pixels inventoried"
)

# ============================================================
# 12. NATIVE RESOLUTION PERFORMANCE
# ============================================================

native_performance = []

for year, event in events.items():

    for reference in ["both", "either"]:

        if reference == "both":

            candidate = event["agreement"] == 3

        else:

            candidate = event["candidate"]

        occupied = cell_counts(candidate) > 0

        captured_cells = occupied & priority.ravel()

        total = count(occupied)

        hits = count(captured_cells)

        native_performance.append({

            "event": year,

            "reference": reference,

            "radar_candidate_pixels":
                count(candidate),

            "occupied_native_cells": total,

            "captured_native_cells": hits,

            "missed_native_cells":
                total - hits,

            "native_cell_inclusion_pct":
                100.0 * hits / total
                if total else None

        })

# ============================================================
# 13. CROSS-EVENT SPATIAL OVERLAP
# ============================================================

cand22 = events[2022]["candidate"]
cand24 = events[2024]["candidate"]

common10 = (
    events[2022]["observed"]
    & events[2024]["observed"]
)

intersection10 = (
    cand22 & cand24 & common10
)

union10 = (
    (cand22 | cand24) & common10
)

occupied22 = cell_counts(
    cand22 & common10
) > 0

occupied24 = cell_counts(
    cand24 & common10
) > 0

intersection30 = occupied22 & occupied24

union30 = occupied22 | occupied24

cross_event = {

    "exact_pixel_overlap":
        count(intersection10),

    "exact_pixel_union":
        count(union10),

    "exact_pixel_jaccard":
        count(intersection10) / count(union10),

    "native_cell_overlap":
        count(intersection30),

    "native_cell_union":
        count(union30),

    "native_cell_jaccard":
        count(intersection30) / count(union30),

    "independent_candidate_pixels_in_2022_locations_pct":
        100 * count(intersection10)
        / count(cand24 & common10),

    "independent_occupied_cells_in_2022_locations_pct":
        100 * count(intersection30)
        / count(occupied24),

    "missed_pixel_overlap":
        count(
            events[2022]["missed"]
            & events[2024]["missed"]
        )

}

# ============================================================
# 14. SUMMARIZE MISSED CANDIDATES
# ============================================================

summaries = []

for year, event in events.items():

    selected = [

        row for row in pixel_records

        if row["event"] == year

    ]

    cells = [

        row for row in cell_records

        if row["event"] == year

    ]

    require(
        sum(
            row["missed_satellite_pixels"]

            for row in cells
        ) == len(selected),
        f"{year}: missed native inventory reconciliation"
    )

    summary = {

        "event": year,

        "candidate_pixels":
            count(event["candidate"]),

        "captured_pixels":
            count(event["captured"]),

        "missed_pixels":
            len(selected),

        "missed_area_m2":
            len(selected) * 100,

        "distinct_missed_native_cells":
            len(cells),

        "all_candidate_clusters_10m":
            len(candidate_components[year]),

        "missed_clusters_10m":
            len(missed_components[year]),

        "missed_clusters_30m":
            len(native_missed_components[year]),

        "largest_missed_cluster_pixels":
            max(map(len, missed_components[year])),

        "morning_only_missed":
            sum(row["agreement_code"] == 1 for row in selected),

        "evening_only_missed":
            sum(row["agreement_code"] == 2 for row in selected),

        "dual_orbit_missed":
            sum(row["agreement_code"] == 3 for row in selected),

        "negative_hand_missed":
            sum(row["negative_hand"] for row in selected),

        "within_30m_of_priority":
            sum(
                row["distance_to_priority_footprint_m"] <= 30

                for row in selected
            ),

        "within_60m_of_priority":
            sum(
                row["distance_to_priority_footprint_m"] <= 60

                for row in selected
            ),

        "within_100m_of_priority":
            sum(
                row["distance_to_priority_footprint_m"] <= 100

                for row in selected
            ),

        "within_250m_of_priority":
            sum(
                row["distance_to_priority_footprint_m"] <= 250

                for row in selected
            ),

        "priority_distance_statistics_m":
            statistics([
                row["distance_to_priority_footprint_m"]
                for row in selected
            ]),

        "hand_100_statistics_m":
            statistics([
                row["hand_100_m"]
                for row in cells
            ]),

        "hand_500_statistics_m":
            statistics([
                row["hand_500_m"]
                for row in cells
            ]),

        "hand_1000_statistics_m":
            statistics([
                row["hand_1000_m"]
                for row in cells
            ]),

        "exact_pixel_overlap_with_other_event":
            sum(
                row["other_event_exact_pixel_candidate"]

                for row in selected
            ),

        "same_native_cell_overlap_with_other_event":
            sum(
                row["other_event_native_candidates"] > 0

                for row in cells
            )

    }

    summaries.append(summary)

# ============================================================
# 15. CREATE RESEARCH OUTPUTS
# ============================================================

OUT.mkdir(parents=True, exist_ok=False)

RESULTS = OUT / "results"
FIGURES = OUT / "figures"

RESULTS.mkdir()
FIGURES.mkdir()

write_csv(
    RESULTS / "Phase9D_Missed_Pixel_Inventory.csv",
    pixel_records
)

write_csv(
    RESULTS / "Phase9D_Native_Cell_Inventory.csv",
    cell_records
)

write_csv(
    RESULTS / "Phase9D_Spatial_Clusters.csv",
    cluster_records
)

write_csv(
    RESULTS / "Phase9D_Native_Cell_Performance.csv",
    native_performance
)

# Diagnostic classification:
# 0 = Observed, no radar candidate
# 1 = Captured radar candidate
# 2 = Missed radar candidate
# 255 = Outside evaluation domain

for year, event in events.items():

    diagnostic = np.full(
        SAT_SHAPE,
        255,
        dtype=np.uint8
    )

    diagnostic[event["observed"]] = 0

    diagnostic[event["captured"]] = 1

    diagnostic[event["missed"]] = 2

    path = RESULTS / (
        f"Phase9D_Candidate_Diagnostics_{year}.tif"
    )

    write_raster(
        path,
        diagnostic,
        SAT_GRID,
        projection
    )

    restored, gt, _, nodata = read_raster(path)

    require(
        np.array_equal(restored, diagnostic)
        and nodata == 255
        and same_grid(
            restored.shape, gt,
            SAT_SHAPE, SAT_GRID
        ),
        f"{year}: exported diagnostic raster verified"
    )

# ============================================================
# 16. RESEARCH FIGURES
# ============================================================

figure_error = None

try:

    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.colors import ListedColormap, BoundaryNorm

    # Figure 39: missed candidate distances

    fig = Figure(figsize=(11, 7))
    FigureCanvasAgg(fig)

    ax = fig.add_subplot(111)

    for year in [2022, 2024]:

        distances = sorted([

            row["distance_to_priority_footprint_m"]

            for row in pixel_records

            if row["event"] == year

        ])

        cumulative = (
            np.arange(1, len(distances) + 1)
            / len(distances)
            * 100
        )

        ax.step(
            distances,
            cumulative,
            where="post",
            label=str(year)
        )

    ax.set_xlabel(
        "Distance to frozen priority footprint (m)"
    )

    ax.set_ylabel(
        "Cumulative missed candidate pixels (%)"
    )

    ax.set_title(
        "Spatial Proximity of Missed Radar Candidates"
    )

    ax.grid(alpha=0.25)
    ax.legend()

    fig.tight_layout()

    fig.savefig(
        FIGURES / "39_Missed_Candidate_Distances.png",
        dpi=220
    )

    # Figure 40: native-cell inclusion

    fig = Figure(figsize=(10, 6))
    FigureCanvasAgg(fig)

    ax = fig.add_subplot(111)

    for index, row in enumerate(native_performance):

        label = (
            f'{row["event"]} - {row["reference"]}'
        )

        value = row["native_cell_inclusion_pct"]

        if value is None:
            continue

        ax.bar(index, value)

        ax.text(
            index,
            value + 1,
            f"{value:.2f}%",
            ha="center",
            fontsize=9
        )

    ax.set_xticks(range(len(native_performance)))

    ax.set_xticklabels([

        f'{row["event"]}\n{row["reference"]}'

        for row in native_performance

    ])

    ax.set_ylim(0, 108)

    ax.set_ylabel("Native-cell candidate inclusion (%)")

    ax.set_title(
        "Flood Screening at Native 30 m Terrain Resolution"
    )

    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        FIGURES / "40_Native_Cell_Performance.png",
        dpi=220
    )

    # Figure 41: missed candidate spatial distribution

    fig = Figure(figsize=(12, 9))
    FigureCanvasAgg(fig)

    ax = fig.add_subplot(111)

    cmap = ListedColormap([
        "#e3e3e3",
        "#327ab5",
        "#d5a04a",
        "#a34b9c"
    ])

    cmap.set_bad("#ffffff")

    norm = BoundaryNorm(
        [-0.5, 0.5, 1.5, 2.5, 3.5],
        cmap.N
    )

    extent = [

        SAT_GRID[0],

        SAT_GRID[0] + SAT_SHAPE[1] * 10,

        SAT_GRID[3] - SAT_SHAPE[0] * 10,

        SAT_GRID[3]

    ]

    ax.imshow(
        np.ma.masked_equal(priority10, 255),
        cmap=cmap,
        norm=norm,
        extent=extent,
        interpolation="nearest"
    )

    for year, marker, color in [

        (2022, "x", "#222222"),

        (2024, "o", "#d62728")

    ]:

        selected = [

            row for row in pixel_records

            if row["event"] == year

        ]

        ax.scatter(

            [row["easting_m"] for row in selected],

            [row["northing_m"] for row in selected],

            s=45,

            marker=marker,

            c=color,

            label=f"{year} missed candidates"

        )

    from matplotlib.patches import Patch

    handles, _ = ax.get_legend_handles_labels()

    terrain_legend = [

        Patch(color="#e3e3e3", label="Remaining area"),

        Patch(color="#327ab5", label="Strict consensus"),

        Patch(color="#d5a04a", label="Tolerated uncertainty"),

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
        "Missed Radar Candidates Across Historical Events"
    )

    fig.tight_layout()

    fig.savefig(
        FIGURES / "41_Missed_Candidate_Spatial_Distribution.png",
        dpi=220
    )

    print("THREE RESEARCH FIGURES CREATED")

except Exception as exc:

    figure_error = str(exc)

    print("FIGURE WARNING:", figure_error)

# ============================================================
# 17. FINAL RESEARCH REPORT
# ============================================================

report = {

    "phase": "9D",

    "author": "Rheal Thomas",

    "terrain_baseline": "V6B00",

    "watershed_km2": 402.489,

    "priority_km2": 81.2223,

    "hand_thresholds": THRESHOLDS,

    "hand_height_m": HEIGHT,

    "negative_tolerance_m": NEGATIVE_TOLERANCE,

    "model_recalibrated": False,

    "published_phase9c_reproduced": True,

    "physical_validation_completed": False,

    "event_summaries": summaries,

    "native_cell_performance": native_performance,

    "cross_event_spatial_overlap": cross_event,

    "figure_generation_error": figure_error,

    "limitations": [

        "Radar candidates are not confirmed flood observations.",

        "Spatial clusters use eight-neighbour connectivity.",

        "Nearby detections are not independent statistical samples.",

        "Priority distances are planar geometric distances.",

        "Drainage reference distances are straight-line distances, not flow-path lengths.",

        "HAND elevations originate from the retained terrain surface.",

        "Flow accumulation is retained in original raster units.",

        "Missed candidates require independent physical investigation.",

        "The frozen framework has not been modified."

    ],

    "input_sha256": INPUT_HASHES

}

report["output_sha256"] = {

    str(path.relative_to(OUT)): sha256(path)

    for path in sorted(OUT.rglob("*"))

    if path.is_file()

}

report_file = (
    RESULTS / "Phase9D_Missed_Candidate_Report.json"
)

with open(report_file, "w", encoding="utf-8") as f:

    json.dump(
        report,
        f,
        indent=2,
        allow_nan=False
    )

# ============================================================
# 18. FINAL CONSOLE OUTPUT
# ============================================================

print("\n" + "=" * 65)
print("PHASE 9D - MISSED CANDIDATE RESULTS")
print("=" * 65)

for summary in summaries:

    print(
        json.dumps(
            summary,
            indent=2
        )
    )

print("\nNATIVE TERRAIN CELL PERFORMANCE")

print(
    json.dumps(
        native_performance,
        indent=2
    )
)

print("\nCROSS-EVENT SPATIAL OVERLAP")

print(
    json.dumps(
        cross_event,
        indent=2
    )
)

print("\nINDEPENDENT EVENT MISSED CELLS")

for record in cell_records:

    if record["event"] == 2024:

        print(
            json.dumps(
                record,
                indent=2
            )
        )

print("=" * 65)
print("PHASE 9D COMPUTATIONAL INVESTIGATION COMPLETE")
print("41 HISTORICAL MISSED PIXELS INVENTORIED")
print("FROZEN PRIORITY AREA PRESERVED")
print("NATIVE CELL PERFORMANCE CALCULATED")
print("CROSS-EVENT OVERLAP CALCULATED")
print("NO MODEL RECALIBRATION")
print("PHYSICAL VALIDATION REMAINS OUTSTANDING")
print("=" * 65)

print("OUTPUT FOLDER:")
print(OUT)

print("REPORT:")
print(report_file)

# ============================================================
# END OF PENAL PHASE 9D
# ============================================================
