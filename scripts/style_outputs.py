"""Set embedded GIS palettes without changing class values."""
from common import ROOT,gdal
paths=list((ROOT/'outputs/rasters').glob('*_classes.tif'))+[ROOT/'outputs/rasters/observed_inundation_union.tif']
for path in paths:
    if not path.exists():continue
    if path.name.endswith('_classes.tif'):
        colors=[(255,255,255,0),(246,247,242,255),(0,129,138,255),(119,177,213,255),(182,188,185,255),(189,158,198,255),(229,194,149,255)]
        names=['Outside study area','Evaluated: no detection','Inundation detected','Historical or baseline water','Steep terrain','Insufficient baseline/ancillary','No event observation']
    else:
        colors=[(255,255,255,0),(246,247,242,255),(0,129,138,255),(182,188,185,255)]
        names=['Outside study area','Ever evaluated: no detection','Detected at least once','Never eligible']
    ds=gdal.Open(str(path),gdal.GA_Update);band=ds.GetRasterBand(1);table=gdal.ColorTable()
    for code,color in enumerate(colors):table.SetColorEntry(code,color)
    band.SetRasterColorTable(table);band.SetRasterColorInterpretation(gdal.GCI_PaletteIndex);band.SetCategoryNames(names);ds=None
print('Styled',len(paths),'categorical GIS rasters')
