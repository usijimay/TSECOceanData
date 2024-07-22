import os
import sys
import numpy as np
import netCDF4 
import subprocess
import calendar
from memory_profiler import profile
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/'
import trndeof2trndclm_hist as th
# import tsec.vfill as vf
import tsec.vfillf90 as vf
import tsec.obsd2mrid as o2m
import tsec.read_msks as rm
sys.path.append(tsdir+"../cmip")
import cmip.cmip_data as cd
import esms_user as em
import var2d_eof_em_em_out as vout
import tostrnd2thetaosotrnd as tt
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw
sys.path.append(tsdir+"../ANL/filter")
import lowpass as lp


ybgn = 1850; yend = 2100
# ybgn = 2021; yend = 2100
ybgnf = 1995; yendf = 2020
ybgnr = 1995; yendr = 2014
# ybgnt = 2020; yendt = 2030
ybgnt = 2021; yendt = 2025
tgt = 'ssps'
# tgt = 'ssp585'

ybgnp = 1995; yendp = 2095; ycedgp = 5
if '585' in tgt:
    scenarios = ['ssp585']
    models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    cem = True
    cscl = True
else:
    scenarios = ['ssp126', 'ssp245']        
    # models = ['CESM2', 'IPSL-CM6A-LR', 
    #           'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
    # ness = [[2,1,2,2,2], [1,1,1,1,1], [1,1,1,1,1]]
    models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
              'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
    # ness = [[2,2,1,2,2,2], [1,1,1,1,1,1], [1,1,1,1,1,1]]
    cem = False
    cscl = False

varnames = ['thetao', 'so']
# varnames = ['thetao']
# varnames = ['so']
clp = True
lpt = 'butter'; order = 1; coy = 10
ctd = False
tdt = 'linear'
# clpp = True
cout = False
# cscl = True

