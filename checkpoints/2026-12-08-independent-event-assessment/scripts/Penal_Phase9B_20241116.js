// ============================================================
// INDEPENDENT HISTORICAL EVENT ASSESSMENT
// Author: Rheal Thomas
// Phase 9B
// Development event: 27 November 2022
// Independent test acquisition: 16 November 2024
// Derived from archived Version 4 algorithm.
// Radar classification parameters remain unchanged.
// Reference period anchored to flood episode onset.
// No physical validation is claimed.
// ============================================================


// ============================================================
// PENAL BASIN FLOOD RESEARCH FRAMEWORK
// Author: Rheal Thomas
// Phase 9B - Independent Event Assessment
// Historical flood event: 16 November 2024
//
// Standalone Sentinel-1 processing and export workflow
//
// Corrections:
// - Complete watershed bounding extent
// - Fixed 10 m projected grid
// - Explicit integer NoData encoding
// - Export-level computational verification
// - Orbit-specific radar change detection
// ============================================================

Map.clear();


// ============================================================
// 1. RESEARCH CONFIGURATION
// ============================================================

var CRS = 'EPSG:32620';

var SCALE = 10;

var GRID = [10, 0, 658000, 0, -10, 1137500];

var PIXEL_KM2 = 0.0001;

var SMOOTH_RADIUS = 30;

var MIN_REFERENCE_COUNT = 4;

var WATER_THRESHOLD = -15;

var FLOOD_THRESHOLD = 3;

var THRESHOLDS = [2, 3, 4, 5];

var PRE_START = '2024-08-17T04:00:00Z';

var PRE_END = '2024-11-09T04:00:00Z';

var EVENT_START = '2024-11-16T04:00:00Z';

var EVENT_END = '2024-11-17T04:00:00Z';

var EXPECTED_PIXELS = 8812500;

var DRIVE_FOLDER = 'Penal_Flood_Research';


// ============================================================
// 2. CORRECTED STUDY EXTENT
// ============================================================

// Bounds derived from the local V6B00 watershed audit.
// Additional margin included on all four sides.

var aoi = ee.Geometry.Rectangle(

    [658000, 1114000, 695500, 1137500],

    ee.Projection(CRS),

    false

);

Map.centerObject(aoi, 11);

print('========================================');

print('PENAL BASIN FLOOD RESEARCH');

print('PHASE 9B - INDEPENDENT EVENT ASSESSMENT');

print('EVENT: 16 NOVEMBER 2024');

print('========================================');

print('CRS:', CRS);

print('Resolution (m):', SCALE);

print('Expected raster width:', 3750);

print('Expected raster height:', 2350);

print('Expected total pixels:', EXPECTED_PIXELS);

print('Projected export area (km2):', 881.25);

print('Watershed bounding extent:', aoi);


// ============================================================
// 3. FIXED GRID FUNCTIONS
// ============================================================

function fixedGrid(image) {

    return ee.Image(image).reproject({

        crs: CRS,

        crsTransform: GRID

    });

}

function constant(value) {

    return fixedGrid(

        ee.Image.constant(value)

    ).toByte();

}

// Return fully defined binary values.
// Masked conditions retain the constant input value of zero.

function binary(condition) {

    return constant(0)

        .where(

            fixedGrid(condition).gt(0),

            1

        )

        .toByte();

}

function encode(condition, value) {

    return constant(255)

        .where(condition.eq(1), value)

        .toByte();

}

function sumPixels(image) {

    return ee.Image(image).reduceRegion({

        reducer: ee.Reducer.sum().unweighted(),

        geometry: aoi,

        crs: CRS,

        crsTransform: GRID,

        maxPixels: 1e10,

        tileScale: 4

    });

}

function km2(pixels) {

    return ee.Number(pixels)

        .multiply(PIXEL_KM2);

}


// ============================================================
// 4. SENTINEL-1 SATELLITE COLLECTION
// ============================================================

