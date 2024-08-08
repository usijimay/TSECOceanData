import os
import sys
import numpy as np
obsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(obsdir+"./")
import obs.dirbaseobs as dbo
import obs.read_sst_module as rs
import obs.read_ts_module as rts
import obs.download_datas as dd    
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

def main(ybgn, yend, prjdir = 'ProjDv7.3.1_CLIMSRV', ccobe = True, renew = False, clnk = False, ccp0 = False, user0 = 'usijimay'):

    dirbase =  dbo.DirbaseDefault()
    fnameti = dirbase + '/Temperature/'+prjdir+'/netCDF/temp.YYYY.nc'
    fnamesi = dirbase + '/Salinity/'+prjdir+'/netCDF/sal.YYYY.nc'
    fnameo = dirbase + '/Temperature/'+prjdir+'/netCDF/ptemp.YYYY.nc'
    lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))

    rho0 = 1.036e3
    grav = 9.81
    ptc = pt.PotTempUNESCO()
    # ds = dc.Density()
    for year in range(ybgn, yend+1):        
        if (renew==False)*os.path.isfile(fnameo.replace('YYYY', str(year).zfill(4))):
            # print(fnameo + ' already existed')
            pass
        else:
            if ccp0*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                dd.CpData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
            else:
                if clnk*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                    dd.LinkData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))                
                else:
                    lon, lat, depth, t = rts.ReadProj(year, year, filename = fnameti.replace('YYYY', str(year)), varname = 'thetao')
                    lon, lat, depth, s = rts.ReadProj(year, year, filename = fnamesi.replace('YYYY', str(year)), varname = 'so')
                    if ccobe:
                        lonc, latc, sst = rs.read_COBESST2(year, year, dsrv = 'CLIM')            
                        t[:,:,0] = sst
            
                    if year == ybgn:
                        p0 = 1.e-4*(rho0*grav*depth[:,np.newaxis,np.newaxis]*np.ones_like(t[0]))

                    pot = ptc.t2pott(t[0], s[0], p0)
                    print(fnameo.replace('YYYY', str(year)))
                    ncw.write_woa1x1_4d(fnameo.replace('YYYY', str(year)), 1.+np.arange(12.), depth, lon, lat, pot, 'thetao', compress = True)

if __name__ == '__main__':
    main(ybgn, yend, prjdir = prjdir, ccobe = ccobe)