def main(tgt, models, scenario, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = 5, ybgn = 1850, yend = 2100, ybgnf = 2021, yendf = 2100, cscl = True, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, ybgnt = 2021, yendt = 2025, mont = 1, fbase0 = '/data38/theme-C/usijimay/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.', clnk = True, crpl = True):

    varr = ReadDataClm(fbase0.replace('varname', varname), varname, ybgnr, yendr)
    msk = rm.read_mskB()[:52]
    nms = np.size(models)    

    nesmem = 0
    fbasenames = dict()
    fbasenamescls = dict()
    scrs = dict()
    trns = dict()
    fcts = dict()

    for nm in range(nms):
        model = models[nm]
        esms = em.esms_user(scenario, model, ybgn, yend)     
        nesmem += np.size(esms)
        nes = em.neof_user(tgt, scenario, model)  
        
        print(model, scenario, np.size(esms), nes)      
        fbasename = outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = False, clp = clp, lpt = lpt, order=order, coy = coy) 
        fbasenamescl = outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy)
        outputdir = os.path.dirname(fbasename)
        if os.path.isdir(fbasename) == False:
            os.makedirs(fbasename)
        fbasenames[model] = fbasename
        fbasenamescls[model] = fbasenamescl

        scr = tt.ReadTosTrndExtend(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)
        if cscl:
            fct = tt.ReadScFct(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)[0]
            
        lon, lat, depth, varcm, trn = tt.Read3dTrnd(tgt, model, scenario, esms, varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)

        trn = o2m.o2md(trn)            
        trn = vf.vfill(trn.reshape(-1,52,180,360), lon, lat, msk).reshape(-1,12,52,180,360)
                
        depth = o2m.depthm()

        scrs[model] = scr
        trns[model] = trn
        if cscl:
            fcts[model] = fct


    # for year in range(ybgnf, yendf+1):
    for year in range(ybgnr, yendf+1):
        print(year)
        for nm in range(nms):
            model = models[nm]
            outputfile = fbasenames[model] + str(year)

            # esms = em.esms_user(scenario, model, ybgn, yend)     
            # nesmem += np.size(esms)
            # nes = em.neof_user(tgt, scenario, model)  
            # print(model, scenario, np.size(esms), nes)      
            # ifegv0, ifscr0, ifptn0, ifclm0 = vout.outputfiles(model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, ycedg = ycedgp)      

            # outputfile = ifptn0.replace('tos_eofs', varname+'_tospcsprj').replace('_ptn', '').replace('.nc', '_r'+str(ybgnr)+'-'+str(yendr)+'_'+str(ybgnf)+'01-'+str(yendf)+'12.nc')
            # outputfile = ifptn0.replace('tos_eofs', varname+'_tospcsprj').replace('_ptn', '').replace('.nc', '_r'+str(ybgnr)+'-'+str(yendr)+'.'+str(year))
            # outputfile = outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = False, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
            # print(outputfile)
            # outputdir = os.path.dirname(outputfile)
            # if os.path.isdir(outputdir) == False:
            #     os.makedirs(outputdir)
            # ncw.write_woa1x1_4d(outputfile, np.arange(12*ybgnf,12*(yendf+1))/12, depth, lon, lat, var.reshape(-1,28,180,360), varname)    
            # ncw.write_woa1x1_4d(outputfile.replace('_tospcsprj', '_tospcsprj_scl'), np.arange(12*ybgnf,12*(yendf+1))/12, depth, lon, lat, varsf.reshape(-1,28,180,360), varname)   

            if os.path.islink(outputfile):
                os.unlink(outputfile) 
            if year < ybgnt:
                if crpl*os.path.isfile(outputfile):                
                    os.remove(outputfile)
                if os.path.isfile(outputfile) == False:
                    os.symlink(fbase0.replace('varname', varname)+str(year), outputfile)
                    # subprocess.run('ln -sfn ' + fbase0.replace('varname', varname)+str(year) + ' ' + outputfile, shell=True)            
                    if cscl:
                        # outputfile = outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                        outputfile = fbasenamescls[model] + str(year)
                        if os.path.islink(outputfile):
                            os.unlink(outputfile)
                        if crpl*os.path.isfile(outputfile):                
                            os.remove(outputfile)                            
                        if os.path.isfile(outputfile) == False:
                            os.symlink(fbase0.replace('varname', varname)+str(year), outputfile)
                            # subprocess.run('ln -sfn ' + fbase0.replace('varname', varname)+str(year) + ' ' + outputfile, shell=True)            
            else:
                # scr = tt.ReadTosTrndExtend(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)
                # if cscl:
                #     fct = tt.ReadScFct(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)[0]

                # lon, lat, depth, varcm, trn = tt.Read3dTrnd(tgt, model, scenario, esms, varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)

                # trn = o2m.o2md(trn)            
                # trn = vf.vfill(trn.reshape(-1,52,180,360), lon, lat, msk).reshape(-1,12,52,180,360)
                
                # depth = o2m.depthm()
                # for ne in range(nes):
                #     scr0 = scr[ne,ybgnf-ybgn:yendf-ybgn+1] - np.mean(scr[ne,ybgnr-ybgn:yendr-ybgn+1], axis=0)                                
                #     var0 = scr0[:,:,np.newaxis,np.newaxis,np.newaxis] * trn[ne]                
                # if ne == 0:
                #     var = var0.copy()
                # else:
                #     var = var + var0

                # if year < ybgnt:
                #     var = ReadData(fbase0.replace('varname', varname), varname, year)
                #     if cscl:
                #         varsf = var.copy()
                # elif year > yendt:
                scr = scrs[model]
                trn = trns[model]
                if cscl:
                    fct = fcts[model]

                if year > yendt:
                    vartrn = np.sum((scr[:nes,year-ybgn]-np.mean(scr[:nes,ybgnr-ybgn:yendr-ybgn+1], axis=1)).T * trn.T, axis=-1).T
                    var = vartrn + varr                    
                    if cscl:
                        varsf =  fct * vartrn + varr                        
                else:
                    vara = ReadData(fbase0.replace('varname', varname), varname, year)
                    varb = np.sum((scr[:nes,year-ybgn]-np.mean(scr[:nes,ybgnr-ybgn:yendr-ybgn+1], axis=1)).T * trn.T, axis=-1).T 
                    # b = (12*(year-ybgnt)+np.arange(12)+1.5-mont)/(12*(yendt-ybgnt+1))
                    b = (12*(year-ybgnt)+np.arange(12)+1.5-mont)/(12*(yendt-ybgnt))
                    b = np.minimum(np.maximum(b, 0), 1)
                    a = 1-b
                    var = (a * vara.T + b * (varb+varr).T).T
                    if cscl:
                        varsf = (a * vara.T + b * (fct*varb+varr).T).T

                ncw.write_woa1x1_4d(outputfile, np.arange(1,13), depth, lon, lat, var.reshape(12,52,180,360), varname)    
                if cscl:
                    # outputfile = outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                    outputfile = fbasenamescls[model] + str(year)
                    if os.path.islink(outputfile):
                        os.unlink(outputfile)
                    ncw.write_woa1x1_4d(outputfile, np.arange(1,13), depth, lon, lat, varsf.reshape(12,52,180,360), varname)    

                    if nm == 0:
                        varM = varsf/nms
                    else:
                        varM = varM + varsf/nms
                
        if cscl:
            # outputfile = ifptn0.replace(model, 'EMS'+str(nms).zfill(2)).replace('tos_eofs', varname+'_tospcsprj').replace('_ptn', '').replace('.nc', '_r'+str(ybgnr)+'-'+str(yendr)+'_'+str(ybgns[n])+'01-'+str(yends[n])+'12.nc').replace(cd.EsmEMout(esms)+'_'+str(np.size(esms)).zfill(3), str(int(nesmem)))
            # ncw.write_woa1x1_4d(outputfile, np.arange(12*ybgnf,12*(yendf+1))/12, depth, lon, lat, varM.reshape(-1,28,180,360), varname)    
            # outputfile = ifptn0.replace(model, 'EMS'+str(nms).zfill(2)).replace('tos_eofs', varname+'_tospcsprj').replace('_ptn', '').replace('.nc', '_r'+str(ybgnr)+'-'+str(yendr)+'.'+str(year)).replace(cd.EsmEMout(esms)+'_'+str(np.size(esms)).zfill(3), str(int(nesmem)))
            outputfile = outputbaseEM(models, scenario, nesmem, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
            if os.path.islink(outputfile):
                os.unlink(outputfile)
            outputdir = os.path.dirname(outputfile)
            if os.path.isdir(outputdir) == False:
                os.makedirs(outputdir)
            if year < ybgnt:
                # if (os.path.islink(outputfile) or (os.path.isfile(outputfile) == False)):
                    # subprocess.run('ln -sfn ' + fbase0.replace('varname', varname)+str(year) + ' ' + outputfile, shell=True)            
                if os.path.isfile(outputfile) == False:
                    os.symlink(fbase0.replace('varname', varname)+str(year), outputfile)
            else:
                ncw.write_woa1x1_4d(outputfile, np.arange(1,13), depth, lon, lat, varM.reshape(12,52,180,360), varname)    


def outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = 0, cscl = False, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False):

    import cmip.configulations as cc

    yearcp = str(ybgnp) +'-'+ str(yendp)
    yearcr = str(ybgnr) +'-'+ str(yendr)

    ofdir = cc.TSECCMIPTrndDir() + '/'+model+'/'+scenario+'/'
    if os.path.isdir(ofdir) == False:
        os.makedirs(ofdir)

    fnadd = cc.fnameadd(clp = clp, tdt = tdt, lpt = lpt, order=order, coy = coy, ycedg = ycedgp)
    intname = cc.IntvalName(varname, cann = cann)

    prjn = '_tospcsprj'
    if cscl:
        prjn = prjn + '_scl'
    
    nesm = np.size(esms)
    esmout = cd.EsmEMout(esms)

    ofbase = ofdir+varname+prjn+fnadd+intname+model+'_'+scenario+'_'+esmout+'_'+str(nesm).zfill(3)+'EM_1x1_'+yearcp+'_r'+yearcr+'.'

    return ofbase


