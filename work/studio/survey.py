from pathlib import Path
import sys
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'gis'))
import rasterio,numpy as np
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
url='https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N24W099_Map.tif'
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY=1,GDAL_HTTP_TIMEOUT=25,CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif'):
    with rasterio.open(url) as src:
        print(src.crs,src.bounds,flush=True)
        ext=(-97.15806655-11000/100110,25.9970461-7000/110805,-97.15806655+4000/100110,25.9970461+5000/110805)
        a=src.read(1,window=from_bounds(*ext,transform=src.transform),out_shape=(1200,1500),resampling=Resampling.nearest)
        print(np.unique(a,return_counts=True))
        np.save(p/'classes.npy',a)
