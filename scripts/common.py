"""Local GIS runtime configuration; all generated data stay in this project."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
for name in ('work/gdal_cache', 'work/mpl', 'data/catalogues', 'data/processed', 'outputs'):
    (ROOT / name).mkdir(parents=True, exist_ok=True)
os.environ.setdefault('GDAL_PAM_PROXY_DIR', str(ROOT / 'work/gdal_cache'))
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / 'work/mpl'))
from osgeo import gdal, ogr, osr
gdal.UseExceptions()
ogr.UseExceptions()

def srs(epsg):
    value = osr.SpatialReference()
    value.ImportFromEPSG(epsg)
    value.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return value