def outputbaseEM(models, scenario, nesmem, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = 0, cscl = False, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False):

    import cmip.configulations as cc

    model = 'EMS' + str(np.size(models)).zfill(2)
    yearcp = str(ybgnp) +'-'+ str(yendp)
    yearcr = str(ybgnr) +'-'+ str(yendr)

    ofdir = cc.TSECCMIPTrndDir() + '/'+model+'/'+scenario+'/'
    if os.path.isdir(ofdir) == False:
        os.makedirs(ofdir)

    fnadd = cc.fnameadd(clp = clp, tdt = tdt, lpt = lpt, order=order, coy = coy, ycedg = ycedgp)
    intname = cc.IntvalName(varname, cann = cann)

    prjn = '_tospcsprj'
    if cscl:
        prjn = prjn + '_scl'
    
    ofbase = ofdir+varname+prjn+fnadd+intname+model+'_'+scenario+'_'+str(nesmem).zfill(3)+'EM_1x1_'+yearcp+'_r'+yearcr+'.'

    return ofbase


def ReadDataClm(fbase0, varname, ybgnr, yendr):

    for year in range(ybgnr, yendr+1):
        nc = netCDF4.Dataset(fbase0+str(year), 'r')
        var0 = nc.variables[varname][:]
        nc.close()
        if year == ybgnr:
            varr = var0/(yendr-ybgnr+1)
        else:
            varr = varr + var0/(yendr-ybgnr+1)

    return varr

