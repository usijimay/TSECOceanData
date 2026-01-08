import os
import sys
import numpy as np
import netCDF4 
import subprocess
import calendar
from memory_profiler import profile
pldir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(pldir+"../machine")
import varsrv
sys.path.append(pldir+"../tsec")
import trndeof2trndclm_hist as th
# import tsec.vfill as vf
import tsec.vfillf90 as vf
import tsec.obsd2mrid as o2m
import tsec.read_msks as rm
sys.path.append(pldir+"../cmip")
import cmip.cmip_data as cd
import cmip.configulations as cc
import esms_user as em
import var2d_eof_em_em_out as vout
import tostrnd2thetaosotrnd as tt
sys.path.append(pldir+"../io_interface")
import io_interface.nc_write as ncw
sys.path.append(pldir+"../ANL/filter")
import lowpass as lp
from scipy.interpolate import interp1d
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import cmocean.cm as cmo
import matplotlib.gridspec as gridspec
import seaborn as sns
sns.set_theme(style = 'whitegrid', font_scale = 1.)

ybgn = 1850; yend = 2100

def main(ybgn, yend):

    day = calendar.mdays[1:]    
    mn = 'EMS09'
    thist = data_hist(ybgn, 2025)
    
    model9 = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    ts585 = data_ssp('ssps', model9, 'ssp585', 1995, 2100, cscl = True, cem = True, mn = mn)    

    model10 = np.r_[np.array(model9).astype(object), np.array([mn]).astype(object)]
    nms = np.size(model10)
    tas585 = data_tasgm_ssp585(model10, 1961, 2100)
    # tasnat = data_tasgm_hstnat(201, 210, 1961, 2014, retry = False)
    tasnat = data_tasgm_hstnat(201, 207, 1961, 2014, retry = True)        
    nnat = np.shape(tasnat)[0]
    
    cols = {}    
    for nm in range(np.size(model10)):
        model = model10[nm]
        cols[model] = cm.viridis(nm/9)

    models = model10    
    figdir = 'fig/MIZUTA20251129/'
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)

    fontsize = 10
    plt.rcParams['font.size'] = fontsize

    ylims = np.arange(-0.5,4.51, 0.5)
    ylims = np.arange(-1.,5.1, 1.)                    

    # ybgnrf = 1961; yendrf = 2020
    ybgnrf = 1850; yendrf = 1899
    xxe = np.arange(1961,2101)
    xxn = np.arange(1961,2015)    
    
    pngfile = figdir+'tostasga_ssp585_WM.png'
    print(pngfile)
    fig = plt.figure(figsize=(8,6))
    ax = fig.add_subplot(111)    
    xx = 0.5+np.arange(ybgn, 2026)
    yy = np.average((thist-np.mean(thist[ybgnrf-ybgn:yendrf-ybgn+1], axis=0)), axis=1, weights=day)    
    ax.plot(xx[:-5], 1.42*yy[:-5], "--", color = 'k', linewidth=2)
    # ax.plot(xx[:-5], 1.00*yy[:-5], "--", color = 'k', linewidth=1, alpha = 0.25)    
    a = (0.5+np.arange(5))/5
    yy0 = thist-np.mean(thist[ybgnrf-ybgn:yendrf-ybgn+1], axis=0)
    yr  = np.mean(yy0.reshape(-1,12)[1995-ybgn:2014+1-ybgn], axis=0)
    yy0 = yy.copy()
    xx  = 0.5+np.arange(1995, yend+1)

    for model in models:
        yf = np.average((ts585[model]-np.mean(ts585[model][:20], axis=0)+yr), axis=1, weights=day)                
        ytr = yy0[(2021-ybgn):(2026-ybgn)]*(1-a) + yf[(2021-1995):(2026-1995)]*a
        yy = np.r_[ytr, yf[(2026-1995):]]
        ax.plot(xx[(2021-1995):], 1.42*yy, "--", color = cols[model], linewidth=0.5)

        # yye = tas585[model]-np.mean(tas585[model][ybgnrf-1961:2020-1961+1])
        yye = tas585[model]-np.mean(tasnat)
        ax.plot(xxe, yye, color = cols[model], linewidth=0.5, label = model[:2])            

        if model == models[0]:
            yym   = yy/nms
            yyem  = yye/nms            
        else:
            yym  += yy/nms
            yyem += yye/nms                    

    for n in range(nnat):
        yyn = tasnat[n]-np.mean(tasnat)
        ax.plot(xxn, yyn, ':k', linewidth=0.5)
        if n == 0:
            yynm  = yyn/nnat
        else:
            yynm += yyn/nnat
            
    ax.plot(xx[(2021-1995):], 1.42*yy, '--', color = 'k', linewidth=2)
    # ax.plot(xx[(2021-1995):], 1.00*yy, '--', color = 'k', linewidth=1, alpha = 0.25)
    ax.plot(xxe, yyem, 'k', linewidth=2, label = "MM")
    ax.plot(xxn, yynm, ':k', linewidth=2, label = "NW")    
    ax.legend(ncol=3, loc="lower right", bbox_to_anchor=(0.99,0.01), handlelength=1, labelspacing = 0.25, columnspacing=1., handletextpad = 0.5)
    ax.set_xlim(1850, 2100)
    ax.set_xticks(np.arange(1850, 2101, 50))
    ax.set_ylim(ylims[0], ylims[-1])
    ax.set_yticks(ylims)        
    plt.tight_layout()
    plt.savefig(pngfile)    
    plt.close()


    # nrm = 30
    nrm = 20    
    wm = np.zeros(2100-nrm-2021+1)    
    wm2 = np.zeros(2100-nrm-2021+1)
    wme = np.zeros(2100-nrm-2021+1)
    wme2 = np.zeros(2100-nrm-2021+1)            
    for year in range(2021, 2100-nrm+1):
        wm[year-2021]  = 1.42*(np.mean(yym[year-2021:year-2021+nrm]) - np.mean(yy0[:50]))
        wm2[year-2021] = 1.42*(np.mean(yym[year-2021:year-2021+nrm]) - np.mean(yy0[1995-ybgn:2015-ybgn]))
        
        wme[year-2021]  = np.mean(yyem[year-1961:year-1961+nrm])
        wme2[year-2021] = np.mean(yyem[year-1961:year-1961+nrm]) - np.mean(yyem[1995-1961:2015-1961])

    wmr = np.zeros(2100-2021+1)    
    for year in range(2021, 2100+1):        
        wmr[year-2021] = 1.42*(yym[year-2021] - np.mean(yy0[:50]))
        
    y20 = 2021+np.argmin(np.abs(wm-2.0))+nrm/2
    y30 = 2021+np.argmin(np.abs(wm-3.0))+nrm/2
    y40 = 2021+np.argmin(np.abs(wm-4.0))+nrm/2
    print("y20=", y20, " y30=", y30, " y40=", y40)
    
    y20h = 2021+np.argmin(np.abs(wm2-2.0+0.85))+nrm/2
    y30h = 2021+np.argmin(np.abs(wm2-3.0+0.85))+nrm/2
    y40h = 2021+np.argmin(np.abs(wm2-4.0+0.85))+nrm/2
    print("y20h=", y20h, " y30h=", y30h, " y40h=", y40h)
    
    y20r = 2021+np.argmin(np.abs(wmr-2.0))
    y30r = 2021+np.argmin(np.abs(wmr-3.0))
    y40r = 2021+np.argmin(np.abs(wmr-4.0))
    print("y20r=", y20r, " y30r=", y30r, " y40r=", y40r)

    
    y20e = 2021+np.argmin(np.abs(wme-2.0))+nrm/2
    y30e = 2021+np.argmin(np.abs(wme-3.0))+nrm/2
    y40e = 2021+np.argmin(np.abs(wme-4.0))+nrm/2
    print("y20e=", y20e, " y30e=", y30e, " y40e=", y40e)
    
    y20eh = 2021+np.argmin(np.abs(wme2-2.0+0.85))+nrm/2
    y30eh = 2021+np.argmin(np.abs(wme2-3.0+0.85))+nrm/2
    y40eh = 2021+np.argmin(np.abs(wme2-4.0+0.85))+nrm/2     
    print("y20eh=", y20eh, " y30eh=", y30eh, " y40eh=", y40eh)
    