var s1 = ee.ImageCollection('COPERNICUS/S1_GRD')

    .filterBounds(aoi)

    .filter(ee.Filter.eq(

        'instrumentMode', 'IW'

    ))

    .filter(ee.Filter.eq(

        'resolution_meters', 10

    ))

    .filter(ee.Filter.eq(

        'platform_number', 'A'

    ))

    .filter(ee.Filter.listContains(

        'transmitterReceiverPolarisation', 'VV'

    ))

    .filter(ee.Filter.listContains(

        'transmitterReceiverPolarisation', 'VH'

    ));


// ============================================================
// 5. PERMANENT WATER SCREENING
// ============================================================

var waterOccurrence = ee.Image(

    'JRC/GSW1_4/GlobalSurfaceWater'

).select('occurrence');

var permanentWater = binary(

    waterOccurrence.gte(90)

).rename('permanent_water');

Map.addLayer(

    permanentWater.selfMask().clip(aoi),

    {palette: ['003399']},

    'Historical Permanent Water',

    false

);


// ============================================================
// 6. DAILY SATELLITE MOSAICS
// ============================================================

function dailyMosaics(collection) {

    collection = ee.ImageCollection(collection);

    var dates = collection

        .aggregate_array('system:time_start')

        .map(function(t) {

            return ee.Date(t).format('YYYY-MM-dd');

        })

        .distinct()

        .sort();

    var mosaics = dates.map(function(d) {

        var date = ee.Date(d);

        var mosaic = collection

            .filterDate(

                date,

                date.advance(1, 'day')

            )

            .sort('system:index')

            .select(['VV', 'VH'])

            .mosaic()

            .setDefaultProjection(CRS, GRID);

        return ee.Image(

            mosaic.set({

                'date': d,

                'system:time_start': date.millis()

            })

        );

    });

    return ee.ImageCollection.fromImages(mosaics);

}


// ============================================================
// 7. LINEAR POWER SPECKLE SMOOTHING
// ============================================================

function smoothRadar(image) {

    image = ee.Image(image);

    // Convert logarithmic dB values to linear power.

    var power = fixedGrid(

        image.select(['VV', 'VH'])

            .multiply(Math.LN10 / 10)

            .exp()

    );

    // Perform spatial smoothing in linear power.

    var filtered = power.focalMean({

        radius: SMOOTH_RADIUS,

        units: 'meters'

    });

    // Convert back to decibels.

    var smoothed = filtered

        .log10()

        .multiply(10)

        .rename(['VV', 'VH'])

        .updateMask(

            image.select('VV').mask()

        )

        .updateMask(

            image.select('VH').mask()

        );

    // Explicit Image casting avoids the Version 1 error.

    return ee.Image(

        smoothed.copyProperties(

            image,

            ['date', 'system:time_start']

        )

    );

}


// ============================================================
// 8. ORBIT-SPECIFIC SATELLITE PROCESSING
// ============================================================

