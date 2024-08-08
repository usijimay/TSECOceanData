import os
import sys
import numpy as np
import netCDF4 
import subprocess
import calendar
from memory_profiler import profile
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/'
# import tsec.vfill as vf
import tsec.vfillf90 as vf
import tsec.obsd2mrid as o2m
import tsec.read_msks as rm
sys.path.append(tsdir+"../cmip")
import cmip.cmip_data as cd
import cmip.configulations as cc
import var2d_eof_em_em_out as vout
import tostrnd2thetaosotrnd as tt
import esms_user as em
sys.path.append(tsdir+"../ANL/filter")
import lowpass as lp
sys.path.append(tsdir+"../obs")
import obs.read_ts_module as rts
import obs.read_sst_module as rt
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw

ybgn = 1850; yend = 2100
ybgnt = 1961; yendt = 2020
ybgnp = 1855; yendp = 2030; ycedgp = 5
ybgnr = ybgnt; yendr = yendt
scenario = 'ssp245'
# models = ['ACCESS-CM2', 'CanESM5', 'CNRM-CM6-1', 
#           'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
#           'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
          'IPSL-CM6A-LR', 'MIROC6', 
          'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']

varnames = ['thetao', 'so']
clp = True
lpt = 'butter'; order = 1; coy = 10
ctd = False
tdt = 'linear'
# clpp = True
cout = False
cscl = True

