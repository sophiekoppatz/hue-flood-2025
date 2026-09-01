// 00_inventory.js 
// Purpose: list all Sentinel-1 scenes over Huế before selecting dates or orbits. 
  
var aoi = ee.Geometry.Rectangle([107.00, 15.85, 108.35, 16.80]); 
// FINAL ANALYSIS: replace the rectangle with the approved Huế boundary asset, e.g.: 
// var aoi = ee.FeatureCollection('projects/your-project/assets/hue_2025').geometry(); 
  
var START = '2025-08-01'; 
var END = '2025-11-16';       // end date is exclusive 
var POLARIZATION = 'VH'; 
var MIN_COVERAGE = 0.95; 
  
var s1 = ee.ImageCollection('COPERNICUS/S1_GRD') 
  .filterBounds(aoi) 
  .filterDate(START, END) 
  .filter(ee.Filter.eq('instrumentMode', 'IW')) 
  .filter(ee.Filter.eq('resolution_meters', 10)) 
  .filter(ee.Filter.listContains( 
    'transmitterReceiverPolarisation', POLARIZATION)) 
  .select([POLARIZATION, 'angle']); 
  
function makeInventory(collection, geometry) { 
  var imageList = collection.toList(collection.size()); 
  return ee.FeatureCollection(imageList.map(function(item) { 
    var image = ee.Image(item); 
    var intersection = image.geometry().intersection( 
      geometry, ee.ErrorMargin(100)); 
    var coverage = intersection.area(100) 
      .divide(geometry.area(100)); 
  
    return ee.Feature(null, { 
      image_id: image.id(), 
      system_index: image.get('system:index'), 
      acquisition_utc: image.date().format('YYYY-MM-dd HH:mm'), 
      platform: image.get('platform_number'), 
      pass: image.get('orbitProperties_pass'), 
      relative_orbit: image.get('relativeOrbitNumber_start'), 
      coverage_fraction: coverage, 
      near_complete_coverage: coverage.gte(MIN_COVERAGE) 
    }); 
  })); 
} 
  
var inventory = makeInventory(s1, aoi) 
  .sort('acquisition_utc'); 
  
print('Sentinel-1 scene count', s1.size()); 
print('Complete inventory', inventory); 
print('Pass histogram', inventory.aggregate_histogram('pass')); 
print('Relative-orbit histogram', 
  inventory.aggregate_histogram('relative_orbit')); 
print('Near-complete scenes', inventory.filter( 
  ee.Filter.eq('near_complete_coverage', true))); 
  
Map.centerObject(aoi, 8); 
Map.addLayer(aoi, {color: 'yellow'}, 'AOI', false); 
Map.addLayer(s1.first().select(POLARIZATION), 
  {min: -25, max: 0}, 'First available scene', false); 
  
Export.table.toDrive({ 
  collection: inventory, 
  description: 'hue_s1_inventory_2025', 
  folder: 'hue_flood_2025', 
  fileNamePrefix: 'hue_s1_inventory_2025', 
  fileFormat: 'CSV' 
});
