"""Export valid polygons from the detected union; preserve raster area exactly."""
from common import ROOT,gdal,ogr,srs
import numpy as np

def export_union():
    src=gdal.Open(str(ROOT/'outputs/rasters/observed_inundation_union.tif'))
    arr=src.ReadAsArray()==2
    mem=gdal.GetDriverByName('MEM').Create('',src.RasterXSize,src.RasterYSize,1,gdal.GDT_Byte)
    mem.SetGeoTransform(src.GetGeoTransform());mem.SetProjection(src.GetProjection());mem.GetRasterBand(1).WriteArray(arr.astype('uint8'))
    temporary=ogr.GetDriverByName('MEM').CreateDataSource('')
    raw=temporary.CreateLayer('polygons',srs(32648),ogr.wkbPolygon);raw.CreateField(ogr.FieldDefn('detected',ogr.OFTInteger))
    # Four-connected vector contours avoid self-touching rings at diagonal corners.
    # The source pixel mask still uses the documented eight-connected patch filter.
    gdal.Polygonize(mem.GetRasterBand(1),mem.GetRasterBand(1),raw,0,[])
    dst=ogr.Open(str(ROOT/'outputs/hue_flood_2025.gpkg'),1)
    for idx in range(dst.GetLayerCount()):
        if dst.GetLayerByIndex(idx).GetName()=='detected_union':dst.DeleteLayer(idx);break
    layer=dst.CreateLayer('detected_union',srs(32648),ogr.wkbMultiPolygon);layer.CreateField(ogr.FieldDefn('detected',ogr.OFTInteger))
    layer.StartTransaction();count=0;area=0
    for feature in raw:
        geom=feature.GetGeometryRef().Clone()
        if not geom.IsValid():geom=geom.MakeValid()
        geom=ogr.ForceToMultiPolygon(geom)
        if not geom.IsValid():raise ValueError('Invalid exported flood polygon')
        rec=ogr.Feature(layer.GetLayerDefn());rec.SetField('detected',1);rec.SetGeometry(geom);layer.CreateFeature(rec)
        count+=1;area+=geom.Area()
    layer.CommitTransaction();dst=None
    expected=np.count_nonzero(arr)*400
    assert abs(area-expected)<1e-3,(area,expected)
    print('Valid flood polygons:',count,'area km2:',area/1e6)

if __name__=='__main__':export_union()