function analyseOrbit(orbit, direction) {

    var collection = s1

        .filter(ee.Filter.eq(

            'relativeOrbitNumber_start', orbit

        ))

        .filter(ee.Filter.eq(

            'orbitProperties_pass', direction

        ));


    // --------------------------------------------------------
    // 8.1 Reference and event collections
    // --------------------------------------------------------

    var preCollection = collection.filterDate(

        PRE_START,

        PRE_END

    );

    var eventCollection = collection.filterDate(

        EVENT_START,

        EVENT_END

    );

    var pre = dailyMosaics(preCollection);

    var event = dailyMosaics(eventCollection);

    print('========================================');

    print('ORBIT:', orbit);

    print('Direction:', direction);

    print('Reference scene count:',

        preCollection.size());

    print('Reference date count:',

        pre.size());

    print('Reference dates:',

        pre.aggregate_array('date'));

    print('Event scene count:',

        eventCollection.size());

    print('Event dates:',

        event.aggregate_array('date'));

    print('Reference scene IDs:',

        preCollection.aggregate_array('system:index'));

    print('Event scene IDs:',

        eventCollection.aggregate_array('system:index'));


    // --------------------------------------------------------
    // 8.2 Reference median and event observation
    // --------------------------------------------------------

    var smoothedPre = pre.map(smoothRadar);

    var reference = fixedGrid(

        smoothedPre.median()

    );

    var observed = fixedGrid(

        smoothRadar(

            ee.Image(event.first())

        )

    );

    var countVV = fixedGrid(

        smoothedPre.select('VV').count()

    );

    var countVH = fixedGrid(

        smoothedPre.select('VH').count()

    );


    // --------------------------------------------------------
    // 8.3 Explicit binary validity assessment
    // --------------------------------------------------------

    var valid = binary(

        countVV.gte(MIN_REFERENCE_COUNT)

    )

    .and(

        binary(countVH.gte(MIN_REFERENCE_COUNT))

    )

    .and(

        binary(observed.select('VV').mask())

    )

    .and(

        binary(observed.select('VH').mask())

    )

    .and(

        binary(reference.select('VV').mask())

    )

    .and(

        binary(reference.select('VH').mask())

    )

    .and(

        permanentWater.not()

    )

    .toByte()

    .rename('valid');


    // --------------------------------------------------------
    // 8.4 Radar backscatter change detection
    // --------------------------------------------------------

    var changeVV = fixedGrid(

        observed.select('VV')

            .subtract(reference.select('VV'))

    ).rename('VV_change');

    var changeVH = fixedGrid(

        observed.select('VH')

            .subtract(reference.select('VH'))

    ).rename('VH_change');


    // --------------------------------------------------------
    // 8.5 Candidate flood classification
    // --------------------------------------------------------

    function classify(threshold) {

        return binary(

            changeVV.lte(-threshold)

            .and(

                observed.select('VV')

                    .lte(WATER_THRESHOLD)

            )

        )

        .and(valid)

        .toByte();

    }


    // --------------------------------------------------------
    // 8.6 Threshold sensitivity
    // --------------------------------------------------------

    var sensitivityBands = [

        valid.rename('eligible')

    ];

    THRESHOLDS.forEach(function(t) {

        sensitivityBands.push(

            classify(t).rename('threshold_' + t)

        );

    });

    var totals = sumPixels(

        ee.Image.cat(sensitivityBands)

    );

    var eligiblePixels = ee.Number(

        totals.get('eligible')

    );

    print(

        'Orbit ' + orbit + ' eligible pixels:',

        eligiblePixels

    );

    print(

        'Orbit ' + orbit + ' eligible area (km2):',

        km2(eligiblePixels)

    );

    var records = [];

    THRESHOLDS.forEach(function(t) {

        var pixels = ee.Number(

            totals.get('threshold_' + t)

        );

        var area = km2(pixels);

        print(

            'Orbit ' + orbit +

            ' candidate area at -' + t +

            ' dB (km2):',

            area

        );

        records.push(

            ee.Feature(null, {

                version: 'V4_20241116',

                orbit: orbit,

                direction: direction,

                threshold_db: -t,

                event_vv_limit_db: WATER_THRESHOLD,

                candidate_pixels: pixels,

                candidate_area_km2: area,

                eligible_pixels: eligiblePixels,

                eligible_area_km2: km2(eligiblePixels),

                reference_dates: pre.size(),

                reference_start: PRE_START,

                reference_end_exclusive: PRE_END,

                reference_date_list:

                    pre.aggregate_array('date').join(';'),

                reference_scene_ids:

                    preCollection

                    .aggregate_array('system:index')

                    .join(';'),

                event_scene_ids:

                    eventCollection

                    .aggregate_array('system:index')

                    .join(';'),

                event_date: EVENT_START,

                scale_m: SCALE,

                smoothing_radius_m: SMOOTH_RADIUS

            })

        );

    });


    // --------------------------------------------------------
    // 8.7 Threshold monotonicity
    // --------------------------------------------------------

    var t2 = ee.Number(

        totals.get('threshold_2')

    );

    var t3 = ee.Number(

        totals.get('threshold_3')

    );

    var t4 = ee.Number(

        totals.get('threshold_4')

    );

    var t5 = ee.Number(

        totals.get('threshold_5')

    );

    var monotonicity = t2.gte(t3)

        .multiply(t3.gte(t4))

        .multiply(t4.gte(t5));

    print(

        'Orbit ' + orbit + ' monotonicity PASS (1):',

        monotonicity

    );


    // --------------------------------------------------------
    // 8.8 Central classification
    // --------------------------------------------------------

    var flood = classify(FLOOD_THRESHOLD)

        .rename('candidate_flood');


    // --------------------------------------------------------
    // 8.9 Map visualization
    // --------------------------------------------------------

    Map.addLayer(

        reference.select('VV').clip(aoi),

        {min: -25, max: 0},

        'Orbit ' + orbit + ' Reference VV',

        false

    );

    Map.addLayer(

        observed.select('VV').clip(aoi),

        {min: -25, max: 0},

        'Orbit ' + orbit + ' Event VV',

        false

    );

    Map.addLayer(

        changeVV.updateMask(valid).clip(aoi),

        {

            min: -8,

            max: 8,

            palette: ['blue', 'white', 'red']

        },

        'Orbit ' + orbit + ' VV Change',

        false

    );

    Map.addLayer(

        changeVH.updateMask(valid).clip(aoi),

        {

            min: -8,

            max: 8,

            palette: ['blue', 'white', 'red']

        },

        'Orbit ' + orbit + ' VH Change',

        false

    );

    Map.addLayer(

        flood.selfMask().clip(aoi),

        {palette: ['0066ff']},

        'Orbit ' + orbit + ' Candidate Flood',

        false

    );


    // --------------------------------------------------------
    // 8.10 Return outputs
    // --------------------------------------------------------

    return {

        flood: flood,

        valid: valid,

        changeVV: changeVV,

        changeVH: changeVH,

        reference: reference,

        observed: observed,

        countVV: countVV,

        statistics: ee.FeatureCollection(records),

        monotonicity: monotonicity,

        referenceCount: pre.size(),

        eventCount: event.size()

    };

}


