#!/bin/bash
# EMODnet Bathymetry WCS probe (public, no sign-in)
cd /tmp; UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
curl -sSL -A "$UA" -o cap.xml "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCapabilities"
ls -la cap.xml; grep -o '<wcs:CoverageId>[^<]*' cap.xml | head -20
curl -sSL -A "$UA" -o d.xml "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=DescribeCoverage&coverageId=emodnet__mean"
head -c 3000 d.xml; echo
curl -sSL -A "$UA" -o t.tif "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(51,51.5)&subset=Long(1.5,2.0)&format=image/tiff"
ls -la t.tif; file t.tif; head -c 400 t.tif | strings | head -5
python3 -c "
import sys
try:
    import rasterio
except ImportError:
    import subprocess; subprocess.run([sys.executable,'-m','pip','install','-q','rasterio'])
    import rasterio
with rasterio.open('t.tif') as d: a=d.read(1); print(d.width,d.height,d.bounds,d.res,a.min(),a.max(),d.nodata)
"
curl -sSL -A "$UA" -o t2.tif "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(50,55)&subset=Long(0,5)&scalesize=Long(1200),Lat(1200)&format=image/tiff"
ls -la t2.tif; python3 -c "
import rasterio
with rasterio.open('t2.tif') as d: a=d.read(1); print(d.width,d.height,d.bounds,a.min(),a.max())
" 2>&1 | tail -2