def ReadData(fbase0, varname, year):

    nc = netCDF4.Dataset(fbase0+str(year), 'r')
    var0 = nc.variables[varname][:]
    nc.close()

    return var0


def Plots(tgt, models, scenario, varname, ybgnp, yendp, ybgn = 1995, yend = 2100, ybgnr = 1995, yendr = 2014, fdir0 = '/data38/theme-C/usijimay/TSE-C/CMIP_trend/', cann = True, cscl = False, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10):

    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d import Axes3D
    import matplotlib.cm as cm
    import cmocean.cm as cmo
    import cartopy.crs as ccrs
    import cartopy.feature as cfeature
    import matplotlib.ticker as mticker
    import matplotlib.path as mpath
    sys.path.append("../SHARED_SCRIPT")    
    import map_cartopy as mc
    import seaborn as sns
    sns.set_theme(style = 'whitegrid', font_scale = 1.)

    if cann:
        import calendar            
        day = calendar.mdays[1:]
    # kr = [0, 6, 11]
    kr = [0, 9, 12]
    nk = np.size(kr)
    nms = np.size(models)
    nesmem = 0
    for nm in range(nms):
        model = models[nm]
        print(model, scenario)
        esms = em.esms_user(scenario, model, ybgn, yend)     
        esmout = cd.EsmEMout(esms)
        nesmem += np.size(esms)
        nes = em.neof_user(tgt, scenario, model)  

        fbase0 = outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) 
        vartrd = th.ReadDatas(fbase0, varname, ybgn, yend, cann = cann)
        if cann:
            vartrd = vartrd[:,kr]
        else:
            vartrd = vartrd[:,:,kr]

        msktrd = 1 - vartrd[0].mask.astype(float)
        fnameins = cd.datafiles(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM', nlev = 28)
        lon, lat, depth, time, varorg = cd.ReadData3d(fnameins, varname, ybgn, yend)
        varorg = varorg[:,kr]
        varorg = varorg.reshape(-1,12,nk,180,360)
        if cann:
            varorg = np.average(varorg, axis=1, weights = day)

        mskorg = 1 - varorg[0].mask.astype(float)

        area = msktrd * mskorg * np.cos(np.deg2rad(np.array(lat)))[:,np.newaxis]
        vartrdga = np.sum(vartrd.data * area, axis=(-2,-1))/np.sum(area, axis=(-2,-1))
        varorgga = np.sum(varorg.data * area, axis=(-2,-1))/np.sum(area, axis=(-2,-1))

        vartrdrs = np.ma.concatenate([np.mean(vartrd[ybgnr-ybgn:yendr-ybgn+1], axis=0), 
                                      np.mean(vartrd[2041-ybgn:2060-ybgn+1], axis=0), 
                                      np.mean(vartrd[2081-ybgn:2100-ybgn+1], axis=0)])
        varorgrs = np.ma.concatenate([np.mean(varorg[ybgnr-ybgn:yendr-ybgn+1], axis=0), 
                                      np.mean(varorg[2041-ybgn:2060-ybgn+1], axis=0), 
                                      np.mean(varorg[2081-ybgn:2100-ybgn+1], axis=0)])
        
        if nm == 0:
            vartrdgaem = vartrdga[np.newaxis]
            varorggaem = varorgga[np.newaxis]
            vartrdrsem = vartrdrs[np.newaxis]
            varorgrsem = varorgrs[np.newaxis]
        else:
            vartrdgaem = np.vstack((vartrdgaem, vartrdga[np.newaxis]))
            varorggaem = np.vstack((varorggaem, varorgga[np.newaxis]))
            vartrdrsem = np.ma.vstack((vartrdrsem, vartrdrs[np.newaxis]))
            varorgrsem = np.ma.vstack((varorgrsem, varorgrs[np.newaxis]))


if __name__ == '__main__':
    # pass
    for scenario in scenarios:
        for varname in varnames:
    #         pass
            main(tgt, models, scenario, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ybgnt = ybgnt, yendt = yendt, mont = 1, cscl = cscl, cem = cem, clp = clp, lpt = lpt, order=order, coy = coy, ybgnf = ybgnf, yendf = yendf)

