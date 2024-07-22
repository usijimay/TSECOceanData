import os
import sys
import netCDF4
import pygrib
import calendar
import numpy as np
import pandas as pd
obsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(obsdir+"./")
import obs.dirbaseobs as dbo


def read_d4pdfptb(ybgn, yend, npin = 101, filename = '', varname = '', dtype = 'nc', lonname = 'lon', latname = 'lat', cann = False, cmg = True):
    
    if filename == '':
        dirbase =  dbo.DirbaseDefault()
        if varname == '':
            varname = 'tos'
        lonname = 'lon'
        latname = 'lat'

        if 'nc' in dtype:
            suff = '.nc'
            dtdir = '/netCDF/'
        elif 'grb' in dtype:
            suff = '.dat'
            dtdir = '/grib2/'
        else:
            suff = ''
            dtdir = '/grads/'

        if cmg:
            mgn = 'mg'
        else:
            mgn = ''

        filename = dirbase + '/perturb/d4pdf'+dtdir+'sst-glb-perturb'+mgn+'.YYYY'+suff

    lon = np.arange(0.5, 360.5)
    lat = np.arange(-89.5, 90.5)
    num = 1 + np.arange(npin)
    for year in range(ybgn, yend+1):
        print(filename.replace('YYYY', str(year)))
        if 'nc' in dtype:
            lon, lat, num, varm = ReadNc(filename.replace('YYYY', str(year)), varname)
        elif 'grb' in dtype:
            if varname == 'tos':
                nv = 1
            elif varname == 'siconc':
                nv = 2
            else:
                sys.exit('The varname is wrong!!')

            grbf = pygrib.open(filename.replace('YYYY', str(year)))
            for m in range(12):        
                for n in range(npin):
                    var0 = grbf.message(2*m*npin+2*n+nv).data()[0]
                    if n == 0:
                        varp = var0[np.newaxis].copy()
                    else:
                        varp = np.ma.vstack((varp, var0[np.newaxis]))        

                if m == 0:
                    varm = varp[np.newaxis]
                else:
                    varm = np.ma.vstack((varm, varp[np.newaxis]))

        if cann:
            varm = np.average(varm, axis=0, weights = calendar.mdays[1:])
        if year == ybgn:
            vary = varm[np.newaxis]
        else:
            vary = np.ma.vstack((vary, varm[np.newaxis]))

    return lon, lat, num, vary

def ReadNc(filename, varname):    
    import netCDF4

    nc = netCDF4.Dataset(filename, 'r')
    lon = nc.variables['lon'][:]
    lat = nc.variables['lat'][:]
    if 'num' in nc.variables.keys():
        num = nc.variables['num'][:]    
    elif 'depth' in nc.variables.keys():
        num = nc.variables['depth'][:]    
    # num = nc.variables['num'][:]        
    var = nc.variables[varname][:]        
    
    return lon, lat, num, var