// ============================================================
// 9. EXECUTE MORNING AND EVENING ANALYSIS
// ============================================================

var morning = analyseOrbit(

    156,

    'DESCENDING'

);

var evening = analyseOrbit(

    164,

    'ASCENDING'

);


// ============================================================
// 10. RECONSTRUCT FULLY DEFINED VALIDITY
// ============================================================

var mValid = binary(morning.valid)

    .rename('morning_valid');

var eValid = binary(evening.valid)

    .rename('evening_valid');

var common = binary(

    mValid.and(eValid)

).rename('common_valid');

var mFlood = binary(morning.flood)

    .and(mValid)

    .toByte();

var eFlood = binary(evening.flood)

    .and(eValid)

    .toByte();


// ============================================================
// 11. EXPLICIT INTEGER CLASSIFICATION
// ============================================================

// Morning and evening:
// 0 = No candidate detected
// 1 = Candidate detected
// 255 = Invalid observation

var mOutput = encode(

    mValid,

    mFlood

).rename('morning_flood');

var eOutput = encode(

    eValid,

    eFlood

).rename('evening_flood');


// ============================================================
// 12. AGREEMENT CLASSIFICATION
// ============================================================

// 0 = Neither
// 1 = Morning only
// 2 = Evening only
// 3 = Both observations
// 255 = Outside common eligible coverage

var agreementValue = mFlood

    .add(eFlood.multiply(2))

    .toByte();

var agreement = encode(

    common,

    agreementValue

).rename('agreement');

var both = encode(

    common,

    agreementValue.eq(3)

).rename('both_observations');

var either = encode(

    common,

    agreementValue.gt(0)

).rename('either_observation');


// ============================================================
// 13. BUILD THE EXACT EXPORT IMAGE
// ============================================================

var exportImage = fixedGrid(

    ee.Image.cat([

        mOutput,

        eOutput,

        mValid,

        eValid,

        common,

        agreement,

        both,

        either,

        permanentWater

    ]).toByte()

);

print('EXPORT BAND NAMES:', exportImage.bandNames());


// ============================================================
// 14. AUDIT THE ACTUAL EXPORT IMAGE
// ============================================================

var expM = exportImage.select('morning_flood');

var expE = exportImage.select('evening_flood');

var expMV = exportImage.select('morning_valid');

var expEV = exportImage.select('evening_valid');

var expC = exportImage.select('common_valid');

var expA = exportImage.select('agreement');

var expB = exportImage.select('both_observations');

var expU = exportImage.select('either_observation');

var expW = exportImage.select('permanent_water');


// ------------------------------------------------------------
// 14.1 Mutually exclusive classes
// ------------------------------------------------------------

