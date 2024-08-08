import os
import sys
import numpy as np
# import netCDF4 
import subprocess
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(tsdir+".")
import tsec.obsd2mrid as o2m
import tsec.read_msks as rm
# import tsec.vfill as vf
import tsec.vfillf90 as vf
sys.path.append(tsdir+"../obs")
import obs.dirbaseobs as dbo
import obs.read_ts_module as rts
import obs.read_sst_module as rs
import obs.read_ptb_module as rp
import obs.download_datas as dd    
# sys.path.append(tsdir+"../cmip")
# import cmip.cmip_data as cd
# import var2d_eof_em_em_out as vout
# import tostrnd2thetaosotrnd as tt
# import esms_user as em
# sys.path.append(tsdir+"../ANL/filter")
# import lowpass as lp
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw


def COBESST2(ybgn, yend, fnamei = '', fnameo = '', varnames = ['tos', 'siconc', 'err'], clnk = False, lnkfile = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    if fnamei == '':
        fnamei = dbo.DirbaseDefault()+'/SST/COBESST2_CLIMSRV/netCDF/cobe-sst2.YYYY.nc'
    if fnameo == '':
        fnameo = fnamei.replace('.YYYY', 'mg.YYYY')
    if lnkfile == '':
        lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))

    msk = rm.read_mskB()[0]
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
                        lon, lat, var0 = rs.read_COBESST2(year, year, dsrv = 'CLIM', filename = fnamei, varname = varname, dtype = 'nc')
                        if varname == varnames[0]:
                            var = var0.copy()
                        else:
                            var = np.ma.vstack((var, var0))

                    var = vf.vfill(var, lon, lat, msk)           
                    ncw.write_woa1x1_3d_MVS(fnameo.replace('YYYY', str(year).zfill(4)), 1.+np.arange(12.), lon, lat, var, varnames, compress = True)


def ProjD73(ybgn, yend, varnames = ['thetao', 'so'], cptn = True, fnamei0 = '', fnameo0 = '', clnk = False, lnkfile0 = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    msk = rm.read_mskB()[:52]
    depthm = o2m.depthm()
    for varname in varnames:
        fnamei = fnamei0
        fnameo = fnameo0
        lnkfile = lnkfile0
        if varname == 'thetao':            
            if fnamei == '':
                if cptn:
                    fnamei = dbo.DirbaseDefault()+'/Temperature/ProjDv7.3.1_CLIMSRV/netCDF/ptemp.YYYY.nc'
                else:
                    fnamei = dbo.DirbaseDefault()+'/Temperature/ProjDv7.3.1_CLIMSRV/netCDF/temp.YYYY.nc'
        elif varname == 'so':
            if fnamei == '':
                fnamei = dbo.DirbaseDefault()+'/Salinity/ProjDv7.3.1_CLIMSRV/netCDF/sal.YYYY.nc'
        if fnameo == '':
            fnameo = fnamei.replace('.YYYY', 'mg.YYYY')
        if lnkfile0 == '':
            lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))

        # print(varname, fnamei, fnameo)
        for year in range(ybgn, yend+1):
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
                        lon, lat, depth, var = rts.ReadProj(year, year, filename = fnamei.replace('YYYY', str(year)), varname = varname)
                        var = o2m.o2md(var[0])

                        if varname == 'thetao':
                            lons, lats, sst = rs.read_COBESST2(year, year)
                            var[:,0] = sst[0]
        
                        var = vf.vfill(var, lon, lat, msk)           
                        ncw.write_woa1x1_4d(fnameo.replace('YYYY', str(year).zfill(4)), 1.+np.arange(12.), depthm, lon, lat, var, varname, compress = True)


def d4pdfptb(ybgn, yend, fnamei = '', fnameo = '', varnames = ['tos', 'siconc'], clnk = False, lnkfile = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    if fnamei == '':
        fnamei = dbo.DirbaseDefault() + '/perturb/d4pdf/netCDF/sst-glb-perturb.YYYY.nc'
    if fnameo == '':
        fnameo = fnamei.replace('.YYYY', 'mg.YYYY')
    if lnkfile == '':
        lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))

    msk = rm.read_mskB()[0]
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
                        lon, lat, num, var0 = rp.read_d4pdfptb(year, year, filename = fnamei, varname = varname, dtype = 'nc')
                        if varname == varnames[0]:
                            var = var0.copy()
                        else:
                            var = np.ma.vstack((var, var0))

                    var = vf.vfill(var, lon, lat, msk)           
                    ncw.write_woa1x1_4d_MVS(fnameo.replace('YYYY', str(year).zfill(4)), 1.+np.arange(12.), num, lon, lat, var, varnames, zname = 'num', compress = True)


if __name__ == '__main__':
    pass
        # main(models, scenario, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ybgnt = ybgnt, yendt = yendt, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy)


