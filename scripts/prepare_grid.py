from common import ROOT,gdal,ogr,srs
import math,json
src=ogr.Open(str(ROOT/'data/processed/study_area.gpkg'))
l=src.GetLayer(); e=l.GetExtent(); res=20
bounds=[math.floor(e[0]/res)*res,math.floor(e[2]/res)*res,math.ceil(e[1]/res)*res,math.ceil(e[3]/res)*res]
width=round((bounds[2]-bounds[0])/res);height=round((bounds[3]-bounds[1])/res)
grid={'crs':'EPSG:32648','resolution_m':res,'bounds':bounds,'width':width,'height':height,
      'transform':[bounds[0],res,0,bounds[3],0,-res],'nodata':-9999}
(ROOT/'data/processed/grid.json').write_text(json.dumps(grid,indent=2))
gdal.VectorTranslate(str(ROOT/'data/processed/communes_utm48.gpkg'),str(ROOT/'data/processed/communes_wgs84.geojson'),
                     format='GPKG',dstSRS='EPSG:32648',layerName='communes',accessMode='overwrite')
gdal.Rasterize(str(ROOT/'data/processed/commune_id_20m.tif'),str(ROOT/'data/processed/communes_utm48.gpkg'),
               outputSRS=grid['crs'],outputBounds=bounds,width=width,height=height,
               attribute='commune_id',outputType=gdal.GDT_Byte,noData=0,
               creationOptions=['TILED=YES','COMPRESS=LZW'])
import numpy as np
ids=gdal.Open(str(ROOT/'data/processed/commune_id_20m.tif')).ReadAsArray()
assert set(np.unique(ids))==set(range(41)), 'Every commune must be represented on the grid'
print(json.dumps(grid));print('Raster area km2',np.count_nonzero(ids)*.0004)