var class0 = expA.eq(0);

var class1 = expA.eq(1);

var class2 = expA.eq(2);

var class3 = expA.eq(3);


// ------------------------------------------------------------
// 14.2 Validity checks
// ------------------------------------------------------------

var validityError = expA.neq(255)

    .neq(expC)

    .rename('validity_error');

var commonError = expMV

    .and(expEV)

    .neq(expC)

    .rename('common_error');

var morningNoDataError = expM

    .neq(255)

    .neq(expMV)

    .rename('morning_nodata_error');

var eveningNoDataError = expE

    .neq(255)

    .neq(expEV)

    .rename('evening_nodata_error');


// ------------------------------------------------------------
// 14.3 Reconstruction check
// ------------------------------------------------------------

var reconstructionError = expM

    .toInt16()

    .add(expE.toInt16().multiply(2))

    .neq(expA)

    .and(expC)

    .rename('reconstruction_error');


// ------------------------------------------------------------
// 14.4 Partition check
// ------------------------------------------------------------

var partitionError = class0

    .add(class1)

    .add(class2)

    .add(class3)

    .neq(expC)

    .rename('partition_error');


// ------------------------------------------------------------
// 14.5 Intersection and union checks
// ------------------------------------------------------------

var bothExpected = encode(

    expC,

    expA.eq(3)

);

var eitherExpected = encode(

    expC,

    expA.gt(0).and(expA.lte(3))

);

var bothError = expB

    .neq(bothExpected)

    .rename('both_error');

var eitherError = expU

    .neq(eitherExpected)

    .rename('either_error');


// ------------------------------------------------------------
// 14.6 Valid value checks
// ------------------------------------------------------------

var morningValueError = expMV

    .and(expM.gt(1))

    .rename('morning_value_error');

var eveningValueError = expEV

    .and(expE.gt(1))

    .rename('evening_value_error');

var agreementValueError = expA

    .gt(3)

    .and(expA.neq(255))

    .rename('agreement_value_error');

var binaryValueError = expMV.gt(1)

    .or(expEV.gt(1))

    .or(expC.gt(1))

    .or(expW.gt(1))

    .rename('binary_value_error');

var waterError = expW

    .and(expMV.or(expEV))

    .rename('water_error');


// ============================================================
// 15. COMBINED AUDIT IMAGE
// ============================================================

var auditImage = ee.Image.cat([

    constant(1).rename('total_pixels'),

    expMV.rename('morning_valid_pixels'),

    expEV.rename('evening_valid_pixels'),

    expM.eq(1).rename('morning_candidate_pixels'),

    expE.eq(1).rename('evening_candidate_pixels'),

    expC.rename('common_pixels'),

    class0.rename('class0_pixels'),

    class1.rename('class1_pixels'),

    class2.rename('class2_pixels'),

    class3.rename('class3_pixels'),

    validityError,

    commonError,

    morningNoDataError,

    eveningNoDataError,

    reconstructionError,

    partitionError,

    bothError,

    eitherError,

    morningValueError,

    eveningValueError,

    agreementValueError,

    binaryValueError,

    waterError

]);

var audit = sumPixels(auditImage);

print('COMPLETE EXPORT AUDIT:', audit);


// ============================================================
// 16. RECONCILE ALL CLASSIFICATION PIXELS
// ============================================================

var totalPixels = ee.Number(

    audit.get('total_pixels')

);

var commonPixels = ee.Number(

    audit.get('common_pixels')

);

var n0 = ee.Number(audit.get('class0_pixels'));

var n1 = ee.Number(audit.get('class1_pixels'));

var n2 = ee.Number(audit.get('class2_pixels'));

var n3 = ee.Number(audit.get('class3_pixels'));

var classifiedPixels = n0

    .add(n1)

    .add(n2)

    .add(n3);

var residual = classifiedPixels

    .subtract(commonPixels);

var unionPixels = n1.add(n2).add(n3);

var jaccard = ee.Algorithms.If(

    unionPixels.gt(0),

    n3.divide(unionPixels.max(1)),

    null

);


// ============================================================
// 17. TOTAL INTEGRITY ERROR CALCULATION
// ============================================================

