import os
import sys
import subprocess 
import numpy as np
obsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(obsdir+"./")
import obs.dirbaseobs as dbo
import os
import sys
import subprocess 
import numpy as np
obsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(obsdir+"./")
import obs.dirbaseobs as dbo
import obs.read_sst_module as rs
import obs.read_ts_module as rts
import obs.read_ptb_module as rp
import obs.download_datas as dd
sys.path.append(obsdir+"../io_interface")
import io_interface.nc_write as ncw


def COBESST2(ybgn, yend, fnamei = '', fnameo = '', varnames = ['tos', 'siconc', 'err'], clnk = False, lnkfile = '', renew = False, ccp0 = False, user0 = 'usijimay'):

        if fnamei == '':
            fnamei = dbo.DirbaseDefault()+'/SST/COBESST2_CLIMSRV/grib2/cobe-sst2.YYYY.grb2'
        if fnameo == '':
            fnameo = fnamei.replace('grib2', 'netCDF').replace('grb2', 'nc')
        if lnkfile == '':
            lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))
            
        fodir = os.path.dirname(fnameo)
        if os.path.isdir(fodir) == False:
            os.makedirs(fodir)        
        
        for year in range(ybgn,yend+1):        
            if (renew==False)*os.path.isfile(fnameo.replace('YYYY', str(year).zfill(4))):
                # print(fnameo.replace('YYYY', str(year).zfill(4)) + ' already existed')
                pass
            else:
                if ccp0*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                    dd.CpData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
                else:
                    if clnk*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                        dd.LinkData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
                    else:
                        for varname in varnames:
                            lon, lat, var0 = rs.read_COBESST2(year, year, dsrv = 'CLIM', filename = fnamei, varname = varname, dtype = 'grb')
                            if varname == varnames[0]:
                                var = var0.copy()
                            else:
                                var = np.ma.vstack((var, var0))
            
                        ncw.write_woa1x1_3d_MVS(fnameo.replace('YYYY', str(year).zfill(4)), 1.+np.arange(12.), lon, lat, var, varnames, compress = True)
    

def ProjD73(ybgn, yend, varnames = ['thetao', 'so'], fnamei0 = '', fnameo0 = '', clnk = False, lnkfile0 = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    for varname in varnames:
        fnamei = fnamei0
        fnameo = fnameo0
        lnkfile = lnkfile0
        if varname == 'thetao':            
            if fnamei == '':
                fnamei = dbo.DirbaseDefault()+'/Temperature/ProjDv7.3.1_CLIMSRV/grib2/temp.YYYY.grb2'
        elif varname == 'so':
            if fnamei == '':
                fnamei = dbo.DirbaseDefault()+'/Salinity/ProjDv7.3.1_CLIMSRV/grib2/sal.YYYY.grb2'
        if fnameo == '':
            fnameo = fnamei.replace('grib2', 'netCDF').replace('grb2', 'nc')
        if lnkfile == '':
            lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))
            
        fodir = os.path.dirname(fnameo)
        if os.path.isdir(fodir) == False:
            os.makedirs(fodir)        
        
        for year in range(ybgn,yend+1):        
            if (renew==False)*os.path.isfile(fnameo.replace('YYYY', str(year).zfill(4))):
                # print(fnameo.replace('YYYY', str(year).zfill(4)) + ' already existed')
                pass
            else:
                if ccp0*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                    dd.CpData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
                else:
                    if clnk*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                        dd.LinkData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))                    
                    else:
                        lon, lat, depth, var = rts.ReadProj(year, year, filename = fnamei, varname = varname, dtype = 'grb2', version = 73)
                        ncw.write_woa1x1_4d(fnameo.replace('YYYY', str(year).zfill(4)), 1.+np.arange(12.), depth, lon, lat, var[0], varname, compress = True)


def d4pdfptb(ybgn, yend, fnamei = '', fnameo = '', varnames = ['tos', 'siconc'], clnk = False, lnkfile = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    if fnamei == '':
        fnamei = dbo.DirbaseDefault() + '/perturb/d4pdf/grib2/sst-glb-perturb.YYYY.dat'
    if fnameo == '':
        fnameo = fnamei.replace('grib2', 'netCDF').replace('.dat', '.nc')
    if lnkfile == '':
        lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))
            
    fodir = os.path.dirname(fnameo)
    if os.path.isdir(fodir) == False:
        os.makedirs(fodir)        
        
    for year in range(ybgn,yend+1):        
        if (renew==False)*os.path.isfile(fnameo.replace('YYYY', str(year).zfill(4))):
            # print(fnameo.replace('YYYY', str(year).zfill(4)) + ' already existed')
            pass
        else:
                
            if ccp0*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                dd.CpData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
            else:
                if clnk*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                    dd.LinkData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
                else:
                    for varname in varnames:
                        lon, lat, num, var0 = rp.read_d4pdfptb(year, year, filename = fnamei, varname = varname, dtype = 'grb')
                        if varname == varnames[0]:
                            var = var0.copy()
                        else:
                            var = np.ma.vstack((var, var0))
            
                    ncw.write_woa1x1_4d_MVS(fnameo.replace('YYYY', str(year).zfill(4)), 1.+np.arange(12.), num, lon, lat, var, varnames, zname = 'num', compress = True)
                    


