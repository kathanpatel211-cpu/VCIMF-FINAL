// FRPIM v2.2 — copy the Sub-division 1 block table (and Sub-division 2's, if saved) to Google Drive.
// Paste into a NEW script in the raygadh-range project, press Run, then Tasks -> RUN every task it lists.
// If the SD1 prepared (gap-filled) table exists it is exported; otherwise the 12 raw range pieces are
// merged into one file (the gap fill by beat mean is then done locally, with the same rule as RUN 2a).
var ROOT = 'projects/raygadh-range/assets/';
function exists(id) { try { return !!ee.data.getAsset(id); } catch (e) { return false; } }
var list = ee.data.listAssets(ROOT.replace(/\/$/, '')).assets || [];
print('FRPIM tables in ' + ROOT + ':', list.map(function (a) { return a.id || a.name; })
  .filter(function (n) { return n.indexOf('FRPIM_v22') >= 0; }));

var PREP1 = ROOT + 'FRPIM_v22_prepared_blocks_SBK_SD1';
if (exists(PREP1)) {
  print('SD1 prepared table found: exporting it.');
  Export.table.toDrive({collection: ee.FeatureCollection(PREP1), description: 'SD1_prepared_blocks_to_Drive',
    folder: 'FRPIM_v22_SBK_SD1', fileNamePrefix: 'FRPIM_v22_prepared_blocks_SBK_SD1', fileFormat: 'GeoJSON'});
} else {
  var parts = ['DHO1', 'DHO2', 'DHO3', 'DHO4', 'RAI1', 'RAI2', 'RAI3', 'RAI4', 'VIJ1', 'VIJ2', 'VIJ3', 'VIJ4']
    .map(function (c) { return ROOT + 'FRPIM_v22_raw_blocks_SBK_SD1_' + c; });
  var missing = parts.filter(function (id) { return !exists(id); });
  if (missing.length) {
    print('STOP: these range pieces are missing:', missing);
  } else {
    print('SD1 prepared table not found: exporting the 12 raw range pieces as one file.');
    Export.table.toDrive({collection: ee.FeatureCollection(parts.map(function (id) { return ee.FeatureCollection(id); })).flatten(),
      description: 'SD1_raw_blocks_to_Drive', folder: 'FRPIM_v22_SBK_SD1',
      fileNamePrefix: 'FRPIM_v22_raw_blocks_SBK_SD1', fileFormat: 'GeoJSON'});
  }
}
var PREP2 = ROOT + 'FRPIM_v22_prepared_blocks_SBK_SD2';
if (exists(PREP2)) {
  Export.table.toDrive({collection: ee.FeatureCollection(PREP2), description: 'SD2_prepared_blocks_to_Drive',
    folder: 'FRPIM_v22_SBK_SD2', fileNamePrefix: 'FRPIM_v22_prepared_blocks_SBK_SD2', fileFormat: 'GeoJSON'});
} else {
  print('Note: no SD2 prepared table at ' + PREP2 + ' (fine; reliability will be marked approximate).');
}
print('Tasks tab -> RUN each task listed above.');