var errorNames = [

    'validity_error',

    'common_error',

    'morning_nodata_error',

    'evening_nodata_error',

    'reconstruction_error',

    'partition_error',

    'both_error',

    'either_error',

    'morning_value_error',

    'evening_value_error',

    'agreement_value_error',

    'binary_value_error',

    'water_error'

];

var totalErrors = ee.Number(0);

errorNames.forEach(function(name) {

    totalErrors = totalErrors.add(

        ee.Number(audit.get(name))

    );

});


// ============================================================
// 18. FINAL COMPUTATIONAL ACCEPTANCE
// ============================================================

var passed = totalErrors.eq(0)

    .multiply(residual.eq(0))

    .multiply(totalPixels.eq(EXPECTED_PIXELS))

    .multiply(commonPixels.gt(0))

    .multiply(morning.monotonicity)

    .multiply(evening.monotonicity)

    .multiply(

        morning.referenceCount.gte(MIN_REFERENCE_COUNT)

    )

    .multiply(

        evening.referenceCount.gte(MIN_REFERENCE_COUNT)

    )

    .multiply(morning.eventCount.eq(1))

    .multiply(evening.eventCount.eq(1));

print('========================================');

print('FINAL VERSION 4 COMPUTATIONAL AUDIT');

print('========================================');

print('Expected total pixels:', EXPECTED_PIXELS);

print('Actual total pixels:', totalPixels);

print('Common eligible pixels:', commonPixels);

print('Class 0 pixels:', n0);

print('Class 1 pixels:', n1);

print('Class 2 pixels:', n2);

print('Class 3 pixels:', n3);

print('Total classified pixels:', classifiedPixels);

print('Reconciliation residual pixels:', residual);

print('Total integrity errors:', totalErrors);

print('Partition mismatch pixels:',

    audit.get('partition_error'));

print(

    'FINAL V4 AUDIT:',

    ee.Algorithms.If(

        passed,

        'PASS',

        'FAIL'

    )

);

print('========================================');


// ============================================================
// 19. AREA STATISTICS
// ============================================================

print('COMMON COVERAGE AND CANDIDATE AREAS');

print('Common eligible area (km2):',

    km2(commonPixels));

print('Neither observation (km2):',

    km2(n0));

print('Morning only (km2):',

    km2(n1));

print('Evening only (km2):',

    km2(n2));

print('Both observations (km2):',

    km2(n3));

print('Either observation (km2):',

    km2(unionPixels));

print('Morning-evening Jaccard index:',

    jaccard);

print('Area reconciliation residual (km2):',

    km2(residual));


// ============================================================
// 20. FINAL RESEARCH MAPS
// ============================================================

Map.addLayer(

    common.selfMask().clip(aoi),

    {palette: ['008800']},

    'V4 Common Eligible Coverage',

    false

);

Map.addLayer(

    agreement.updateMask(

        agreement.gte(1)

        .and(agreement.lte(3))

    ).clip(aoi),

    {

        min: 1,

        max: 3,

        palette: [

            'ffa500',

            '00ffff',

            '0000ff'

        ]

    },

    'V4 Historical Flood Candidates',

    true

);

Map.addLayer(

    class3.selfMask().clip(aoi),

    {palette: ['0000ff']},

    'V4 Both Observations',

    false

);

Map.addLayer(

    class1.or(class2).or(class3)

        .selfMask().clip(aoi),

    {palette: ['00ccff']},

    'V4 Either Observation',

    false

);

Map.addLayer(

    ee.FeatureCollection([ee.Feature(aoi)])

        .style({

            color: 'ff0000',

            fillColor: '00000000',

            width: 2

        }),

    {},

    'V4 Corrected Export Extent',

    false

);


// ============================================================
// 21. MAP LEGEND
// ============================================================

var legend = ui.Panel({

    style: {

        position: 'bottom-left',

        padding: '8px 12px'

    }

});

legend.add(ui.Label({

    value: 'Penal Basin Flood Research',

    style: {

        fontWeight: 'bold',

        fontSize: '16px'

    }

}));

legend.add(ui.Label(

    'Sentinel-1A | 16 November 2024'

));

legend.add(ui.Label(

    'Phase 9B - Independent event candidates'

));