def data_hist(ybgn, yend, fbase0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/thetao_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'):

    lon = 0.5+np.arange(360)
    lat = np.arange(-89.5, 90.5)    
    msk = rm.read_mskB()[0]
    area0 = np.cos(np.deg2rad(lat))[:,np.newaxis]*msk
    for year in range(ybgn, yend+1):        
        var0 = ReadData(fbase0, 'thetao', year)
        tga0 = np.sum(var0.data*area0, axis=(-2,-1))/np.sum(area0, axis=(-2,-1))
        if year == ybgn:
            tga = tga0[np.newaxis]
        else:
            tga = np.vstack((tga, tga0[np.newaxis]))

    return tga



def data_ssp(tgt, models, scenario, ybgn, yend, varname = 'thetao', ybgnr = 1995, yendr = 2014, ycedgp = 5, ybgnp = 1995, yendp = 2095, cscl = True, ctd = False, tdt = 'linear', clp = True, lpt = 'butter', order=1, coy = 10, cem = False, mn = 'MMM'):

    lon = 0.5+np.arange(360)
    lat = np.arange(-89.5, 90.5)        
    msk = rm.read_mskB()[0]
    nms = np.size(models)    
    area = np.cos(np.deg2rad(lat)[:,np.newaxis])*msk
    nesmem = 0
    tgas = dict()
    tgasm = 0.
    
    for nm in range(nms):
        model = models[nm]
        esms = em.esms_user(scenario, model, ybgn, yend)     
        nesmem += np.size(esms)
        nes = em.neof_user(tgt, scenario, model)  
        
        print(model, scenario, np.size(esms), nes)      
        fbasename = outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = False, clp = clp, lpt = lpt, order=order, coy = coy) 
        fbasenamescl = outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy)

        scr = tt.ReadTosTrndExtend(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)
        if cscl:
            fct = tt.ReadScFct(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)[0]
            
        lon, lat, depth, varcm, trn = tt.Read3dTrnd(tgt, model, scenario, esms, varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)

        trn = trn[:,:,0]
        trn = vf.vfill(trn.reshape(-1,180,360), lon, lat, msk).reshape(-1,12,180,360)
        tgm = np.sum(trn.data*area, axis=(-2,-1))/np.sum(area)

        scr = scr[:nes,ybgn-1850:yend+1-1850].transpose(1,0,2)-np.mean(scr[:nes,ybgnr-1850:yendr-1850+1], axis=1)
        tga = np.sum(scr * tgm, axis=1)        
        if cscl:
            tgas[model] = fct*tga
        else:
            tgas[model] = tga

        if cem:
            tgasm += tgas[model]/nms

    if cem:
        tgas[mn] = tgasm
            
    return tgas

