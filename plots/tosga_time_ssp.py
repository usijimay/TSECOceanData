import os
import sys
import numpy as np
import netCDF4 
import subprocess
import calendar
from memory_profiler import profile
pldir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(pldir+'.')
import figconf as ff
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

ybgn = 1960; yend = 2100

dpi = None
# dpi = 900
nf = 12

def main(ybgn, yend, dpi = None, nf = 12):

    figdir = ff.figdir(dpi = dpi)

    
    day = calendar.mdays[1:]    
    mn = 'MMM'
    thist = data_hist(ybgn, 2025)

    model6 = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
              'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']    
    # ts126 = data_ssp('ssps', model6, 'ssp126', 1995, 2100, cscl = False, cem = False)
    # ts245 = data_ssp('ssps', model6, 'ssp245', 1995, 2100, cscl = False, cem = False)
    ts126 = data_ssp('ssps', model6, 'ssp126', 1995, 2100, cscl = False, cem = True, mn = mn)
    ts245 = data_ssp('ssps', model6, 'ssp245', 1995, 2100, cscl = False, cem = True, mn = mn)    
    
    model9 = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    ts585 = data_ssp('ssps', model9, 'ssp585', 1995, 2100, cscl = True, cem = True, mn = mn)    

    model10 = np.r_[np.array(model9).astype(object), np.array([mn]).astype(object)]
    
    cols = {}    
    for nm in range(np.size(model10)):
        model = model10[nm]
        cols[model] = cm.viridis(nm/9)

    # figdir = 'fig/20250919/'
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)

    nlcols = [2,2,3]
    fontsize = 10
    plt.rcParams['font.size'] = fontsize
    plt.rcParams["axes.titlesize"]  = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"]  = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    
    
    # pngfile = figdir+'fig15.png'
    pngfile = figdir+'fig'+str(nf)+'.png'        
    print(pngfile)
    fig = plt.figure(figsize=(8,6), constrained_layout=True)
    gs = gridspec.GridSpec(3, 2, width_ratios=[3, 1], figure=fig)
    for n in range(3):            
        ax = fig.add_subplot(gs[n,0])    
        xx = 0.5+np.arange(ybgn, 2026)
        yy = np.average((thist-np.mean(thist[1961-ybgn:2020-ybgn+1], axis=0)), axis=1, weights=day)
        ax.plot(xx[:-5], yy[:-5], color = 'k', linewidth=2)
        a = (0.5+np.arange(5))/5
        yy0 = thist-np.mean(thist[1961-ybgn:2020-ybgn+1], axis=0)
        yr  = np.mean(yy0.reshape(-1,12)[1995-ybgn:2014+1-ybgn], axis=0)
        yy0 = yy.copy()
        xx  = 0.5+np.arange(1995, yend+1)
        if n == 2:
            models = model10
        else:
            models = model6            
        for model in models:
            if n == 0:
                ylims = np.arange(-0.5,1.51, 0.5)
                yf = np.average((ts126[model]-np.mean(ts126[model][:20], axis=0)+yr), axis=1, weights=day)
            elif n == 1:
                ylims = np.arange(-0.5,2.51, 0.5)                
                yf = np.average((ts245[model]-np.mean(ts245[model][:20], axis=0)+yr), axis=1, weights=day)
            elif n == 2:
                ylims = np.arange(-0.5,3.51, 0.5)                
                yf = np.average((ts585[model]-np.mean(ts585[model][:20], axis=0)+yr), axis=1, weights=day)
                
            ytr = yy0[(2021-ybgn):(2026-ybgn)]*(1-a) + yf[(2021-1995):(2026-1995)]*a
            yy = np.r_[ytr, yf[(2026-1995):]]
            ax.plot(xx[(2021-1995):], yy, color = cols[model], linewidth=2, label = model[:2])      
            ax.legend(ncol=nlcols[n], loc="upper left", bbox_to_anchor=(0.05,1.02), handlelength=1, labelspacing = 0.25, columnspacing=1., handletextpad = 0.5)
        ax.text(1961, 0.02*ylims[0]+0.98*ylims[-1], '('+chr(ord('a')+2*n)+')', ha = 'left', va = 'top')        
        ax.set_xlim(1960, 2100)
        ax.set_xticks(np.arange(1960, 2101, 20))
        if n < 2:
            ax.tick_params(labelbottom=False)         
        ax.set_ylim(ylims[0], ylims[-1])
        ax.set_yticks(ylims)
        ax.text(-0.05, 1.05, r"[${}^\circ {\rm C}$]", transform=ax.transAxes, ha='center', va = 'bottom')
        
        ax = fig.add_subplot(gs[n,1])    
        xx = 0.5+np.arange(ybgn, 2026)
        yy = np.average((thist-np.mean(thist[1961-ybgn:2020-ybgn+1], axis=0)), axis=1, weights=day)
        # ax.plot(xx, yy, '--k', linewidth=2)
        # ax.plot(xx[:-5], yy[:-5], 'k', linewidth=2)
        # a = (0.5+np.arange(5))/5        
        xxi = np.arange(2019.5, 2025.6, 0.5)
        yyi = interp1d(xx[-7:], yy[-7:])(xxi) 
        ax.plot(xxi[:4], yyi[:4], 'k', linewidth=2)
        ax.plot(xxi[3:], yyi[3:], '--k', linewidth=2)        
        a = np.arange(10)/10
        yy0 = thist-np.mean(thist[1961-ybgn:2020-ybgn+1], axis=0)
        yr  = np.mean(yy0.reshape(-1,12)[1995-ybgn:2014+1-ybgn], axis=0)
        yy0 = yy.copy()
        xx  = 0.5+np.arange(1995, yend+1)
        yyi0 = yyi[3:]
        model = 'MRI-ESM2-0'
        if n == 0:
            yf = np.average((ts126[model]-np.mean(ts126[model][:20], axis=0)+yr), axis=1, weights=day)
        elif n == 1:
            yf = np.average((ts245[model]-np.mean(ts245[model][:20], axis=0)+yr), axis=1, weights=day)
        elif n == 2:                
            yf = np.average((ts585[model]-np.mean(ts585[model][:20], axis=0)+yr), axis=1, weights=day)   

        ax.plot(xx[:(2026-1995+1)], yf[:(2026-1995+1)], '--', color = cols[model], linewidth=2)
        
        # ytr = yy0[(2021-ybgn):(2026-ybgn)]*(1-a) + yf[(2021-1995):(2026-1995)]*a
        # yy = np.r_[ytr, yf[(2026-1995):]]        
        # ax.plot(xx[(2021-1995):], yy, color = cols[model], linewidth=2)
        xxi = np.arange(2021, 2100.6, 0.5)
        ytr = yyi0*(1-a) + interp1d(xx,yf)(xxi[:10])*a
        yyi = np.r_[ytr, interp1d(xx,yf)(xxi[10:])]   
        ax.plot(xxi, yyi, color = cols[model], linewidth=2)

        ax.text(0.98*2020+0.02*2026, 0.02*0.35+0.98*0.55, '('+chr(ord('a')+2*n+1)+')', ha = 'left', va = 'top')            
        ax.set_xlim(2020, 2026)
        ax.set_xticks(np.arange(2020, 2026.1, 2))
        if n < 2:
            ax.tick_params(labelbottom=False) 
        ax.set_ylim(0.35, 0.55)
        ax.set_yticks(np.arange(0.35, 0.551, 0.1))
        ax.text(-0.18, 1.05, r"[${}^\circ {\rm C}$]", transform=ax.transAxes, ha='center', va = 'bottom')
            
    plt.tight_layout()
    # fig.subplots_adjust(top=0.96, bottom=0.06, left = 0.06, right=0.85, hspace = 0.2, wspace=0.25)    
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)    
    plt.close()
    
    
    # pngfile = figdir+'fig14.png'
    # print(pngfile)
    # fig, ax = plt.subplots(figsize=(8,5))
    # xx = np.arange(ybgn, 2026)
    # yy = np.average((thist-np.mean(thist[1961-ybgn:2020-ybgn+1], axis=0)), axis=1, weights=day)
    # ax.plot(xx, yy, color = 'k', linewidth=0.5)
    # ax.plot(xx[:-5], yy[:-5], color = 'k', linewidth=2)
    # a = (0.5+np.arange(5))/5
    # yy0 = thist-np.mean(thist[1961-ybgn:2020-ybgn+1], axis=0)
    # yr  = np.mean(yy0.reshape(-1,12)[1995-ybgn:2014+1-ybgn], axis=0)
    # yy0 = yy.copy()
    # xx  = np.arange(1995, yend+1)

    # model = mn
    # yf = np.average((ts126[model]-np.mean(ts126[model][:20], axis=0)+yr), axis=1, weights=day)
    # ax.plot(xx[:(2025-1995+1)], yf[:(2025-1995+1)], color = cols[model], linewidth=0.5)
    
    # ytr = yy0[(2021-ybgn):(2026-ybgn)]*(1-a) + yf[(2021-1995):(2026-1995)]*a
    # yy = np.r_[ytr, yf[(2026-1995):]]
    # ax.plot(xx[(2021-1995):], yy, color = cols[model], linewidth=0.5)        
    
    # yf = np.average((ts245[model]-np.mean(ts245[model][:20], axis=0)+yr), axis=1, weights=day)
    # ax.plot(xx[:(2026-1995)], yf[:(2026-1995)], color = cols[model], linewidth=0.5)     
    
    # ytr = yy0[(2021-ybgn):(2026-ybgn)]*(1-a) + yf[(2021-1995):(2026-1995)]*a
    # yy = np.r_[ytr, yf[(2026-1995):]]
    # ax.plot(xx[(2021-1995):], yy, color = cols[model], linewidth=0.5)
    
    # yf = np.average((ts585[model]-np.mean(ts585[model][:20], axis=0)+yr), axis=1, weights=day)        
    # ax.plot(xx[:(2025-1995+1)*12], yf[:(2025-1995+1)*12], color = cols[model], linewidth=0.5)
    
    # ytr = yy0[(2021-ybgn):(2026-ybgn)]*(1-a) + yf[(2021-1995):(2026-1995)]*a
    # yy = np.r_[ytr, yf[(2026-1995):]]
    # ax.plot(xx[(2021-1995):], yy, color = cols[model], linewidth=0.5)        
        
    # ax.set_xlim(1960, 2100)
    # ax.set_xticks(np.arange(1960, 2101, 20))
    # ax.set_ylim(-0.5, 3.5)
    # ax.set_yticks(np.arange(-0.5, 3.51,0.5))
    # plt.tight_layout()
    # plt.savefig(pngfile)    
    # plt.close()

    # pngfile = figdir+'fig14.png'
    # print(pngfile)
    # fig, ax = plt.subplots(figsize=(8,5))
    # xx = np.arange(ybgn, 2026)
    # yy = np.average((thist-np.mean(thist[1961-ybgn:2020-ybgn+1], axis=0)), axis=1, weights=day)
    # ax.plot(xx, yy, color = 'k', linewidth=0.5)
    # ax.plot(xx[:-5], yy[:-5], color = 'k', linewidth=2)
    # a = (0.5+np.arange(5))/5
    # yy0 = thist-np.mean(thist[1961-ybgn:2020-ybgn+1], axis=0)
    # yr  = np.mean(yy0.reshape(-1,12)[1995-ybgn:2014+1-ybgn], axis=0)
    # yy0 = yy.copy()
    # xx  = np.arange(1995, yend+1)
    # for model in model6:        
    #     yf = np.average((ts126[model]-np.mean(ts126[model][:20], axis=0)+yr), axis=1, weights=day)
    #     ax.plot(xx[:(2025-1995+1)], yf[:(2025-1995+1)], color = cols[model], linewidth=0.5)

    #     ytr = yy0[(2021-ybgn):(2026-ybgn)]*(1-a) + yf[(2021-1995):(2026-1995)]*a
    #     yy = np.r_[ytr, yf[(2026-1995):]]
    #     ax.plot(xx[(2021-1995):], yy, color = cols[model], linewidth=0.5)        
        
    #     yf = np.average((ts245[model]-np.mean(ts245[model][:20], axis=0)+yr), axis=1, weights=day)
    #     ax.plot(xx[:(2026-1995)], yf[:(2026-1995)], color = cols[model], linewidth=0.5)     

    #     ytr = yy0[(2021-ybgn):(2026-ybgn)]*(1-a) + yf[(2021-1995):(2026-1995)]*a
    #     yy = np.r_[ytr, yf[(2026-1995):]]
    #     ax.plot(xx[(2021-1995):], yy, color = cols[model], linewidth=0.5)

    # for model in model10:
    #     yf = np.average((ts585[model]-np.mean(ts585[model][:20], axis=0)+yr), axis=1, weights=day)        
    #     ax.plot(xx[:(2025-1995+1)*12], yf[:(2025-1995+1)*12], color = cols[model], linewidth=0.5)

    #     ytr = yy0[(2021-ybgn):(2026-ybgn)]*(1-a) + yf[(2021-1995):(2026-1995)]*a
    #     yy = np.r_[ytr, yf[(2026-1995):]]
    #     ax.plot(xx[(2021-1995):], yy, color = cols[model], linewidth=0.5)        
        
    # ax.set_xlim(1960, 2100)
    # ax.set_xticks(np.arange(1960, 2101, 20))
    # ax.set_ylim(-0.5, 3.5)
    # ax.set_yticks(np.arange(-0.5, 3.51,0.5))
    # plt.tight_layout()
    # plt.savefig(pngfile)    
    # plt.close()
    

    # pngfile = figdir+'fig14.png'
    # print(pngfile)
    # fig, ax = plt.subplots(figsize=(8,5))
    # xx = 1/24+np.arange(ybgn*12, 2026*12)/12
    # yy = (thist-np.mean(thist[1961-ybgn:2020-ybgn+1], axis=0)).reshape(-1)
    # ax.plot(xx, yy, color = 'k', linewidth=0.5)
    # ax.plot(xx[:-5*12], yy[:-5*12], color = 'k', linewidth=2)
    # a = (0.5+np.arange(60))/60    
    # yy0 = yy.copy()    
    # yr = np.mean(yy0.reshape(-1,12)[1995-ybgn:2014+1-ybgn], axis=0)    
    # xx = 1/24+np.arange(1995*12, (yend+1)*12)/12
    # for model in model6:        
    #     yf = (ts126[model]-np.mean(ts126[model][:20], axis=0)+yr).reshape(-1)
    #     ax.plot(xx[:(2025-1995+1)*12], yf[:(2025-1995+1)*12], color = cols[model], linewidth=0.5)

    #     ytr = yy0[(2021-ybgn)*12:(2026-ybgn)*12]*(1-a) + yf[(2021-1995)*12:(2026-1995)*12]*a
    #     yy = np.r_[ytr, yf[(2026-1995)*12:]]
    #     ax.plot(xx[(2021-1995)*12:], yy, color = cols[model], linewidth=0.5)        
        
    #     yf = (ts245[model]-np.mean(ts245[model][:20], axis=0)+yr).reshape(-1)
    #     ax.plot(xx[:(2025-1995+1)*12], yf[:(2025-1995+1)*12], color = cols[model], linewidth=0.5)        

    #     ytr = yy0[(2021-ybgn)*12:(2026-ybgn)*12]*(1-a) + yf[(2021-1995)*12:(2026-1995)*12]*a
    #     yy = np.r_[ytr, yf[(2026-1995)*12:]]
    #     ax.plot(xx[(2021-1995)*12:], yy, color = cols[model], linewidth=0.5)

    # for model in model10:        
    #     yf = (ts585[model]-np.mean(ts585[model][:20], axis=0)+yr).reshape(-1)
    #     ax.plot(xx[:(2025-1995+1)*12], yf[:(2025-1995+1)*12], color = cols[model], linewidth=0.5)

    #     ytr = yy0[(2021-ybgn)*12:(2026-ybgn)*12]*(1-a) + yf[(2021-1995)*12:(2026-1995)*12]*a
    #     yy = np.r_[ytr, yf[(2026-1995)*12:]]
    #     ax.plot(xx[(2021-1995)*12:], yy, color = cols[model], linewidth=0.5)
        
    # ax.set_xlim(1960, 2100)
    # ax.set_xticks(np.arange(1960, 2101, 20))
    # ax.set_ylim(-0.5, 3.5)
    # ax.set_yticks(np.arange(-0.5, 3.51,0.5))
    # plt.tight_layout()
    # plt.savefig(pngfile)    
    # plt.close()

    
    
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
                                    
            
def data_ssp_org(tgt, models, scenario, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = 5, ybgn = 1850, yend = 2100, ybgnf = 2021, yendf = 2100, cscl = True, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, ybgnt = 2021, yendt = 2025, mont = 1, fbase0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):

    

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
        if os.path.isdir(outputdir) == False:
            os.makedirs(outputdir)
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

    for year in range(ybgnr, yendf+1):
        # print(year)
        for nm in range(nms):
            model = models[nm]

            renew0 = renew
            ccp00 = ccp0
            clnk0 = clnk
            if cscl:
                outputfile = fbasenamescls[model] + str(year)
                inputfile = outputfile.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
                if os.path.isfile(outputfile) == False:
                    renew0 = True
                if os.path.isfile(inputfile) == False:
                    ccp00 = False
                    clnk0 = False                
                            
            outputfile = fbasenames[model] + str(year)
            inputfile = outputfile.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))

            if os.path.isfile(outputfile) == False:
                renew0 = True
                
            if os.path.isfile(inputfile) == False:
                ccp00 = False
                clnk0 = False                
                                    
            if renew0:
                if os.path.islink(outputfile):
                    os.unlink(outputfile)
                if os.path.isfile(outputfile):                
                    os.remove(outputfile)                    
                if year < ybgnt:                    
                    os.symlink(fbase0.replace('varname', varname)+str(year), outputfile)
                    if cscl:                            
                        outputfile = fbasenamescls[model] + str(year)
                        if os.path.islink(outputfile):
                            os.unlink(outputfile)
                        if os.path.isfile(outputfile):                
                            os.remove(outputfile)      
                        os.symlink(fbase0.replace('varname', varname)+str(year), outputfile)
                else:
                    if ccp00:                        
                        subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
                        if cscl:
                            outputfile = fbasenamescls[model] + str(year)
                            inputfile = outputfile.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
                            subprocess.run('cp '+inputfile+' '+outputfile, shell=True)                            
                    else:
                        if clnk0:
                            subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
                            if cscl:
                                outputfile = fbasenamescls[model] + str(year)
                                inputfile = outputfile.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
                                subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
                            
                        else:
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
                                outputfile = fbasenamescls[model] + str(year)
                                if os.path.islink(outputfile):
                                    os.unlink(outputfile)
                                ncw.write_woa1x1_4d(outputfile, np.arange(1,13), depth, lon, lat, varsf.reshape(12,52,180,360), varname)    

                                if nm == 0:
                                    varM = varsf/nms
                                else:
                                    varM = varM + varsf/nms

                            
        if cscl:
            outputfile = outputbaseEM(models, scenario, nesmem, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)

            inputfile = outputfile.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))

            renew0 = renew
            ccp00 = ccp0
            clnk0 = clnk            
            if os.path.isfile(outputfile) == False:
                renew0 = True
            if os.path.isfile(inputfile) == False:
                ccp00 = False
                clnk0 = False                
            
            if renew0:            
                if os.path.islink(outputfile):
                    os.unlink(outputfile)
                if os.path.isfile(outputfile):                
                    os.remove(outputfile)                    
                outputdir = os.path.dirname(outputfile)
                if os.path.isdir(outputdir) == False:
                    os.makedirs(outputdir)
                    
                if year < ybgnt:
                    if os.path.isfile(outputfile) == False:
                        os.symlink(fbase0.replace('varname', varname)+str(year), outputfile)
                else:
                    if ccp00:                        
                        subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
                    else:
                        if clnk0:
                            subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
                        else:
                            ncw.write_woa1x1_4d(outputfile, np.arange(1,13), depth, lon, lat, varM.reshape(12,52,180,360), varname)
                            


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
    main(ybgn, yend, dpi = dpi, nf = nf)    