function legendRow(color, label) {

    var box = ui.Label({

        style: {

            backgroundColor: color,

            padding: '8px',

            margin: '0 6px 4px 0'

        }

    });

    return ui.Panel({

        widgets: [

            box,

            ui.Label(label)

        ],

        layout: ui.Panel.Layout.Flow('horizontal')

    });

}

legend.add(

    legendRow('#ffa500', 'Morning only')

);

legend.add(

    legendRow('#00ffff', 'Evening only')

);

legend.add(

    legendRow('#0000ff', 'Both observations')

);

Map.add(legend);


// ============================================================
// 22. PREPARE COMPUTATIONAL AUDIT REPORT
// ============================================================

var report = ee.Feature(null, audit).set({

    author: 'Rheal Thomas',

    version: 'V4_20241116',

    baseline: 'V6B00',

    event_date: EVENT_START,

    expected_total_pixels: EXPECTED_PIXELS,

    raster_width: 3750,

    raster_height: 2350,

    common_area_km2: km2(commonPixels),

    class0_km2: km2(n0),

    class1_km2: km2(n1),

    class2_km2: km2(n2),

    class3_km2: km2(n3),

    classified_pixels: classifiedPixels,

    residual_pixels: residual,

    partition_mismatch_pixels:

        audit.get('partition_error'),

    total_integrity_errors: totalErrors,

    union_pixels: unionPixels,

    jaccard: jaccard,

    computational_audit_passed: passed,

    morning_monotonicity: morning.monotonicity,

    evening_monotonicity: evening.monotonicity,

    crs: CRS,

    scale_m: SCALE,

    xmin: 658000,

    ymin: 1114000,

    xmax: 695500,

    ymax: 1137500,

    threshold_db: -FLOOD_THRESHOLD,

    water_threshold_db: WATER_THRESHOLD,

    smoothing_radius_m: SMOOTH_RADIUS,

    watershed_mask_applied: false,

    physical_validation_completed: false

});


// ============================================================
// 23. CREATE EXPORT TASKS ONLY AFTER AUDIT PASSES
// ============================================================

passed.evaluate(function(result, error) {

    if (error) {

        print('AUDIT EVALUATION ERROR:', error);

        return;

    }

    if (result !== 1) {

        print('EXPORT BLOCKED: COMPUTATIONAL AUDIT FAILED');

        return;

    }


    // --------------------------------------------------------
    // Export 1: Compact nine-band GeoTIFF
    // --------------------------------------------------------

    Export.image.toDrive({

        image: exportImage,

        description:

            'Penal_Phase9B_Classification_20241116',

        folder: DRIVE_FOLDER,

        fileNamePrefix:

            'Penal_Phase9B_Classification_20241116',

        region: aoi,

        crs: CRS,

        crsTransform: GRID,

        maxPixels: 1e10,

        fileFormat: 'GeoTIFF',

        formatOptions: {

            noData: 255,

            cloudOptimized: true

        }

    });


    // --------------------------------------------------------
    // Export 2: Computational audit
    // --------------------------------------------------------

    Export.table.toDrive({

        collection: ee.FeatureCollection([report]),

        description:

            'Penal_Phase9B_Computational_Audit_20241116',

        folder: DRIVE_FOLDER,

        fileFormat: 'CSV'

    });


    // --------------------------------------------------------
    // Export 3: Threshold sensitivity and provenance
    // --------------------------------------------------------

    Export.table.toDrive({

        collection: morning.statistics

            .merge(evening.statistics),

        description:

            'Penal_Phase9B_Threshold_Sensitivity_20241116',

        folder: DRIVE_FOLDER,

        fileFormat: 'CSV'

    });


    print('========================================');

    print('PHASE 9B NOVEMBER 2024 READY');

    print('COMPUTATIONAL AUDIT PASSED');

    print('THREE EXPORT TASKS CREATED');

    print('Complete watershed bounding extent');

    print('3750 x 2350 pixels');

    print('Nine bands');

    print('10 m fixed grid');

    print('NoData value: 255');

    print('Physical validation remains outstanding');

    print('Exact watershed masking remains outstanding');

    print('========================================');

});


// ============================================================
// END OF PENAL PHASE 9B NOVEMBER 2024
// ============================================================
