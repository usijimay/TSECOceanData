import os
import sys
import numpy as np
import dirbaseobs as dbo
import read_ts_module as rts
sys.path.append("../io_interface")
import io_interface.nc_write as ncw

ybgn = 1950; yend = 2020
# varname = 'thetao'
varname = 'so'

def main(ybgn, yend, varname):

    dirbase =  dbo.DirbaseDefault()
    if varname == 'thetao':
        filename = dirbase + '/Temperature/ProjD75/netCDF/temp.YYYY.nc'
    elif varname == 'so':
        filename = dirbase + '/Salinity/ProjD75/netCDF/sal.YYYY.nc'

    varc = rts.ReadProjClimData(varname)    
    for year in range(ybgn, yend+1):
        lon, lat, depth, vara = rts.ReadProjA(year, year, varname = varname)
        print(filename.replace('YYYY', str(year)))
        ncw.write_woa1x1_4d(filename.replace('YYYY', str(year)), 1.+np.arange(12.), depth, lon, lat, varc + vara[0], varname)


main(ybgn, yend, varname)