@profile()
def main(models, scenario, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, ybgn = 1850, yend = 2100, ybgnf = 1850, yendf = 2025, ybgnt = 1961, yendt = 2020, cscl = True, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):

    tgt = 'hist'
    # print(ybgnr, yendr)

    nms = np.size(models)        
    nesmem = 0
    for nm in range(nms):
        model = models[nm]
        esms = em.esms_user(scenario, model, ybgn, yend)     
        nesmem += np.size(esms)
    
    renew0 = renew
    ccp00 = ccp0
    clnk0 = clnk
    for year in range(ybgnf, yendf+1):
        outputfile = outputbaseEM(models, scenario, nesmem, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
        if os.path.isfile(outputfile) == False:
            renew0 = True
        inputfile = outputfile.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
        if os.path.isfile(inputfile) == False:
            ccp00 = False
            clnk0 = False            

    outputdir = os.path.dirname(outputfile)
    if os.path.isdir(outputdir) == False:
        os.makedirs(outputdir)            

    if renew0:
        if ccp00 or clnk0:
            for year in range(ybgnf, yendf+1):
                outputfile = outputbaseEM(models, scenario, nesmem, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                inputfile = outputfile.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
                if os.path.isfile(outputfile):
                    subprocess.run('rm '+outputfile, shell=True)                    
                if ccp00:
                    subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
                else:
                    subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
        else:            
            msk = rm.read_mskB()[:52]
            # lono, lato, deptho, varco = rts.ReadProjClim(ybgnr, yendr, varname = varname, version=73, cptn = True, cout = True)
            # varco = o2m.o2md(varco)
        
            # # lono, lato, deptho, varco = rts.ReadProjClim(ybgnr, yendr, varname = varname, version=75, cptn = True)
            # if varname == 'thetao':
            #     lono, lato, sstco = rt.read_COBESST2_clim(ybgnr, yendr)
            #     varco[:,0] = sstco
        
            # msk = rm.read_mskB()[:52]
            # varco = vf.vfill4(varco, lono, lato, msk)
    
    
            lono, lato, deptho, varco = rts.ReadProjClim(ybgnr, yendr, varname = varname, version=73, cptn = True, cmg = True, cout = True)
            # nms = np.size(models)    
            # nesmem = 0
            for nm in range(nms):
                model = models[nm]
                esms = em.esms_user(scenario, model, ybgn, yend)     
                # nesmem += np.size(esms)
                nes = em.neof_user(tgt, scenario, model)  
                print(model, scenario, nes)

                ifegv0, ifscr0, ifptn0, ifclm0 = vout.outputfiles(model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, ycedg = ycedgp)      

                scr = tt.ReadTosTrndExtend(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)
        
                if cscl:
                    fct = tt.ReadScFct(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgnt = ybgnt, yendt = yendt, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)[0]
                    scr = fct * scr

                lon, lat, depth, varcm, trn = tt.Read3dTrnd(tgt, model, scenario, esms, varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)        

                trn = o2m.o2md(trn)            
                # trn = vf.vfill4(trn.reshape(-1,52,180,360), lon, lat, msk).reshape(-1,12,52,180,360)
                trn = vf.vfill(trn.reshape(-1,52,180,360), lon, lat, msk).reshape(-1,12,52,180,360)
                # trn = vf.vfill(trn, lon, lat, msk)
        
                if nm == 0:
                    trnem = [trn]
                    screm = [scr]
                    nesem = np.array([nes])
                else:
                    trnem.append(trn)
                    screm.append(scr)
                    nesem = np.r_[nesem, nes]

            for year in range(ybgnf, yendf+1):
                print(year)
                outputfile = outputbaseEM(models, scenario, nesmem, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                inputfile = outputfile.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
                
                if renew or (os.path.isfile(outputfile) == False):
                    if os.path.isfile(outputfile):
                        subprocess.run('rm '+outputfile, shell=True)
                        
                    if os.path.isfile(inputfile) * ccp0:
                        subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
                    else:
                        if os.path.isfile(inputfile) * clnk:                            
                            subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)                                
                        else:                    
                            for nm in range(nms):
                                var = np.sum((screm[nm][:nesem[nm],year-ybgn]-np.mean(screm[nm][:nesem[nm],ybgnr-ybgn:yendr-ybgn+1], axis=1)).T * trnem[nm].T, axis=-1).T 
                                if nm == 0:
                                    varM = var/nms
                                else:
                                    varM = varM + var/nms

                            varM = varM + varco
                            depth = o2m.depthm()
                            # ncw.write_woa1x1_4d(outputfile, np.arange(12*ybgns[n],12*(yends[n]+1))/12, depth, lon, lat, varM.reshape(-1,28,180,360), varname)    
                            # ncw.write_woa1x1_4d(outputfile, np.arange(1,13), depth, lon, lat, varM.reshape(12,28,180,360), varname)    
                            ncw.write_woa1x1_4d(outputfile, np.arange(1,13), depth, lon, lat, varM.reshape(12,52,180,360), varname)    

                            
def ReadData(fbase0, varname, year, cann = False):

    nc = netCDF4.Dataset(fbase0+str(year), 'r')
    var0 = nc.variables[varname][:]
    if cann:
        var0 = np.average(var0, axis=0, weights = calendar.mdays[1:])
    nc.close()

    return var0

def ReadDatas(fbase0, varname, ybgn, yend, cann = False):
    for year in range(ybgn, yend+1):
        print(year)
        var0 = ReadData(fbase0, varname, year, cann = cann)
        if year == ybgn:
            var = var0[np.newaxis]
        else:
            var = np.ma.vstack((var, var0[np.newaxis]))

    return var

def ReadDataClm(fbase0, varname, ybgn, yend, cann = False):

    var = ReadData(fbase0, varname, ybgn, yend, cann = cann)    
    varc = np.mean(var, axis = 0)
    
    return varc

def ReadDataHav(fbase0, varname, year, cann = False):

    var0 = ReadData(fbase0, varname, year, cann = cann)
    lat = -89.5+np.arange(180)
    msk = 1-var0.mask.astype(np.float)
    var0 = var0.data
    var0[msk == 0.] = 0.
    area = msk * np.cos(np.deg2rad(lat))[:,np.newaxis]
    varga0 = np.sum(var0 * area, axis=(-2,-1))/np.sum(area, axis=(-2,-1))

    return varga0


def outputbaseEM(models, scenario, nesmem, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = 0, cscl = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False):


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



# def ReadDataVav(fbase0, varname, year, cann = False):

#     var0 = ReadData(fbase0, varname, year, cann = cann)
#     lat = -89.5+np.arange(180)
#     msk = 1-var0.mask.astype(np.float)
#     var0 = var0.data
#     var0[msk == 0.] = 0.
#     area = msk * np.cos(np.deg2rad(lat))[:,np.newaxis]
#     varga0 = np.sum(var0 * area, axis=(-2,-1))/np.sum(area, axis=(-2,-1))

#     return varga0


def Plots(varname, ybgn, yend, fbase0 = '/data38/theme-C/usijimay/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2030_r1961-2020.', cann = True):

    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d import Axes3D
    import matplotlib.cm as cm
    import cmocean.cm as cmo
    import cartopy.crs as ccrs
    import cartopy.feature as cfeature
    import matplotlib.ticker as mticker
    import matplotlib.path as mpath
    sys.path.append(tsdir+"../map")    
    import map_cartopy as mc
    import seaborn as sns
    sns.set_theme(style = 'whitegrid', font_scale = 1.)

    if varname == 'sgm':
        sys.path.append(tsdir+"../potential_density")    
        from potential_density.density import Density
        ds = Density()

    dtgts = [0, 200, 400]
    depthm = o2m.depthm()
    deptho = o2m.deptho()
    krm = np.argmin(np.abs(depthm[:,np.newaxis] - dtgts), axis=0)
    kro = np.argmin(np.abs(deptho[:,np.newaxis] - dtgts), axis=0)
    if varname == 'sgm':
        t = ReadDatas(fbase0.replace('varname', 'thetao'), varname, ybgn, yend, cann = cann)[:,krm]
        s = ReadDatas(fbase0.replace('varname', 'so'), varname, ybgn, yend, cann = cann)[:,krm]            
        var = ds.sigma0(t,s)
    else:
        var = ReadDatas(fbase0.replace('varname', varname), varname, ybgn, yend, cann = cann)[:,krm]
    lat = -89.5+np.arange(180)
    msk = 1-var[0].mask.astype(np.float)
    area0 = msk * np.cos(np.deg2rad(lat))[:,np.newaxis]

    if varname == 'sgm':
        # lono, lato, deptho, varo = rts.ReadProj(1950, 2021, varname = varname, version=75, cptn = True, cann = cann)
        lono, lato, deptho, to = rts.ReadProj(1950, 2021, varname = varname, version=73, cptn = True, cann = cann)
        to = to[:,kro]
        lono, lato, deptho, so = rts.ReadProj(1950, 2021, varname = varname, version=73, cptn = True, cann = cann)
        so = so[:,kro]
        varo = ds.sigma0(to,so)
    else:
        lono, lato, deptho, varo = rts.ReadProj(1950, 2021, varname = varname, version=73, cptn = True, cann = cann)
        varo = varo[:,kro]

    varo = vfill.vfill4(varo, lono, lato, msk)        

    if varname == 'thetao':
        lono, lato, ssto = rt.read_COBESST2(1850, 2021, cann = cann)
        ssto = vfill.vfill3(ssto, lono, lato, msk[0])        
        if cann:
            varo[:,0] = ssto[1950-1850:]
            mskso = (1-ssto[0].mask.astype(np.float))*msk[0]
        else:
            varo[:,:,0] = ssto[1950-1850:]
            mskso = (1-ssto[0].mask.astype(np.float))*msk[:,0]

        # mskso = 1-ssto[0].mask.astype(np.float)
        # areaso = mskso * np.cos(np.deg2rad(lat))[:,np.newaxis]        
        # sstgao = np.sum(ssto.data * areaso, axis=(-2,-1))/np.sum(areaso, axis=(-2,-1))   
        sstgao = np.sum(ssto.data * area0[0], axis=(-2,-1))/np.sum(area0[0], axis=(-2,-1))   
    
    # area = msk * np.cos(np.deg2rad(lat))[:,np.newaxis]
    # varga = np.sum(var.data * area, axis=(-2,-1))/np.sum(area, axis=(-2,-1))
    # areao = msko * np.cos(np.deg2rad(lat))[:,np.newaxis]
    # vargao = np.sum(varo.data * areao, axis=(-2,-1))/np.sum(areao, axis=(-2,-1))   
    varga = np.sum(var.data * area0, axis=(-2,-1))/np.sum(area0, axis=(-2,-1))
    vargao = np.sum(varo.data * area0, axis=(-2,-1))/np.sum(area0, axis=(-2,-1))   

    # kr = [0, 6, 11]
    # kr = [0, 9, 12]
    nk = np.size(dtgts)
    # kr = [0, 6, 9]
    model = fbase0[fbase0.find('_Omon')+6:][:5]

    figdir = 'fig/cmip6/'+model+'/ssp245/'+varname+'/EMS/'
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)

    # fbname = os.path.basename(fbase0.replace('varname', varname+'hav-time'))+'png'
    fbname = os.path.basename(fbase0.replace('varname', varname).replace('_tospcsprj', 'hav-time_tospcsprj'))+'png'
    if cann:
        fbname = fbname.replace('_Omon', '_Oann')

    pngfile = figdir + fbname
    print(pngfile)
    fig = plt.figure(figsize = (6, 6))
    # ax = fig.subplots(1,3)        
    ax = fig.subplots(3)        

    for n in range(nk):       
        if (varname == 'thetao')*(dtgts[n] < 10.):
            # ax[n].plot(np.arange(1850, 2021+1), sstgao[:], '--', color = cm.viridis(n/(nk-1)))
            # ax[n].plot(np.arange(1850, 2021+1), sstgao[:], '--', color = 'r')
            ax[n].plot(np.arange(1850, 2021+1), sstgao[:], 'g')
        else:
            # ax[n].plot(np.arange(1950, 2021+1), vargao[:,kr[n]], '--', color = cm.viridis(n/(nk-1)))
            # ax[n].plot(np.arange(1950, 2021+1), vargao[:,kr[n]], '--', color = 'r')
            # ax[n].plot(np.arange(1950, 2021+1), vargao[:,n], '--', color = 'r')
            ax[n].plot(np.arange(1950, 2021+1), vargao[:,n], 'g')

        # ax[n].plot(np.arange(ybgn, yend+1), varga[:,kr[n]], color = cm.viridis(n/(nk-1)), label = str(int(deptho[kr[n]])))
        # ax[n].plot(np.arange(ybgn, yend+1), varga[:,n], color = 'b', label = str(int(deptho[kr[n]])))
        ax[n].plot(np.arange(ybgn, yend+1), varga[:,n], 'r', label = str(int(dtgts[n])))
        ax[n].set_xlim(ybgn, yend)
        if np.mod(yend-ybgn, 6) == 0.:
            ax[n].set_xticks(np.linspace(ybgn, yend, 7))            
        if varname == 'thetao':
            if dtgts[n] == 0.:
                ymin = 17.5; ymax = 19.0; yint = 4
            elif dtgts[n] == 200.:
                ymin = 11.5; ymax = 12.1; yint = 4
            elif dtgts[n] == 400.:
                ymin = 8.3; ymax = 8.6; yint = 4
        elif varname == 'so':
            if dtgts[n] == 0.:
                ymin = 34.50; ymax = 34.65; yint = 4                
            elif dtgts[n] == 200.:
                ymin = 34.96; ymax = 35.02; yint = 4
            elif dtgts[n] == 400.:
                ymin = 34.74; ymax = 34.77; yint = 4
        elif varname == 'sgm':
            if dtgts[n] == 0.:
                ymin = 24.2; ymax = 24.6; yint = 3
            elif dtgts[n] == 200.:
                ymin = 26.35; ymax = 26.5; yint = 4
            elif dtgts[n] == 400.:
                ymin = 26.90; ymax = 26.95; yint = 6

        ax[n].set_ylim(ymin, ymax)
        ax[n].set_yticks(np.linspace(ymin, ymax, yint))

        # ax[n].legend()
    plt.tight_layout()
    plt.savefig(pngfile)

    pngfile = pngfile.replace('.png', '_1985-2014.png')
    lonticks = np.linspace(0, 360, 3); latticks = np.linspace(-90, 90, 3)
    zticks = dtgts[::-1]

    varf = np.ma.array([np.mean(varo[1985-1950:2015-1950], axis=0), np.mean(var[1985-ybgn:2015-ybgn], axis=0)])
    varf = np.ma.vstack((varf, varf[1:2]-varf[0:1]))
    if varname == 'thetao':
        # vrs = [[0,30,7],[0,30,7],[-.4,.4,5]]
        vrs = [[0,30,7],[0,30,7],[-.8,.8,5]]
        cmaps = [cmo.thermal, cmo.thermal, cmo.balance]
    else:
        # vrs = [[33.5,35.5,5],[33.5,35.5,5],[-.4,.4,5]]
        vrs = [[32.5,36.5,5],[32.5,36.5,5],[-.2,.2,5]]
        cmaps = [cmo.haline, cmo.haline, cmo.balance]
    MapTrndobsDev(pngfile, lono, lato, dtgts, varf, vr = vrs, lonticks = lonticks, latticks = latticks, zticks = zticks, cmaps = cmaps)

    pngfile = pngfile.replace('_1985-2014', '_1991-2020-1961-1990')
    varf = np.ma.array([np.mean(varo[1991-1950:2021-1950], axis=0)[kr] - np.mean(varo[1961-1950:1991-1950], axis=0)[kr], 
                        np.mean( var[1991-ybgn:2021-ybgn], axis=0)[kr] - np.mean( var[1961-ybgn:1991-ybgn], axis=0)[kr]])
    varf = np.ma.vstack((varf, varf[1:2]-varf[0:1]))
    if varname == 'thetao':
        # vrs = [[-.8,.8,5],[-.8,.8,5],[-.4,.4,5]]
        vrs = [[-.8,.8,5],[-.8,.8,5],[-.8,.8,5]]
        cmaps = [cmo.balance, cmo.balance, cmo.balance]
    else:
        # varf = 1.e1 * varf
        # vrs = [[-2,2,5],[-2,2,5],[-2,2,5]]
        varf = varf
        vrs = [[-.2,.2,5],[-.2,.2,5],[-.2,.2,5]]
        cmaps = [cmo.balance, cmo.balance, cmo.balance]

    MapTrndobsDev(pngfile, lono, lato, deptho[kr], varf, vr = vrs, lonticks = lonticks, latticks = latticks, zticks = zticks, cmaps = cmaps)

    if varname == 'thetao':
        pngfile = pngfile.replace(varname, 'tos')
        varf = varf[:,0]
        cmaps = [cmo.balance, cmo.balance, cmo.balance]
        mc.surface_map_mc_ctp(pngfile, lono, lato, varf, 1, 3, vr=vrs, cmap = cmaps, fsizex = 11, fsizey = 3)


        # pngfile = pngfile.replace('_1991-2020-1961-1990', '_1850-1900-1995-2014').replace(varname, 'tos')
        pngfile = pngfile.replace('_1991-2020-1961-1990', '_1850-1900-1961-2020').replace(varname, 'tos')
        varf = np.ma.array([np.mean(ssto[1850-1850:1901-1850], axis=0) - np.mean(ssto[1961-1850:2020-1850], axis=0), 
                            np.mean(var[1850-ybgn:1901-ybgn,0], axis=0) - np.mean(var[1961-ybgn:2020-ybgn,0], axis=0)])
        # pngfile = pngfile.replace('_1991-2020-1961-1990', '_1850-1900-1995-2014').replace(varname, 'tos')
        # varf = np.ma.array([np.mean(ssto[1850-1850:1901-1850], axis=0) - np.mean(ssto[1995-1850:2015-1850], axis=0), 
        #                     np.mean(var[1850-ybgn:1901-ybgn,0], axis=0) - np.mean(var[1995-ybgn:2015-ybgn,0], axis=0)])
        print(pngfile)
        varf = np.ma.vstack((varf, varf[1:2]-varf[0:1]))
        vrs = [[-.8,.8,5],[-.8,.8,5],[-.8,.8,5]]
        cmaps = [cmo.balance, cmo.balance, cmo.balance]
        mc.surface_map_mc_ctp(pngfile, lono, lato, varf, 1, 3, vr=vrs, cmap = cmaps, fsizex = 11, fsizey = 3)

        msk = 1-varf[-1].mask.astype(float)
        area = np.cos(np.deg2rad(lato))[:,np.newaxis] * msk
        print(np.sum(varf[-1]*area)/np.sum(area))
        
    if varname == 'sgm':
        ybgnr = 1961; yendr = 2020
        sgmt = ds.sigma0(t[ybgnr-ybgn:yendr+1-ybgn],np.mean(s[ybgnr-ybgn:yendr+1-ybgn], axis=0)) 
        sgmt = sgmt - np.mean(sgmt, axis=0)
        sgms = ds.sigma0(np.mean(t[ybgnr-ybgn:yendr+1-ybgn], axis=0), s[ybgnr-ybgn:yendr+1-ybgn])
        sgms = sgms - np.mean(sgms, axis=0)

        varf = np.ma.array([np.var(t[ybgnr-ybgn:yendr+1-ybgn], axis=0)/np.var(to[ybgnr-1950:yendr+1-1950], axis=0), 
                            np.var(s[ybgnr-ybgn:yendr+1-ybgn], axis=0)/np.var(so[ybgnr-1950:yendr+1-1950], axis=0), 
                            np.var(var[ybgnr-ybgn:yendr+1-ybgn], axis=0)/np.var(varo[ybgnr-1950:yendr+1-1950], axis=0)])
        labels = np.array([['t (0 m)', 't (200 m)', 't (400 m)'], 
                           ['s (0 m)', 's (200 m)', 's (400 m)'], 
                           ['sgm (0 m)', 'sgm (200 m)', 'sgm (400 m)']])
        #  varf = np.ma.vstack((varf, 1 - np.sum(varf, axis=0)[np.newaxis]))
        varf = varf.transpose(1,0,2,3)

        pngfile = pngfile.replace('_1991-2020-1961-1990', '_'+str(ybgnr)+'-'+str(yendr)).replace('sgmhav-time', 'rtssgmvarobs')
        mc.surface_map_mc_ctp(pngfile, lono, lato, varf.reshape(-1,180,360), 3, 3, vr= [-2,2,5], cmap = cmo.balance, fsizex = 16, fsizey = 8, sngl_cbar = True, labels = labels.T.reshape(-1))


        varf = np.ma.array([np.var(var[ybgnr-ybgn:yendr+1-ybgn], axis=0)/np.var(varo[ybgnr-1950:yendr+1-1950], axis=0), 
                            np.var(sgmt, axis=0)/np.var(varo[ybgnr-1950:yendr+1-1950], axis=0), 
                            np.var(sgms, axis=0)/np.var(varo[ybgnr-1950:yendr+1-1950], axis=0), 
                            2*np.mean(sgmt*sgms, axis=0)/np.var(varo[ybgnr-1950:yendr+1-1950], axis=0)])
        varf = varf.transpose(1,0,2,3)

        labels = np.array([['sgm (0 m)', 'sgm (200 m)', 'sgm (400 m)'],
                           ['t (0 m)', 't (200 m)', 't (400 m)'], 
                           ['s (0 m)', 's (200 m)', 's (400 m)'], 
                           ['ts (0 m)', 'ts (200 m)', 'ts (400 m)']])

        pngfile = pngfile.replace('rtsgmvarobs', 'rsgmtsvarobs')
        mc.surface_map_mc_ctp(pngfile, lono, lato, varf.reshape(-1,180,360), 3, 4, vr= [-2,2,5], cmap = cmo.balance, fsizex = 16, fsizey = 8, sngl_cbar = True, labels = labels.T.reshape(-1))


        varf = np.ma.array([np.var(sgmt, axis=0)/np.var(var[ybgnr-ybgn:yendr+1-ybgn], axis=0), 
                            np.var(sgms, axis=0)/np.var(var[ybgnr-ybgn:yendr+1-ybgn], axis=0), 
                            2*np.mean(sgmt*sgms, axis=0)/np.var(var[ybgnr-ybgn:yendr+1-ybgn], axis=0)])

        varf = np.ma.vstack((varf, 1 - np.sum(varf, axis=0)[np.newaxis]))
        varf = varf.transpose(1,0,2,3)

        pngfile = pngfile.replace('rsgmtsvarobs', 'rsgmvarts')

        mc.surface_map_mc_ctp(pngfile, lono, lato, varf.reshape(-1,180,360), 3, 4, vr= [-2,2,5], cmap = cmo.balance, fsizex = 16, fsizey = 8, sngl_cbar = True)


        varf = np.ma.array([np.var(var[ybgnr-ybgn:yendr+1-ybgn], axis=0), 
                            np.var(varo[ybgnr-1950:yendr+1-1950], axis=0)])

        labels = np.array([['Trend (0 m)', 'Trend (200 m)', 'Trend (400 m)'],
                           ['Obs (0 m)', 'Obs (200 m)', 'Obs (400 m)']])

        varf = varf.transpose(1,0,2,3)

        level = np.r_[0, 10 ** ((np.arange(-5*4,-1*4)+1)/4)]
        vticklabel = np.tile(' ', np.size(level)).astype(object)
        vticklabel[0] = '0'
        vticklabel[4] = '1.e-4'
        vticklabel[8] = '1.e-3'
        vticklabel[12] = '1.e-2'
        vticklabel[16] = '1.e-1'
        
        pngfile = pngfile.replace('rsgmvarts', 'sgmvarobs')
        mc.surface_map_mc_ctp(pngfile, lono, lato, varf.reshape(-1,180,360), 3, 2, level= level, vticklabel = vticklabel, cmap = cmo.amp, fsizex = 8, fsizey = 8, sngl_cbar = True, labels = labels.T.reshape(-1))





def MapTrndobsDev(pngfile, lon, lat, depth, varf, vr = [], lonticks = [], latticks = [], zticks = [], elev=20, azim=-70, cmaps = [], rt = 10):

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

    km = np.size(depth)

    fig = plt.figure(figsize = (6, 3))
    ax = fig.subplots(1, 3, subplot_kw = dict(projection = '3d'))
    for n in range(3):
        if np.size(np.shape(vr)) > 1:
            vr0 = vr[n]
        else:
            vr0 = vr.copy()

        ax[n].view_init(elev=elev, azim=azim)
        ax[n].set_xlim(lonticks[0], lonticks[-1])
        ax[n].set_xticks(lonticks)
        ax[n].set_ylim(latticks[0], latticks[-1])
        ax[n].set_yticks(latticks)
        ax[n].set_zlim(zticks[0], zticks[-1])  
        ax[n].set_zticks(zticks)
    
        for k in range(km):
            ax[n].contourf(lon, lat, np.zeros_like(varf[n][k].data), [-1.5, -0.5, 0.5, 1.5], cmap = cm.bwr, zdir = 'z', offset = depth[k])
        
            # image = ax[n].contourf(lon, lat, varf[n][k], np.linspace(vr0[0], vr0[1], (vr0[2]-1)*rt+1), cmap = cmaps[n], zdir = 'z', offset = depth[k])
            image = ax[n].contourf(lon, lat, np.minimum(np.maximum(varf[n][k], vr0[0]), vr0[1]), np.linspace(vr0[0], vr0[1], (vr0[2]-1)*rt+1), cmap = cmaps[n], zdir = 'z', offset = depth[k])
        vticks = np.linspace(vr0[0], vr0[1], vr0[2])        
        cbar = plt.colorbar(image, ax = ax[n], orientation = 'horizontal', ticks = vticks)
    plt.tight_layout()
    plt.savefig(pngfile)
    print(pngfile)

            


if __name__ == '__main__':
    for varname in varnames:
        pass
        # main(models, scenario, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ybgnt = ybgnt, yendt = yendt, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy)