import obs.read_sst_module as rs
import obs.read_ts_module as rts
import obs.read_ptb_module as rp
import obs.download_datas as dd
sys.path.append(obsdir+"../io_interface")
import io_interface.nc_write as ncw


def COBESST2(ybgn, yend, fnamei = '', fnameo = '', varnames = ['tos', 'siconc', 'err'], clnk = False, lnkfile = '', renew = False, ccp0 = False, user0 = 'usijimay'):

        if fnamei == '':
            fnamei = dbo.DirbaseDefault()+'/SST/COBESST2_CLIMSRV/grib2/cobe-sst2.YYYY.grb2'
        if fnameo == '':
            fnameo = fnamei.replace('grib2', 'netCDF').replace('grb2', 'nc')
        if lnkfile == '':
            lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))
            
        fodir = os.path.dirname(fnameo)
        if os.path.isdir(fodir) == False:
            os.makedirs(fodir)        
        
        for year in range(ybgn,yend+1):        
            if (renew==False)*os.path.isfile(fnameo.replace('YYYY', str(year).zfill(4))):
                # print(fnameo.replace('YYYY', str(year).zfill(4)) + ' already existed')
                pass
            else:
                if ccp0*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                    dd.CpData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
                else:
                    if clnk*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                        dd.LinkData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
                    else:
                        for varname in varnames:
                            lon, lat, var0 = rs.read_COBESST2(year, year, dsrv = 'CLIM', filename = fnamei, varname = varname, dtype = 'grb')
                            if varname == varnames[0]:
                                var = var0.copy()
                            else:
                                var = np.ma.vstack((var, var0))
            
                        ncw.write_woa1x1_3d_MVS(fnameo.replace('YYYY', str(year).zfill(4)), 1.+np.arange(12.), lon, lat, var, varnames, compress = True)
    

def ProjD73(ybgn, yend, varnames = ['thetao', 'so'], fnamei0 = '', fnameo0 = '', clnk = False, lnkfile0 = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    for varname in varnames:
        fnamei = fnamei0
        fnameo = fnameo0
        lnkfile = lnkfile0
        if varname == 'thetao':            
            if fnamei == '':
                fnamei = dbo.DirbaseDefault()+'/Temperature/ProjDv7.3.1_CLIMSRV/grib2/temp.YYYY.grb2'
        elif varname == 'so':
            if fnamei == '':
                fnamei = dbo.DirbaseDefault()+'/Salinity/ProjDv7.3.1_CLIMSRV/grib2/sal.YYYY.grb2'
        if fnameo == '':
            fnameo = fnamei.replace('grib2', 'netCDF').replace('grb2', 'nc')
        if lnkfile == '':
            lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))
            
        fodir = os.path.dirname(fnameo)
        if os.path.isdir(fodir) == False:
            os.makedirs(fodir)        
        
        for year in range(ybgn,yend+1):        
            if (renew==False)*os.path.isfile(fnameo.replace('YYYY', str(year).zfill(4))):
                # print(fnameo.replace('YYYY', str(year).zfill(4)) + ' already existed')
                pass
            else:
                if ccp0*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                    dd.CpData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
                else:
                    if clnk*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                        dd.LinkData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))                    
                    else:
                        lon, lat, depth, var = rts.ReadProj(year, year, filename = fnamei, varname = varname, dtype = 'grb2', version = 73)
                        ncw.write_woa1x1_4d(fnameo.replace('YYYY', str(year).zfill(4)), 1.+np.arange(12.), depth, lon, lat, var[0], varname, compress = True)


def d4pdfptb(ybgn, yend, fnamei = '', fnameo = '', varnames = ['tos', 'siconc'], clnk = False, lnkfile = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    if fnamei == '':
        fnamei = dbo.DirbaseDefault() + '/perturb/d4pdf/grib2/sst-glb-perturb.YYYY.dat'
    if fnameo == '':
        fnameo = fnamei.replace('grib2', 'netCDF').replace('.dat', '.nc')
    if lnkfile == '':
        lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))
            
    fodir = os.path.dirname(fnameo)
    if os.path.isdir(fodir) == False:
        os.makedirs(fodir)        
        
    for year in range(ybgn,yend+1):        
        if (renew==False)*os.path.isfile(fnameo.replace('YYYY', str(year).zfill(4))):
            # print(fnameo.replace('YYYY', str(year).zfill(4)) + ' already existed')
            pass
        else:
                
            if ccp0*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                dd.CpData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
            else:
                if clnk*(os.path.isfile(lnkfile.replace('YYYY', str(year).zfill(4)))):
                    dd.LinkData(lnkfile.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)))
                else:
                    for varname in varnames:
                        lon, lat, num, var0 = rp.read_d4pdfptb(year, year, filename = fnamei, varname = varname, dtype = 'grb')
                        if varname == varnames[0]:
                            var = var0.copy()
                        else:
                            var = np.ma.vstack((var, var0))
            
                    ncw.write_woa1x1_4d_MVS(fnameo.replace('YYYY', str(year).zfill(4)), 1.+np.arange(12.), num, lon, lat, var, varnames, zname = 'num', compress = True)
                    

