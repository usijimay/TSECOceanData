import os
import sys
import numpy as np
import dirbaseobs as dbo
import read_sst_module as rs
import read_ts_module as rts
obsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(obsdir+"../io_interface")
import io_interface.nc_write as ncw
sys.path.append(obsdir+"../potential_temperature")
import potential_temperature.theta as pt
# sys.path.append("../ANL/pressure")
# import pressure.hydrostatic as hs


# ybgn = 1950; yend = 2020
# prjdir = 'ProjD75'
ybgn = 1955; yend = 2022
prjdir = 'ProjDv7.3.1_CLIMSRV'
ccobe = True

def main(ybgn, yend, prjdir = 'ProjDv7.3.1_CLIMSRV', ccobe = True):

    dirbase =  dbo.DirbaseDefault()
    fnameti = dirbase + '/Temperature/'+prjdir+'/netCDF/temp.YYYY.nc'
    fnamesi = dirbase + '/Salinity/'+prjdir+'/netCDF/sal.YYYY.nc'
    fnameo = dirbase + '/Temperature/'+prjdir+'/netCDF/ptemp.YYYY.nc'

    rho0 = 1.036e3
    grav = 9.81
    ptc = pt.PotTempUNESCO()
    # ds = dc.Density()
    for year in range(ybgn, yend+1):        
        lon, lat, depth, t = rts.ReadProj(year, year, filename = fnameti.replace('YYYY', str(year)), varname = 'thetao')
        lon, lat, depth, s = rts.ReadProj(year, year, filename = fnamesi.replace('YYYY', str(year)), varname = 'so')
        if ccobe:
            lonc, latc, sst = rs.read_COBESST2(year, year, dsrv = 'CLIM')            
            t[:,:,0] = sst
            
        if year == ybgn:
            p00 = 1.e-4*(rho0*grav*depth*np.ones((360,180,28))).T
            p0 = np.tile(p00, (12,1,1,1))

        pot = ptc.t2pott(t[0], s[0], p0)
        print(fnameo.replace('YYYY', str(year)))
        ncw.write_woa1x1_4d(fnameo.replace('YYYY', str(year)), 1.+np.arange(12.), depth, lon, lat, pot, 'thetao')

if __name__ == '__main__':
    main(ybgn, yend, prjdir = prjdir, ccobe = ccobe)