def data_tasgm_ssp585(models, ybgn, yend, fdir = "/data06//theme-C/Glb/v2410/"):

    day = calendar.mdays[1:]        
    lst = {"EM": "201", "AC": "202", "CA": "203", "CE": "204", "CN": "205", "IP": "206", "MI": "207", "MP": "208", "MR": "209", "UK": "210"}
    tasgm = {}
    for model in models:
        ma = model[:2].upper()
        for year in range(ybgn, yend+1):
            if year < 2021:
                expid = "HCE_historical_"+lst[ma]
            else:
                expid = "HCE_ssp585_"+ma+'_v00_'+lst[ma]

            for mon in range(1,13):
                filename = fdir + expid + '/d_monit_a_nc/'+str(year)+str(mon).zfill(2)+'/sfc_avr_mon.nc'
                nc = netCDF4.Dataset(filename, 'r')
                tas0 = nc.variables['ta'][:]
                if mon == 1:
                    tasann  = tas0 * calendar.monthlen(year,mon)
                else:
                    tasann += tas0 * calendar.monthlen(year,mon)

            lon = nc.variables['lon'][:]
            lat = nc.variables['lat'][:]
            if calendar.isleap(year):
                tasann = tasann/366
            else:
                tasann = tasann/365

            late = np.r_[-90, 0.5*(lat[1:]+lat[:-1]), 90]
            # area = np.cos(np.deg2rad(lat))[:,np.newaxis] * np.ones_like(lon)            
            area = (np.deg2rad(np.diff(late))*np.cos(np.deg2rad(lat)))[:,np.newaxis] * np.ones_like(lon)
            tasgm0 = np.sum(tasann * area, axis=(-2,-1))/np.sum(area, axis=(-2,-1))            
            if year == ybgn:
                tasgmy = tasgm0
            else:
                tasgmy = np.r_[tasgmy, tasgm0]
        tasgm[model] = tasgmy

    return tasgm


def data_tasgm_hstnat(vbgn, vend, ybgn, yend, fdir = "data/", retry = True):

    for vr in range(vbgn, vend+1):
        if retry:
            expid = 'HCE_hist-nat_retry_'+str(round(vr)).zfill(3)
        else:
            expid = 'HCE_hist-nat_'+str(round(vr)).zfill(3)            
            
        fname = fdir+expid+'_tasgm_'+str(ybgn)+'-'+str(yend)+'.txt'
        tasgm0 = np.fromfile(fname, '<f')
        if vr == vbgn:
            tasgm = tasgm0[np.newaxis]
        else:
            tasgm = np.vstack((tasgm, tasgm0[np.newaxis]))

    return tasgm


def outputbase(model, scenario, esms, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = 0, cscl = False, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False):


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


def ReadData(fbase0, varname, year):

    nc = netCDF4.Dataset(fbase0+str(year), 'r')
    var0 = nc.variables[varname][:,0]
    nc.close()

    return var0

if __name__ == '__main__':
    main(ybgn, yend)

