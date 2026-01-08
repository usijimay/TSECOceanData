import os
import sys
import numpy as np
import netCDF4 
import subprocess
import calendar
import itertools
import matplotlib.pyplot as plt
import matplotlib.cm as cm
sys.path.append("../tsec")
import tsec.input_file_cmip as ifc
import tsec.vertical_interpolate as vi
import tsec.regrid as rgd
sys.path.append("../machine")
import varsrv
sys.path.append("../io_interface")
import io_interface.nc_write as ncw
from eofs.standard import Eof
sys.path.append("../SHARED_SCRIPT")
import map_cartopy as mc
import cmocean.cm as cmo
from scipy.special import comb
import matplotlib.gridspec as gridspec
from scipy import signal
import tos_eof_em_em_mm as teem
# import cmip1x1_em_em as cem
import cmip.cmip_data as cd
sys.path.append("../ANL/filter")
import lowpass as lp
sys.path.append("../obs")
import read_sst_module as rs
import esms_user as em
import seaborn as sns
sns.set_theme(style = 'whitegrid', font_scale = 1.)

ybgn = 1850; yend = 2100
ybgnt = 1961; yendt = 2020
ybgnr = ybgnt; yendr = yendt
# ybgnr = 1855; yendr = 2014
# ybgnt = 1960; yendt = 2019
# ybgno = ybgn; yendo = 2021
ybgno = ybgn; yendo = 2022

# tgt = 'hist'
# tgt = 'ssps'
# tgt = 'ssp585'
tgt = 'ssp3s'

if 'hist' in tgt:
    # ybgnp = 1855; yendp = 2030; ycedgp = 5
    ybgnp = 1855; yendp = 2025; ycedgp = 5
    scenarios = ['ssp245']
    # models = ['ACCESS-CM2', 'CanESM5', 'CNRM-CM6-1', 
    #           'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
    #           'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    # ness = [[2,2,1,1,1,2,2,2,2], [2,2,1,1,1,2,2,2,2], [2,2,1,1,1,2,2,2,2]]
    # ness = [[2,2,1,2,2,2,2,2,2], [2,2,1,2,2,2,2,2,2], [2,2,1,2,2,2,2,2,2]]
    ness = [[2,2,1,2,1,2,2,2,2], [2,2,1,2,1,2,2,2,2], [2,2,1,2,1,2,2,2,2]]    
    cem = True
else:
    ybgnp = 1995; yendp = 2095; ycedgp = 5
    if '585' in tgt:
        scenarios = ['ssp585']
        models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
                  'IPSL-CM6A-LR', 'MIROC6', 
                  'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
        ness = [[1,1,2,2,1,2,2,2,1], [1,1,1,1,1,1,1,1,1], [1,1,1,1,1,1,1,1,1]]
        ness = [[2,2,2,2,2,2,2,2,2], [2,2,2,2,2,2,2,2,2], [2,2,2,2,2,2,2,2,2]]
        cem = True
    elif 'ssp3s' in tgt:
        scenarios = ['ssp126', 'ssp245', 'ssp585']
        models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
                  'IPSL-CM6A-LR', 'MIROC6', 
                  'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
        ness = [[2,2,2,2,2,2,2,2,2], [2,2,2,2,2,2,2,2,2], [2,2,2,2,2,2,2,2,2]]
        cem = True
    else:
        scenarios = ['ssp126', 'ssp245']        
        # models = ['CESM2', 'IPSL-CM6A-LR', 
        #           'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
        # ness = [[2,1,2,2,2], [1,1,1,1,1], [1,1,1,1,1]]
        models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
                  'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
        ness = [[2,2,1,2,2,2], [1,1,1,1,1,1], [1,1,1,1,1,1]]
        ness = [[2,2,2,2,2,2], [2,2,2,2,2,2], [2,2,2,2,2,2]]
        cem = False

nessh = ness    
# ybgnp = 1855; yendp = 2009; ycedgp = 5

varnames = ['tos', 'tas']

clp = True
lpt = 'butter'; order = 1; coy = 10
ctd = False
tdt = 'linear'
shsm = True
# shsm = False
# clpp = False
clpp = True
# clpo = True
clpo = False


def main():
    global lon, lat, depth
    global tos, tosems, tosM, tosS
    global tosga, tosgaems, tosgaM, tosgaS, tosgamonM, tosgamonS, tosgaannM, tosgaannS
    global tosgaMem, tasgaMem
    global tosgaMems, tasgaMems
    global tosgaeofem
    global trds
    global trdMs, trdSs
    global trdMss, trdSss
    global tosgarcem, tosgarcems
    global trdrc, trdrcs
    global scenario, varname
    global nesm
    global model
    global day
    global ifdir, esms, esmsh, fnadd

    fontsize = 12
    plt.rcParams['font.size'] = fontsize    

    nb = 3    
    # nb = 4
    nmadd = 0
    if cem:
        nmadd += 1

    # tcn = [1.8, 2.7, 4.4]
    # tcn2 = [.3, 1.2, 2.8]
    # ter = np.array([[1.3,2.4], [2.1,3.5], [3.3,5.7]])
    # ter = np.abs((np.array([[1.3,2.1,3.3], [2.4,3.5,5.7]]) - tcn).T)    
    tcn = [.9, 1.8, 3.5]
    tcn2 = [.3, 1.1, 2.7]
    ter = np.abs((np.array([[0.5,1.2,2.4], [1.5,2.6,4.8]]) - tcn).T)    

    col2 = ['b', 'darkblue', 'orange', 'darkorange', 'r', 'darkred']

    col3 = ['cyan', 'b', 'darkblue', 'greenyellow', 'green', 'darkolivegreen', 'orange', 'r', 'darkred']
    col4 = ['cyan', 'b', 'darkblue', 'lightcyan', 'yellowgreen', 'green', 'darkolivegreen', 'lightgreen', 'darkorange', 'r', 'darkred', 'orange']
        
    day = calendar.mdays[1:]    
    ERR = -9.99e33
    yearc = str(ybgn) +'-'+ str(yend)
    varname = varnames[0]
    for scenario in scenarios:
        nms = np.size(models)    
        for nm in range(nms):
            model = models[nm]
            print(model, scenario)

            # configulation()
            ifdir = varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/'
            esms = em.esms_user(scenario, model, ybgn, yend)     
            if shsm:
                esmsh = esms.copy()
            else:
                esmsh = em.esms_user('historical', model, ybgn, yend)     
            data()
            
            if shsm:
                fnadd = fnadd + '_sspmember'
            tosgaannems = np.average(tosgaems, axis=-1, weights=day)
            tasgaannems = np.average(tasgaems, axis=-1, weights=day)

            # trds = np.array([np.mean(tosgaannems.T[-20:],axis=0)-np.mean(tosgaannems.T[2021-ybgn:2041-ybgn], axis=0), 
            #                  np.mean(tasgaannems.T[-20:],axis=0)-np.mean(tasgaannems.T[2021-ybgn:2041-ybgn], axis=0), 
            #                  np.mean(tasgaannems.T[-20:],axis=0)-np.mean(tasgaannems.T[:51], axis=0)] )

            trds = np.array([np.mean(tosgaannems.T[-20:],axis=0)-np.mean(tosgaannems.T[2021-ybgn:2041-ybgn], axis=0), 
                             # np.mean(tosgaannems.T[-20:],axis=0)-np.mean(tosgaannems.T[1985-ybgn:2015-ybgn], axis=0), 
                             np.mean(tosgaannems.T[-20:],axis=0)-np.mean(tosgaannems.T[1995-ybgn:2015-ybgn], axis=0), 
                             np.mean(tasgaannems.T[-20:],axis=0)-np.mean(tasgaannems.T[2021-ybgn:2041-ybgn], axis=0), 
                             # np.mean(tasgaannems.T[-20:],axis=0)-np.mean(tasgaannems.T[1985-ybgn:2015-ybgn], axis=0)])
                             np.mean(tasgaannems.T[-20:],axis=0)-np.mean(tasgaannems.T[1995-ybgn:2015-ybgn], axis=0)])


            if ybgnp <= ybgnt:
                trds = np.vstack((trds, 10*np.polyfit(np.arange(ybgnt, yendt+1), tosgaannems.T[ybgnt-ybgn:yendt+1-ybgn], 1)[:1]))
            if nm == 0:
                tosgaMem = tosgaM.copy().reshape(1,-1,12)
                tasgaMem = tasgaM.copy().reshape(1,-1,12)
                tosgaeofem = tosgaeofs[np.newaxis]
                trdMs = np.mean(trds, axis=1)[np.newaxis]
                trdSs =  np.std(trds, axis=1)[np.newaxis]
            else:
                tosgaMem = np.vstack((tosgaMem, tosgaM.reshape(1,-1,12)))
                tasgaMem = np.vstack((tasgaMem, tasgaM.reshape(1,-1,12)))
                tosgaeofem = np.vstack((tosgaeofem, tosgaeofs[np.newaxis]))
                trdMs = np.vstack((trdMs, np.mean(trds, axis=1)[np.newaxis]))
                trdSs = np.vstack((trdSs,  np.std(trds, axis=1)[np.newaxis]))

        # tosgaannMem = np.average(tosgaMem, axis=-1, weights=day)
        # tasgaannMem = np.average(tasgaMem, axis=-1, weights=day)

        figdir = 'fig/cmip6/EMS'+str(nms).zfill(2)+'/'+scenario+'/tostasga/'
        if os.path.isdir(figdir) == False:
            os.makedirs(figdir)
        day = calendar.mdays[1:]
        
        # tmax1s = [.8, 2, 4]
        # tmin1s = [-.4, -1, -1]
        # tint1s = [4, 4, 6]
        if '126' in scenario:
            nf = 0
            if np.size(models) > 8:
                tmax = 2.4; tint = 5
                tmax1 = 1.6; tmin1 = -.4; tint1 = 4
                tmax2 = 1.6; tmin2 = -.4; tint2 = 4
                dtmax = 1.2; dtint = 5
            else:
                tmax = 1.6; tint = 5
                dtmax = .8; dtint = 5
                tmax1 = .8; tmin1 = -.4; tint1 = 4
                # tmax2 = 1.2; tmin2 = -.4; tint2 = 5
                tmax2 = 1.2; tmin2 = -.3; tint2 = 6
        elif '245' in scenario:
            nf = 1
            if np.size(models) > 8:
                tmax = 3.6; tint = 5
                dtmax = 2.4; dtint = 5
                tmax1 = 2; tmin1 = -1; tint1 = 4
                tmax2 = 3.6; tmin2 = -1.2; tint2 = 5
            else:
                tmax = 2.7; tint = 4
                dtmax = 2.4; dtint = 5
                tmax1 = 2; tmin1 = -1; tint1 = 4
                # tmax2 = 2.4; tmin2 = -.8; tint2 = 5
                tmax2 = 2.4; tmin2 = -.6; tint2 = 6
        elif '585' in scenario:
            nf = 2
            tmax = 6.4; tint = 5
            dtmax = 4.8; dtint = 5
            tmax1 = 4; tmin1 = -1; tint1 = 6
            tmax2 = 4.8; tmin2 = -1.6; tint2 = 5
        
        # tmax1 = tmax1s[nf]
        # tmin1 = tmin1s[nf]
        # tint1 = tint1s[nf]

        tosgarcem = np.zeros_like(tosgaeofem[:,0])
        for nm in range(nms):
            tosgarcem[nm] = np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)

        
        nb = 3
        col = col3
        # trdrc = np.mean(tosgarcem.T[2081-2015:2101-2015], axis=0) - np.mean(tosgarcem.T[2021-2015:2041-2015], axis=0)
        trdrc = np.mean(tosgarcem.T[2081-ybgn:2101-ybgn], axis=0) - np.mean(tosgarcem.T[2021-ybgn:2041-ybgn], axis=0)
        # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_2081-2100-2021-2040_annmean.png'
        pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_2081-2100-2021-2040_annmean.png'
        print(pngfile)
        fig, ax = plt.subplots(figsize=(11,3))    
        ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMs.T[0], width = 1/(nb+1), color=col[nb*nf+1], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
        ax.bar(nb/(nb+1)+np.arange(nms), trdMs.T[2], width = 1/(nb+1), color=col[nb*nf+2], label = 'SAT [(2081-2100) - (2021-2040)]', edgecolor='k')

        ax.plot((nb-1)/(nb+1)+np.arange(nms)-1/(nb+1)/4, tcn2[nf]*trdMs.T[0]/trdMs.T[2], 'o', color = 'grey', markersize=4)
        ax.errorbar((nb-1)/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[0], yerr = trdSs.T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

        ax.plot(nb/(nb+1)+np.arange(nms)-1/(nb+1)/4, np.tile(tcn2[nf], nms), 'o', color = 'grey', markersize=4)
        ax.errorbar(nb/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[2], yerr = trdSs.T[2], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

        if nb == 3:
            ax.bar(1/(nb+1)+np.arange(nms), trdrc, width = 1/(nb+1), color=col[nb*nf], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
            ax.plot(1/(nb+1)+np.arange(nms)-1/(nb+1)/4, tcn2[nf]*trdrc/trdMs.T[2], 'o', color = 'grey', markersize=4)

        ax.set_xlim(0, nms)
        ax.set_ylim(0, dtmax)
        ax.set_yticks(np.linspace(0, dtmax, dtint))
        ax.set_xticks(0.5+np.arange(nms))
        ax.set_xticklabels(list(models))
        ax.tick_params(axis='x', labelrotation=15)
        # ax.legend(loc='upper left')
        plt.tight_layout()
        plt.savefig(pngfile)    
        plt.close()

        if clp:
            b, a = signal.butter(order, 1/coy, btype='low')
        if yend > 2014:
            lts = ['dashed', 'dotted', 'dashdot']
            titles = ['1st mode', '2nd mode', '3rd mode']
            # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tos_timeseries_tostasga_trend'+str(nb)+'_2081-2100-2021-2040_annmean.png'
            pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tos_timeseries_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_2081-2100-2021-2040_annmean.png'

            print(pngfile)
            fig = plt.figure(figsize=(11,8), constrained_layout=True)
            # fig = plt.figure(figsize=(11,8))
            gs = gridspec.GridSpec(int(nms/4)+1, 4, figure=fig)
            for nm in range(nms):
                ax = fig.add_subplot(gs[int(nm/4),np.mod(nm,4)])
                # tmp = np.average(tosgaMem[nm,2015-ybgn], axis=-1, weights=day)
                tmp = np.average(tosgaMem[nm], axis=-1, weights=day)
                # ref = np.mean(tmp[2021-2015:2041-2015])
                ref = np.mean(tmp[2021-ybgn:2041-ybgn])
                # tmp = signal.filtfilt(b, a, tmp, axis=0, method = 'gust') - ref
                tmp = tmp - ref
                # ax.plot(np.arange(2015,yend+1), tmp, 'r', label = 'RAW')
                # ax.plot(np.arange(2015,yend+1), tmp, 'r')
                ax.plot(np.arange(ybgn,yend+1), tmp, 'r')
                ax.set_title(models[nm])
                # ref = np.mean(tosgaeofem[nm,:,2021-2015:2041-2015], axis=-1)
                ref = np.mean(tosgaeofem[nm,:,2021-ybgn:2041-ybgn], axis=-1)
                for ne in range(ness[nf][nm]):
                    # ax.plot(np.arange(2015,yend+1), tosgaeofem[nm,ne]-ref[ne], 'b', linestyle = lts[ne], label = titles[ne][:3])            
                    ax.plot(np.arange(ybgn,yend+1), tosgaeofem[nm,ne]-ref[ne], 'b', linestyle = lts[ne], label = titles[ne][:3])      
                # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])-tmp, 'k', label = 'EOFs - RAW')
                # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]]), 'b')
                ax.plot(np.arange(ybgn,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]]), 'b')
                # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])-tmp, 'k')
                # if (tcn[nf]-ter[nf][0]>trdMs[nm,2]) or (tcn[nf]+ter[nf][1]<trdMs[nm,2]) or (nf == 2):
                sf = tcn2[nf]/trdMs[nm,2]
                for ne in range(ness[nf][nm]):
                    # ax.plot(np.arange(2015,yend+1), sf*(tosgaeofem[nm,ne]-ref[ne]), 'g', linestyle = lts[ne], label = titles[ne][:3])            
                    # ax.plot(np.arange(2015,yend+1), sf*(tosgaeofem[nm,ne]-ref[ne]), 'g', linestyle = lts[ne])            
                    ax.plot(np.arange(ybgn,yend+1), sf*(tosgaeofem[nm,ne]-ref[ne]), 'g', linestyle = lts[ne])            
                # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])-tmp, 'k', label = 'EOFs - RAW')
                # ax.plot(np.arange(2015,yend+1), sf * (np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])), 'g')                    
                ax.plot(np.arange(ybgn,yend+1), sf * (np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])), 'g')                    
                
                ax.set_xlim(2020,2100)
                ax.set_xticks(np.linspace(2020,2100,5))
                ax.set_ylim(tmin1, tmax1)
                ax.set_yticks(np.linspace(tmin1,tmax1,tint1))
                # ax.legend(loc = 'lower right')
                ax.legend(loc = 'upper left')

            ax = fig.add_subplot(gs[int((nms+1)/4),np.mod(nms,4):])    
            ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMs.T[0], width = 1/(nb+1), color=col[nb*nf+1], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
            ax.bar(nb/(nb+1)+np.arange(nms), trdMs.T[2], width = 1/(nb+1), color=col[nb*nf+2], label = 'SAT [(2081-2100) - (2021-2040)]', edgecolor='k')
            ax.plot((nb-1)/(nb+1)+np.arange(nms)-1/(nb+1)/4, tcn2[nf]*trdMs.T[0]/trdMs.T[2], 'o', color = 'grey', markersize=4)

            ax.errorbar((nb-1)/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[0], yerr = trdSs.T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

            ax.plot(nb/(nb+1)+np.arange(nms)-1/(nb+1)/4, np.tile(tcn2[nf], nms), 'o', color = 'grey', markersize=4)
            ax.errorbar(nb/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[2], yerr = trdSs.T[2], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

            if nb == 3:
                ax.bar(1/(nb+1)+np.arange(nms), trdrc, width = 1/(nb+1), color=col[nb*nf], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
                ax.plot(1/(nb+1)+np.arange(nms)-1/(nb+1)/4, tcn2[nf]*trdrc/trdMs.T[2], 'o', color = 'grey', markersize=4)

            # ax.plot(1/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
            # ax.plot(2/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
            # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

            ax.set_xlim(0, nms)
            ax.set_ylim(0, dtmax)
            ax.set_yticks(np.linspace(0, dtmax, dtint))
            ax.set_xticks(0.5+np.arange(nms))
            ax.set_xticklabels(list(models))
            ax.tick_params(axis='x', labelrotation=15)
            # ax.legend(loc='upper left')
            # plt.tight_layout()
            plt.savefig(pngfile)    
            plt.close()


        nb = 3
        col = col3
        # trdrc = np.mean(tosgarcem.T[2081-2015:2101-2015], axis=0) - np.mean(tosgarcem.T[2021-2015:2041-2015], axis=0)
        trdrc = np.mean(tosgarcem.T[2081-ybgn:2101-ybgn], axis=0) - np.mean(tosgarcem.T[1995-ybgn:2015-ybgn], axis=0)
        # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_2081-2100-1995-2014_annmean.png'
        pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_2081-2100-1995-2014_annmean.png'
        print(pngfile)
        fig, ax = plt.subplots(figsize=(11,3))    
        ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMs.T[1], width = 1/(nb+1), color=col[nb*nf+1], label = 'SST [(2081-2100) - (1995-2014)]', edgecolor='k')
        ax.bar(nb/(nb+1)+np.arange(nms), trdMs.T[3], width = 1/(nb+1), color=col[nb*nf+2], label = 'SAT [(2081-2100) - (1995-2014)]', edgecolor='k')

        ax.plot((nb-1)/(nb+1)+np.arange(nms)-1/(nb+1)/4, tcn2[nf]*trdMs.T[1]/trdMs.T[3], 'o', color = 'grey', markersize=4)
        ax.errorbar((nb-1)/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[1], yerr = trdSs.T[1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

        ax.plot(nb/(nb+1)+np.arange(nms)-1/(nb+1)/4, np.tile(tcn[nf], nms), 'o', color = 'grey', markersize=4)
        ax.errorbar(nb/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[3], yerr = trdSs.T[3], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

        if nb == 3:
            ax.bar(1/(nb+1)+np.arange(nms), trdrc, width = 1/(nb+1), color=col[nb*nf], label = 'SST [(2081-2100) - (1995-2014)]', edgecolor='k')
            ax.plot(1/(nb+1)+np.arange(nms)-1/(nb+1)/4, tcn[nf]*trdrc/trdMs.T[3], 'o', color = 'grey', markersize=4)

        ax.set_xlim(0, nms)
        ax.set_ylim(0, dtmax)
        ax.set_yticks(np.linspace(0, dtmax, dtint))
        ax.set_xticks(0.5+np.arange(nms))
        ax.set_xticklabels(list(models))
        ax.tick_params(axis='x', labelrotation=15)
        # ax.legend(loc='upper left')
        plt.tight_layout()
        plt.savefig(pngfile)    
        plt.close()

        if yend > 2014:
            lts = ['dashed', 'dotted', 'dashdot']
            titles = ['1st mode', '2nd mode', '3rd mode']
            # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tos_timeseries_tostasga_trend'+str(nb)+'_2081-2100-1995-2014_annmean.png'
            pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tos_timeseries_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_2081-2100-1995-2014_annmean.png'
            print(pngfile)
            fig = plt.figure(figsize=(11,8), constrained_layout=True)
            # fig = plt.figure(figsize=(11,8))
            gs = gridspec.GridSpec(int((nms+nmadd)/4)+1, 4, figure=fig)
            for nm in range(nms):
                ax = fig.add_subplot(gs[int(nm/4),np.mod(nm,4)])
                # tmp = np.average(tosgaMem[nm,2015-ybgn], axis=-1, weights=day)
                tmp = np.average(tosgaMem[nm], axis=-1, weights=day)
                # ref = np.mean(tmp[2021-2015:2041-2015])
                ref = np.mean(tmp[1995-ybgn:2015-ybgn])
                # tmp = signal.filtfilt(b, a, tmp, axis=0, method = 'gust') - ref
                tmp = tmp - ref
                # ax.plot(np.arange(2015,yend+1), tmp, 'r', label = 'RAW')
                # ax.plot(np.arange(2015,yend+1), tmp, 'r')
                ax.plot(np.arange(ybgn,yend+1), tmp, 'r')
                ax.set_title(models[nm])
                # ref = np.mean(tosgaeofem[nm,:,2021-2015:2041-2015], axis=-1)
                ref = np.mean(tosgaeofem[nm,:,1995-ybgn:2015-ybgn], axis=-1)
                for ne in range(ness[nf][nm]):
                    # ax.plot(np.arange(2015,yend+1), tosgaeofem[nm,ne]-ref[ne], 'b', linestyle = lts[ne], label = titles[ne][:3])            
                    ax.plot(np.arange(ybgn,yend+1), tosgaeofem[nm,ne]-ref[ne], 'b', linestyle = lts[ne], label = titles[ne][:3])      
                # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])-tmp, 'k', label = 'EOFs - RAW')
                # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]]), 'b')
                ax.plot(np.arange(ybgn,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]]), 'b')
                # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])-tmp, 'k')
                # if (tcn[nf]-ter[nf][0]>trdMs[nm,2]) or (tcn[nf]+ter[nf][1]<trdMs[nm,2]) or (nf == 2):
                if cem:
                    sf = tcn[nf]/trdMs[nm,3]
                    for ne in range(ness[nf][nm]):
                        # ax.plot(np.arange(2015,yend+1), sf*(tosgaeofem[nm,ne]-ref[ne]), 'g', linestyle = lts[ne], label = titles[ne][:3])            
                        # ax.plot(np.arange(2015,yend+1), sf*(tosgaeofem[nm,ne]-ref[ne]), 'g', linestyle = lts[ne])            
                        ax.plot(np.arange(ybgn,yend+1), sf*(tosgaeofem[nm,ne]-ref[ne]), 'g', linestyle = lts[ne])            
                    # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])-tmp, 'k', label = 'EOFs - RAW')
                    # ax.plot(np.arange(2015,yend+1), sf * (np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])), 'g')                    
                    ax.plot(np.arange(ybgn,yend+1), sf * (np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])), 'g')                    
                
                ax.set_xlim(1995,2100)
                ax.set_xticks(np.linspace(1995,2100,4))
                ax.set_ylim(tmin2, tmax2)
                ax.set_yticks(np.linspace(tmin2,tmax2,tint2))
                # ax.legend(loc = 'lower right')
                ax.legend(loc = 'upper left')

            if cem:
                nm += 1
                ax = fig.add_subplot(gs[int(nm/4),np.mod(nm,4)])
                tmp = np.mean(tcn[nf]/trdMs.T[3]*tosgarcem.T, axis=-1)
                ref = np.mean(tmp[1995-ybgn:2015-ybgn])
                tmp = tmp - ref
                ax.plot(np.arange(ybgn,yend+1), tmp, 'r')
                ax.set_title('Multi-Model Mean')                
                ax.set_xlim(1995,2100)
                ax.set_xticks(np.linspace(1995,2100,4))
                ax.set_ylim(tmin2, tmax2)
                ax.set_yticks(np.linspace(tmin2,tmax2,tint2))
                # ax.legend(loc = 'lower right')
                # ax.legend(loc = 'upper left')
                
            ax = fig.add_subplot(gs[int((nms+nmadd+1)/4),np.mod(nms+nmadd,4):])    
            ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMs.T[1], width = 1/(nb+1), color=col[nb*nf+1], label = 'SST [(2081-2100) - (1995-2014)]', edgecolor='k')
            ax.bar(nb/(nb+1)+np.arange(nms), trdMs.T[3], width = 1/(nb+1), color=col[nb*nf+2], label = 'SAT [(2081-2100) - (1995-2014)]', edgecolor='k')
            ax.plot((nb-1)/(nb+1)+np.arange(nms)-1/(nb+1)/4, tcn[nf]*trdMs.T[1]/trdMs.T[3], 'o', color = 'grey', markersize=4)

            ax.errorbar((nb-1)/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[1], yerr = trdSs.T[1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

            # ax.plot(nb/(nb+1)+np.arange(nms)-1/(nb+1)/4, np.tile(tcn[nf], nms), 'o', color = 'grey', markersize=4)
            ax.errorbar(nb/(nb+1)+np.arange(nms)-1/(nb+1)/4, np.tile(tcn[nf], nms), yerr = np.tile(ter[nf], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')
            ax.errorbar(nb/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[3], yerr = trdSs.T[3], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')


            if nb == 3:
                ax.bar(1/(nb+1)+np.arange(nms), trdrc, width = 1/(nb+1), color=col[nb*nf], label = 'SST [(2081-2100) - (1995-2014)]', edgecolor='k')
                ax.plot(1/(nb+1)+np.arange(nms)-1/(nb+1)/4, tcn[nf]*trdrc/trdMs.T[3], 'o', color = 'grey', markersize=4)

            # ax.plot(1/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
            # ax.plot(2/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
            # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

            ax.set_xlim(0, nms)
            ax.set_ylim(0, tmax)
            ax.set_yticks(np.linspace(0, tmax, tint))
            ax.set_xticks(0.5+np.arange(nms))
            ax.set_xticklabels(list(models))
            ax.tick_params(axis='x', labelrotation=15)
            # ax.legend(loc='upper left')
            # plt.tight_layout()
            plt.savefig(pngfile)    
            plt.close()



        # nb = 2
        # col = col2
        # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_2081-2100-1995-2014_annmean.png'
        # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_2081-2100-1995-2014_annmean.png'
        # print(pngfile)
        # fig, ax = plt.subplots(figsize=(11,3))    
        # ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMs.T[1], width = 1/(nb+1), color=col[nb*nf], label = 'SST [(2081-2100) - (1995-2014)]', edgecolor='k')
        # ax.bar(nb/(nb+1)+np.arange(nms), trdMs.T[3], width = 1/(nb+1), color=col[nb*nf+1], label = 'SAT [(2081-2100) - (1995-2014)]', edgecolor='k')

        # ax.errorbar((nb-1)/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[1], yerr = trdSs.T[1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

        # ax.errorbar(nb/(nb+1)+np.arange(nms)-1/(nb+1)/4, np.tile(tcn[nf], nms), yerr = np.tile(ter[nf], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')
        # ax.errorbar(nb/(nb+1)+np.arange(nms)+1/(nb+1)/4, trdMs.T[3], yerr = trdSs.T[3], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

        # ax.set_xlim(0, nms)
        # ax.set_ylim(0, tmax)
        # ax.set_yticks(np.linspace(0, tmax, tint))
        # ax.set_xticks(0.5+np.arange(nms))
        # ax.set_xticklabels(list(models))
        # ax.tick_params(axis='x', labelrotation=15)
        # # ax.legend(loc='upper left')
        # plt.tight_layout()
        # plt.savefig(pngfile)    
        # plt.close()

        if ybgnp <= ybgnt:
            # lon, lat, toso = read_obs(ybgno, yendo)            
            # # toso = np.average(toso, axis=1, weights=day)

            # msk = 1 - toso[0,0].mask.astype(float)
            # area = msk * np.cos(np.deg2rad(lat)[:,np.newaxis])
            # tosgaMo = np.sum(toso * area, axis=(-2,-1))/np.sum(area)
            tosgaanno = rs.read_sst_gm(np.maximum(ybgno, 1850), np.minimum(2021, yendo), dataname = 'COBESST2', dsrv = 'CLIM', cann = True)
            tosgaanne = rs.read_sst_gm(np.maximum(ybgno, 1854), np.minimum(2022, yendo), dataname = 'ERSSTv5', cann = True)
            tosgaannh = rs.read_HadSST4_GM_csv(np.maximum(1850, ybgno), np.minimum(2022, yendo), cann = True)   
            tosgaanni = rs.read_sst_gm(np.maximum(1870, ybgno), np.minimum(2022, yendo), dataname = 'HadISST1', cann = True)

            if clpo:
                tosgaanno = lp.lowpass(tosgaanno, coy, filttyp = lpt)
                tosgaanne = lp.lowpass(tosgaanne, coy, filttyp = lpt)
                tosgaannh = lp.lowpass(tosgaannh, coy, filttyp = lpt)
                tosgaanni = lp.lowpass(tosgaanni, coy, filttyp = lpt)
                
            # tosgaanno = np.average(tosgaMo, axis=-1, weights=day)            
            trdo = 10*np.polyfit(np.arange(ybgnt, yendt+1), tosgaanno[ybgnt-ybgn:yendt+1-ybgn], 1)[0]

            tosgarcemh = np.zeros_like(tosgaeofem[:,0])
            for nm in range(nms):
                tosgarcemh[nm] = np.sum(tosgaeofem[nm,:nessh[nf][nm]], axis=0)

            trdrch = 10*np.polyfit(np.arange(ybgnt, yendt+1), tosgarcemh.T[ybgnt-ybgn:yendt+1-ybgn], 1)[0]

            # tmax1 = .8; tmin1 = -.8; tint1 = 5
            if nms > 8:
                # tmax = .2; tint = 5
                tmax = .24; tint = 5
                tmax1 = 1.2; tmin1 = -.8; tint1 = 6            
            else:
                tmax = .15; tint = 4
                tmax1 = .8; tmin1 = -.8; tint1 = 5

            colh = ['khaki', 'darkkhaki']

            nb = 2
            pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tos_timeseries_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_'+str(ybgnt)+'-'+str(yendt)+'_norm_'+str(ybgn)+'-'+str(2030)+'_annmean.png'

            print(pngfile)
            fig = plt.figure(figsize=(11,8), constrained_layout=True)
            # fig = plt.figure(figsize=(11,8))
            gs = gridspec.GridSpec(int((nms+1)/4)+1, 4, figure=fig)
            for nm in range(nms):
                ax = fig.add_subplot(gs[int(nm/4),np.mod(nm,4)])

                tmp0 = tosgaanno.copy()
                ref0 = np.mean(tmp0[ybgnr-np.maximum(1850, ybgno):yendr-np.maximum(1850, ybgno)+1])
                tmp0 = tmp0 - ref0
                ax.plot(np.arange(np.maximum(1850, ybgno),np.minimum(2021, yendo)+1), tmp0, ':k', linewidth = 0.25)
                
                # ref = np.mean(tosgaeofem[nm,:,:51], axis=-1)
                # ref = np.mean(tosgaeofem[nm,:,ybgnt-ybgn:yendt-ybgn+1], axis=-1)                
                tmp = np.average(tosgaMem[nm,:], axis=-1, weights=day)
                # ref = np.mean(tmp[:51])
                ref = np.mean(tmp[ybgnr-ybgn:yendr-ybgn+1])
                # tmp = signal.filtfilt(b, a, tmp, axis=0, method = 'gust') - ref
                tmp = tmp - ref
                # ax.plot(np.arange(2015,yend+1), tmp, 'r', label = 'RAW')
                ax.plot(np.arange(ybgn,yend+1), tmp, 'r')
                ax.set_title(models[nm])
                # ref = np.mean(tosgaeofem[nm,:,:51], axis=-1)
                ref = np.mean(tosgaeofem[nm,:,ybgnr-ybgn:yendr-ybgn+1], axis=-1)
                for ne in range(nessh[nf][nm]):
                    ax.plot(np.arange(ybgn,yend+1), tosgaeofem[nm,ne]-ref[ne], 'b', linestyle = lts[ne], label = titles[ne][:3])      
                ax.plot(np.arange(ybgn,yend+1), np.sum(tosgaeofem[nm,:nessh[nf][nm]], axis=0)-np.sum(ref[:nessh[nf][nm]]), 'b')


                sf = trdo/trdMs[nm,-1]
                for ne in range(nessh[nf][nm]):
                    ax.plot(np.arange(ybgn,yend+1), sf*(tosgaeofem[nm,ne]-ref[ne]), 'g', linestyle = lts[ne])            
                ax.plot(np.arange(ybgn,yend+1), sf * (np.sum(tosgaeofem[nm,:nessh[nf][nm]], axis=0)-np.sum(ref[:nessh[nf][nm]])), 'g')   

                ax.set_xlim(1850,2030)
                ax.set_xticks(np.linspace(1850,2030,4))
                ax.set_ylim(tmin1, tmax1)
                ax.set_yticks(np.linspace(tmin1,tmax1,tint1))
                # ax.legend(loc = 'lower right')
                ax.legend(loc = 'upper left')

            nm = nm + 1
            ax = fig.add_subplot(gs[int(nm/4),np.mod(nm,4)])


            tmp0 = tosgaannh.copy()
            tmp0 = tosgaannh.copy()            
            ref0 = np.mean(tmp0[ybgnr-np.maximum(1850, ybgno):yendr-np.maximum(1850, ybgno)+1])
            tmp0 = tmp0 - ref0
            ax.plot(np.arange(np.maximum(1850, ybgno),np.minimum(2022, yendo)+1), tmp0, 'y', label = 'HadSST4', linewidth = 1.)            

            tmp0 = tosgaanni.copy()
            ref0 = np.mean(tmp0[ybgnr-np.maximum(1870, ybgno):yendr-np.maximum(1850, ybgno)+1])
            tmp0 = tmp0 - ref0
            ax.plot(np.arange(np.maximum(1870, ybgno),np.minimum(2022, yendo)+1), tmp0, 'c', label = 'HadISST1', linewidth = 1.)            
            
            
            # tmp0 = tosgaanne.copy()
            # ref0 = np.mean(tmp0[ybgnr-np.maximum(1854, ybgno):yendr-np.maximum(1854, ybgno)+1])
            # tmp0 = tmp0 - ref0
            # ax.plot(np.arange(np.maximum(1854, ybgno),np.minimum(2022, yendo)+1), tmp0, 'b', label = 'ERSST', linewidth = 1.)

            tmp0 = tosgaanno.copy()
            ref0 = np.mean(tmp0[ybgnr-np.maximum(1850, ybgno):yendr-np.maximum(1850, ybgno)+1])
            tmp0 = tmp0 - ref0
            ax.plot(np.arange(np.maximum(1850, ybgno),np.minimum(2021, yendo)+1), tmp0, 'g', label = 'COBE-SST2', linewidth = 1.)
            
            tmp0 = tosgaanne.copy()
            ref0 = np.mean(tmp0[ybgnr-np.maximum(1854, ybgno):yendr-np.maximum(1854, ybgno)+1])
            tmp0 = tmp0 - ref0
            ax.plot(np.arange(np.maximum(1854, ybgno),np.minimum(2022, yendo)+1), tmp0, 'b', label = 'ERSST', linewidth = 1.)

            if cem:
                tmp = np.mean(trdo/trdMs.T[-1]*tosgarcemh.T, axis=-1)
                ref = np.mean(tmp[ybgnr-ybgn:yendr-ybgn+1])
                tmp = tmp - ref
                # ax.plot(np.arange(ybgn,yend+1), tmp, 'r', linewidth=2, label = 'Multi-Model Mean')
                ax.plot(np.arange(ybgn,yend+1), tmp, 'r', linewidth=2)
                ax.set_title('Multi-Model Mean')

            ax.set_xlim(1850,2030)
            ax.set_xticks(np.linspace(1850,2030,4))
            ax.set_ylim(tmin1, tmax1)
            ax.set_yticks(np.linspace(tmin1,tmax1,tint1))
            # ax.legend(loc = 'lower right')
            ax.legend(loc = 'upper left')

            ax = fig.add_subplot(gs[int((nms+2)/4),np.mod(nms+1,4):])    
            ax.bar(1/(nb+1)+np.arange(nms), trdrch, width = 1/(nb+1), color=colh[0], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
            # ax.plot(1/(nb+1)+np.arange(nms)-1/(nb+1)/4, trdrch*trdo/trdMs.T[-1], 'o', color = 'grey', markersize=4)
            ax.plot(1/(nb+1)+np.arange(nms), trdrch*trdo/trdMs.T[-1], 'o', color = 'grey', markersize=4)
            ax.bar(2/(nb+1)+np.arange(nms), trdMs.T[-1], width = 1/(nb+1), color=colh[1], label = 'SST [(1985-2014) - (1850-1900)]', edgecolor='k')
            ax.errorbar(2/(nb+1)+np.arange(nms), trdMs.T[-1], yerr = trdSs.T[-1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

            ax.bar(0.5+nms, trdo, width = 1/(nb+1), color=colh[1], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')

            ax.set_xlim(0, nms+1)
            ax.set_ylim(0, tmax)
            ax.set_yticks(np.linspace(0,tmax,tint))
            ax.set_xticks(0.5+np.arange(nms+1))
            ax.set_xticklabels(np.r_[models, ['COBE-SST2']])
            # ax.tick_params(axis='x', labelrotation=15)
            ax.tick_params(axis='x', labelrotation=30)
            # ax.legend(loc='upper left')
            # plt.tight_layout()
            plt.savefig(pngfile)    
            plt.close()


            pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tosga_trend_'+str(ybgnt)+'-'+str(yendt)+'_annmean.png'
            print(pngfile)
            fig = plt.figure(figsize=(10,4))
            ax = fig.add_subplot(111)

            ax.bar(1/(nb+1)+np.arange(nms), trdMs.T[-1], width = 1/(nb+1), color='grey', edgecolor='k')
            ax.errorbar(1/(nb+1)+np.arange(nms), trdMs.T[-1], yerr = trdSs.T[-1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')
            ax.bar(0.5+nms, trdo, width = 1/(nb+1), color='grey', edgecolor='k')
            ax.set_xlim(0, nms+1)
            ax.set_ylim(0, tmax)
            ax.set_yticks(np.linspace(0,tmax,tint))
            ax.set_xticks(0.5+np.arange(nms+1))
            ax.set_xticklabels(np.r_[models, ['COBE-SST2']])
            ax.tick_params(axis='x', labelrotation=15)
            # ax.tick_params(axis='x', labelrotation=30)
            # ax.legend(loc='upper left')
            plt.tight_layout()
            plt.savefig(pngfile)    
            plt.close()


        if scenario == scenarios[0]:
            tosgaMems = tosgaMem.copy()[np.newaxis]
            tasgaMems = tasgaMem.copy()[np.newaxis]
            tosgaeofems = tosgaeofem.copy()[np.newaxis]
            tosgarcems = tosgarcem.copy()[np.newaxis]
            trdMss = trdMs[np.newaxis]
            trdSss = trdSs[np.newaxis]
            trdrcs = trdrc[np.newaxis]
            if ybgnp <= ybgnt:
                tosgarcemhs = tosgarcemh.copy()[np.newaxis]
                trdrchs = trdrch[np.newaxis]
        else:
            tosgaMems = np.vstack((tosgaMems, tosgaMem[np.newaxis]))
            tasgaMems = np.vstack((tasgaMems, tasgaMem[np.newaxis]))
            tosgaeofems = np.vstack((tosgaeofems, tosgaeofem[np.newaxis]))
            tosgarcems = np.vstack((tosgarcems, tosgarcem[np.newaxis]))
            trdMss = np.vstack((trdMss, trdMs[np.newaxis]))
            trdSss = np.vstack((trdSss, trdSs[np.newaxis]))
            trdrcs = np.vstack((trdrcs, trdrc[np.newaxis]))
            if ybgnp <= ybgnt:
                tosgarcemhs = np.vstack((tosgarcemhs, tosgarcemh[np.newaxis]))
                trdrchs = np.vstack((trdrchs, trdrch[np.newaxis]))
            
    tosgaannMems = np.average(tosgaMems, axis=-1, weights=day)
    tasgaannMems = np.average(tasgaMems, axis=-1, weights=day)    

    # if np.size(scenarios) > 1:
    if tgt == 'ssp3s':
        figdir = 'fig/cmip6/EMS'+str(nms).zfill(2)+'/ssp3s/tostasga/'
        if os.path.isdir(figdir) == False:
            os.makedirs(figdir)

        nb = 2
        col = col2
    #     pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_2081-2100-1995-2014_annmean.png'
        pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_2081-2100-1995-2014_annmean.png'
        print(pngfile)
        fig, ax = plt.subplots(figsize=(11,3))    
        for n in range(np.size(scenarios)-1, -1, -1):
            ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMss[n].T[1], width = 1/(nb+1), color=col[nb*n], label = 'SST [(2081-2100) - (1995-2014)]', edgecolor='k')
            ax.bar(nb/(nb+1)+np.arange(nms), trdMss[n].T[3], width = 1/(nb+1), color=col[nb*n+1], label = 'SAT [(2081-2100) - (1995-2014)]', edgecolor='k')

            ax.errorbar(nb/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

        ax.set_xlim(0, nms)
        ax.set_ylim(0, tmax)
        ax.set_yticks(np.linspace(0, tmax, tint))
        ax.set_xticks(0.5+np.arange(nms))
        ax.set_xticklabels(list(models))
        ax.tick_params(axis='x', labelrotation=15)
        # ax.legend(loc='upper left')
        plt.tight_layout()
        plt.savefig(pngfile)    
        plt.close()


        pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_sep_2081-2100-1995-2014_annmean.png'
        print(pngfile)
        fig, ax = plt.subplots(figsize=(11,3))    
        for n in range(np.size(scenarios)-1, -1, -1):
            ax.bar((nb-1+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), trdMss[n].T[1], width = 1/(nb*np.size(scenarios)+1), color=col[nb*n], label = 'SST [(2081-2100) - (1995-2014)]', edgecolor='k')
            ax.bar((nb+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), trdMss[n].T[3], width = 1/(nb*np.size(scenarios)+1), color=col[nb*n+1], label = 'SAT [(2081-2100) - (1995-2014)]', edgecolor='k')

            ax.errorbar((nb+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

        ax.set_xlim(0, nms)
        ax.set_ylim(0, tmax)
        ax.set_yticks(np.linspace(0, tmax, tint))
        ax.set_xticks(0.5+np.arange(nms))
        ax.set_xticklabels(list(models))
        ax.tick_params(axis='x', labelrotation=15)
        # ax.legend(loc='upper left')
        plt.tight_layout()
        plt.savefig(pngfile)    
        plt.close()


        nb = 1
        cas = True
        col = col2
        pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tasga_trend_2081-2100-1995-2014_annmean.png'
        print(pngfile)
        # fig = plt.figure(figsize=(10,4))
        # fig, ax = plt.subplots(figsize=(11,3))    
        fig, ax = plt.subplots(figsize=(8,2.5))    
        for n in range(np.size(scenarios)-1, -1, -1):
            ax.bar(nb/(nb+1)+np.arange(nms), trdMss[n].T[3], width = 1/(nb+1), color=col[2*n+1], label = 'SAT [(2081-2100) - (1995-2014)]', edgecolor='k')
            ax.errorbar(nb/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')
        if cas:
            for n in range(np.size(scenarios)-1, -1, -1):
                ax.bar(nb/(nb+1)+nms, tcn[n], width = 1/(nb+1), color=col[2*n+1], edgecolor='k')
                ax.errorbar(nb/(nb+1)+np.arange(nms,nms+1)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn[n:n+1], yerr = ter[n:n+1].T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

            ax.set_xlim(0, nms+1)
            ax.set_xticks(0.5+np.arange(nms+1))
            ax.set_xticklabels(np.r_[models, ['Assessment']])
        else:
            ax.set_xlim(0, nms)
            ax.set_xticks(0.5+np.arange(nms))
            ax.set_xticklabels(list(models))

        ax.set_ylim(0, tmax)
        ax.set_yticks(np.linspace(0, tmax, tint))
        ax.tick_params(axis='x', labelrotation=15)
        # ax.legend(loc='upper left')
        plt.tight_layout()
        plt.savefig(pngfile)    
        plt.close()

    #     # # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_'+ yearc+'_annmean.png'
    #     # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_'+ yearc+'_annmean.png'
    #     # print(pngfile)
    #     # fig, ax = plt.subplots(figsize=(11,3))    
    #     # for n in range(np.size(scenarios)-1, -1, -1):
    #     #     ax.bar((nb-2)/(nb+1)+np.arange(nms), trdMss[n].T[0], width = 1/(nb+1), color=col[nb*n], label = 'SST [(2081-2100) - (1995-2014)]', edgecolor='k')
    #     #     ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMss[n].T[1], width = 1/(nb+1), color=col[nb*n+1], label = 'SAT [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #     ax.bar(nb/(nb+1)+np.arange(nms), trdMss[n].T[2], width = 1/(nb+1), color=col[nb*n+2], label = 'SAT [(2081-2100) - (1850-1900)]', edgecolor='k')

    #     #     # ax.plot(1/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #     # ax.errorbar(1/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[0], yerr = trdSss[n].T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

    #     #     # ax.plot(2/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #     # ax.errorbar(2/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[1], yerr = trdSss[n].T[1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

    #     #     # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')
    #     #     # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[2], yerr = trdSss[n].T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

    #     #     # ax.plot(1/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #     # ax.plot(2/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #     # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

    #     #     ax.plot((nb-2)/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #     ax.plot((nb-1)/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #     ax.errorbar(nb/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

    #     #     if nb == 4:
    #     #         ax.bar(1/(nb+1)+np.arange(nms), trdrcs[n], width = 1/(nb+1), color=col[nb*n+3], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #         ax.plot(1/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdrc[n]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)


    #     # ax.set_xlim(0, nms)
    #     # ax.set_ylim(0, tmax)
    #     # ax.set_xticks(0.5+np.arange(nms))
    #     # ax.set_xticklabels(list(models))
    #     # ax.tick_params(axis='x', labelrotation=15)
    #     # # ax.legend(loc='upper left')
    #     # plt.tight_layout()
    #     # plt.savefig(pngfile)    
    #     # plt.close()



    #     # # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_sep_'+ yearc+'_annmean.png'
    #     # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_sep_'+ yearc+'_annmean.png'
    #     # print(pngfile)
    #     # fig, ax = plt.subplots(figsize=(11,3))    
    #     # for n in range(np.size(scenarios)-1, -1, -1):
    #     #     ax.bar((nb-2+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), trdMss[n].T[0], width = 1/(nb*np.size(scenarios)+1), color=col[3*n], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #     ax.bar((nb-1+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), trdMss[n].T[1], width = 1/(nb*np.size(scenarios)+1), color=col[3*n+1], label = 'SAT [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #     ax.bar((nb+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), trdMss[n].T[2], width = 1/(nb*np.size(scenarios)+1), color=col[3*n+2], label = 'SAT [(2081-2100) - (1850-1900)]', edgecolor='k')

    #     #     # ax.plot(1/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #     # ax.errorbar(1/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[0], yerr = trdSss[n].T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

    #     #     # ax.plot(2/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #     # ax.errorbar(2/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[1], yerr = trdSss[n].T[1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

    #     #     # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')
    #     #     # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[2], yerr = trdSss[n].T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

    #     #     ax.plot((nb-2+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #     ax.plot((nb-1+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #     ax.errorbar((nb+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

    #     #     if nb == 4:
    #     #         ax.bar((nb-3+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), trdrcs[n], width = 1/(nb*np.size(scenarios)+1), color=col[3*n], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #         ax.plot((nb-3+nb*n)/(nb*np.size(scenarios)+1)+np.arange(nms), tcn2[n]*trdrcs[n]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)

    #     # ax.set_xlim(0, nms)
    #     # ax.set_ylim(0, tmax)
    #     # ax.set_xticks(0.5+np.arange(nms))
    #     # ax.set_xticklabels(list(models))
    #     # ax.tick_params(axis='x', labelrotation=15)
    #     # # ax.legend(loc='upper left')
    #     # plt.tight_layout()
    #     # plt.savefig(pngfile)    
    #     # plt.close()


    #     # if yend > 2014:
    #     #     # pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tos_timeseries_tostasga_trend'+str(nb)+'_'+ yearc+'_annmean.png'
    #     #     pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tos_timeseries_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_'+ yearc+'_annmean.png'
    #     #     print(pngfile)
    #     #     fig = plt.figure(figsize=(11,8), constrained_layout=True)
    #     #     # fig = plt.figure(figsize=(11,8))
    #     #     gs = gridspec.GridSpec(int(nms/4)+1, 4, figure=fig)
    #     #     for nm in range(nms):
    #     #         ax = fig.add_subplot(gs[int(nm/4),np.mod(nm,4)])
    #     #         for n in range(np.size(scenarios)):
    #     #             # tmp = np.average(tosgaMems[n,nm,2015-ybgn:], axis=-1, weights=day)
    #     #             # ref = np.mean(tmp[2021-2015:2041-2015])
    #     #             # # tmp = signal.filtfilt(b, a, tmp, axis=0, method = 'gust') - ref
    #     #             # tmp = tmp - ref
    #     #             # # ax.plot(np.arange(2015,yend+1), tmp, 'r', label = 'RAW')
    #     #             # ax.plot(np.arange(2015,yend+1), tmp, color = col[nb*n])
    #     #             ax.set_title(models[nm])
    #     #             ref = np.mean(tosgaeofems[n,nm,:,2021-2015:2041-2015], axis=-1)
    #     #             if nb == 4:
    #     #                 coltmp  =col[nb*n+3]
    #     #             else:
    #     #                 coltmp  =col[nb*n+1]
    #     #             # for ne in range(ness[n][nm]):                        
    #     #             #     ax.plot(np.arange(2015,yend+1), tosgaeofems[n,nm,ne]-ref[ne], color = coltmp, linestyle = lts[ne], label = titles[ne][:3])            
    #     #             # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])-tmp, 'k', label = 'EOFs - RAW')
    #     #             ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofems[n,nm,:ness[n][nm]], axis=0)-np.sum(ref[:ness[nf][nm]]), coltmp)
    #     #             # ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofem[nm,:ness[nf][nm]], axis=0)-np.sum(ref[:ness[nf][nm]])-tmp, 'k')
    #     #             if (tcn[n]-ter[n][0]>trdMss[n,nm,2]) or (tcn[n]+ter[n][1]<trdMss[n,nm,2]) or (n == 2):
    #     #                 sf = tcn2[n]/trdMss[n,nm,1]
    #     #                 # for ne in range(ness[n][nm]):
    #     #                 #     # ax.plot(np.arange(2015,yend+1), sf*(tosgaeofem[nm,ne]-ref[ne]), 'g', linestyle = lts[ne], label = titles[ne][:3])            
    #     #                 #     ax.plot(np.arange(2015,yend+1), sf*(tosgaeofems[n,nm,ne]-ref[ne]), color = col[nb*n+2], linestyle = lts[ne]) 
    #     #                 ax.plot(np.arange(2015,yend+1), sf * (np.sum(tosgaeofems[n,nm,:ness[n][nm]], axis=0)-np.sum(ref[:ness[n][nm]])), color = col[nb*n+2])
                    
                
    #     #         ax.set_xlim(2010,2100)
    #     #         ax.set_xticks(np.linspace(2010,2100,4))
    #     #         ax.set_ylim(tmin1, tmax1)
    #     #         ax.set_yticks(np.linspace(tmin1,tmax1,tint1))
    #     #         # ax.set_ylim(-0.6, 2.4)
    #     #         # ax.set_yticks(np.arange(-0.6,2.5,0.6))
    #     #         # ax.legend(loc = 'lower right')
    #     #         # ax.legend(loc = 'upper left')

    #     #     ax = fig.add_subplot(gs[int((nms+1)/4),np.mod(nms,4):])    
    #     #     for n in range(np.size(scenarios)-1, -1, -1):
    #     #         ax.bar((nb-2)/(nb+1)+np.arange(nms), trdMss[n].T[0], width = 1/(nb+1), color=col[nb*n], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #         ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMss[n].T[1], width = 1/(nb+1), color=col[nb*n+1], label = 'SAT [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #         ax.bar(nb/(nb+1)+np.arange(nms), trdMss[n].T[2], width = 1/(nb+1), color=col[nb*n+2], label = 'SAT [(2081-2100) - (1850-1900)]', edgecolor='k')

    #     #         # ax.plot(1/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #         # ax.errorbar(1/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[0], yerr = trdSss[n].T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')
                
    #     #         # ax.plot(2/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #         # ax.errorbar(2/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[1], yerr = trdSss[n].T[1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')
                
    #     #         # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')
    #     #         # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[2], yerr = trdSss[n].T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

    #     #         # ax.plot(1/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #         # ax.plot(2/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #         # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')
                
    #     #         ax.plot((nb-2)/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #         ax.plot((nb-1)/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #         ax.errorbar(nb/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

    #     #         if nb == 4:
    #     #             ax.bar(1/(nb+1)+np.arange(nms), trdrcs[n], width = 1/(nb+1), color=col[nb*n+3], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #             ax.plot(1/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdrc[n]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)

    #     #     ax.set_xlim(0, nms)
    #     #     ax.set_ylim(0, tmax)
    #     #     ax.set_xticks(0.5+np.arange(nms))
    #     #     ax.set_xticklabels(list(models))
    #     #     ax.tick_params(axis='x', labelrotation=15)
    #     #     # ax.legend(loc='upper left')
    #     #     plt.tight_layout()
    #     #     plt.savefig(pngfile)    
    #     #     plt.close()


    #     # #     pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tos_timeseries_rcmod_tostasga_trend'+str(nb)+'_'+ yearc+'_annmean.png'
    #     #     pngfile = figdir+'EMS'+str(nms).zfill(2)+'_tos_timeseries_rcmod_tostasga_trend'+str(nb)+'_eof_'+str(ybgnp)+'-'+str(yendp)+fnadd+'_'+ yearc+'_annmean.png'
    #     #     print(pngfile)
    #     #     fig = plt.figure(figsize=(11,8), constrained_layout=True)
    #     #     # fig = plt.figure(figsize=(11,8))
    #     #     gs = gridspec.GridSpec(int(nms/4)+1, 4, figure=fig)
    #     #     for nm in range(nms):
    #     #         ax = fig.add_subplot(gs[int(nm/4),np.mod(nm,4)])
    #     #         for n in range(np.size(scenarios)):
    #     #             ax.set_title(models[nm])
    #     #             ax.plot(np.arange(2015,yend+1), np.sum(tosgaeofems[n,nm,:ness[n][nm]], axis=0)-np.sum(ref[:ness[nf][nm]]), coltmp)
    #     #             if (tcn[n]-ter[n][0]>trdMss[n,nm,2]) or (tcn[n]+ter[n][1]<trdMss[n,nm,2]) or (n == 2):
    #     #                 sf = tcn2[n]/trdMss[n,nm,1]
    #     #             else:
    #     #                 sf = 1
    #     #             ax.plot(np.arange(2015,yend+1), sf * (np.sum(tosgaeofems[n,nm,:ness[n][nm]], axis=0)-np.sum(ref[:ness[n][nm]])), color = col[nb*n+1])                    
                
    #     #         ax.set_xlim(2010,2100)
    #     #         ax.set_xticks(np.linspace(2010,2100,4))
    #     #         ax.set_ylim(-0.6, 2.4)
    #     #         ax.set_yticks(np.arange(-0.6,2.5,0.6))
    #     #         # ax.legend(loc = 'lower right')
    #     #         # ax.legend(loc = 'upper left')

    #     #     ax = fig.add_subplot(gs[int((nms+1)/4),np.mod(nms,4):])    
    #     #     for n in range(np.size(scenarios)-1, -1, -1):
    #     #         ax.bar((nb-2)/(nb+1)+np.arange(nms), trdMss[n].T[0], width = 1/(nb+1), color=col[nb*n], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #         ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMss[n].T[1], width = 1/(nb+1), color=col[nb*n+1], label = 'SAT [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #         ax.bar(nb/(nb+1)+np.arange(nms), trdMss[n].T[2], width = 1/(nb+1), color=col[nb*n+2], label = 'SAT [(2081-2100) - (1850-1900)]', edgecolor='k')

    #     #         # ax.plot(1/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #         # ax.errorbar(1/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[0], yerr = trdSss[n].T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')
                
    #     #         # ax.plot(2/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #         # ax.errorbar(2/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[1], yerr = trdSss[n].T[1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')
                
    #     #         # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-1.25)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')
    #     #         # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-0.66)/(nb+1)/(np.size(scenarios)+1), trdMss[n].T[2], yerr = trdSss[n].T[0], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')

    #     #         # ax.plot(1/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #         # ax.plot(2/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #         # ax.errorbar(3/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')
                
    #     #         ax.plot((nb-2)/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdMss[n].T[0]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)
    #     #         ax.plot((nb-1)/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn2[n], nms), 'o', color = 'grey', markersize=4)
    #     #         ax.errorbar(nb/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

    #     #         if nb == 4:
    #     #             ax.bar(1/(nb+1)+np.arange(nms), trdrcs[n], width = 1/(nb+1), color=col[nb*n+3], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
    #     #             ax.plot(1/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), tcn2[n]*trdrc[n]/trdMss[n].T[1], 'o', color = 'grey', markersize=4)

    #     #     ax.set_xlim(0, nms)
    #     #     ax.set_ylim(0, tmax)
    #     #     ax.set_xticks(0.5+np.arange(nms))
    #     #     ax.set_xticklabels(list(models))
    #     #     ax.tick_params(axis='x', labelrotation=15)
    #     #     # ax.legend(loc='upper left')
    #     #     plt.tight_layout()
    #     #     plt.savefig(pngfile)    
    #     #     plt.close()

def rmn(var, nrm, axis=0):
    if np.size(np.shape(var)) == 1:
        varrm = np.convolve(var, np.ones(nrm)/nrm, mode = 'valid')
    else:
        if axis==0:
            varrm = var[nrm-1:]/nrm
            for n in range(1, nrm):
                varrm = varrm + var[nrm-n-1:-n]/nrm
            
    return varrm 
        
    
def configulation():
    global ifdir, mdir, esms, ifscr, ifptn

    ifdir = varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/'
    scdir = ifc.scnr2scnrdir(scenario)
    TID = ifc.TableID(varname)
    mdir = ifdir+scdir+scenario+'/'+TID+'/'+varname+'/'+model
    if os.path.isdir(mdir):
        esms = np.sort(os.listdir(mdir)).astype(object)
        esma = np.array([], 'object')
        esmb = np.array([], 'object')
        esmc = np.array([], 'object')
        for esm in esms:            
            fnameins = ifc.input_file_cmips(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = False, showcomment=False)
            if int(np.sort(fnameins)[-1][-9:-5]) < yend:
                continue
            if int(np.sort(fnameins)[0][-16:-12]) > ybgn:
                continue
            if ('CanESM5' in model)*('p1f' in esm):
                continue
            if ('CNRM-ESM2-1' in model)*('126' in scenario)*('r4' in esm):
                continue
            if esm[2] == 'i':
                if (esm[3:5] == '1p'):
                    esma = np.append(esma, esm)        
                # esma = np.append(esma, esm)        
            if esm[3] == 'i':
                esmb = np.append(esmb, esm)
            if esm[4] == 'i':
                esmc = np.append(esmc, esm)
        esms = np.r_[esma, esmb, esmc]
        # print(esms)        
    else:
        esms = []

    nesm = np.size(esms)
    if yend > 2014:
        yearc = '2015-2100'
    else:
        yearc = '1850-2014'


    if os.path.isdir(mdir):
        esmtmp = np.sort(os.listdir(mdir)).astype(object)
        esma = np.array([], 'object')
        esmb = np.array([], 'object')
        esmc = np.array([], 'object')
        for esm in esmtmp:            
            fnameins = ifc.input_file_cmips(varname, model, scenario, ybgn = 2015, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = False, showcomment=False)
            if int(np.sort(fnameins)[-1][-9:-5]) < yend:
                continue
            if int(np.sort(fnameins)[0][-16:-12]) > 2015:
                continue
            if ('CanESM5' in model)*('p1f' in esm):
                continue
            if ('CNRM-ESM2-1' in model)*('126' in scenario)*('r4' in esm):
                continue
            if esm[2] == 'i':
                if (esm[3:5] == '1p'):
                    esma = np.append(esma, esm)        
                # esma = np.append(esma, esm)        
            if esm[3] == 'i':
                esmb = np.append(esmb, esm)
            if esm[4] == 'i':
                esmc = np.append(esmc, esm)
        esmtmp = np.r_[esma, esmb, esmc]
        # print(esms)        


    fnadd = ''
    if clp:
        if order == 1:
            oth = 'st_'
        elif order == 2:
            oth = 'nd_'
        elif order == 3:
            oth = 'rd_'
        else:
            oth = 'th_'
        fnadd = fnadd+'_'+str(int(coy))+'ycutoff_'+str(order)+oth+lpt 

    ofdir = varsrv.datadirname()+'/TSE-C/CMIP_trend/'+model+'/'+scenario+'/'
        
    intname = '_Oann_'
    # ofbase = ofdir + varname + '_eofXX' + fnadd
    ofbase = ofdir + varname + '_eofs' + fnadd
    ofsuff = intname + model + '_' + scenario + '_001-' + str(np.size(esmtmp)).zfill(3)+'EM_1x1_'+yearc

    ifscr = ofbase + '_scr' + ofsuff + '.dat'
    ifptn = ofbase + '_ptn' + ofsuff + '.nc'

    
def data():
    global lon, lat, depth
    global tos, tosems, tosM, tosS
    global tosga, tosgaems, tosgaM, tosgaS, tosgamonM, tosgamonS, tosgaannM, tosgaannS
    global tas, tasems, tasM, tasS
    global tasga, tasgaems, tasgaM, tasgaS, tasgamonM, tasgamonS, tasgaannM, tasgaannS
    global tosgaeofs
    global scenario
    global nesm, fnadd

    nesm = np.size(esms)
    # if os.path.isdir(mdir+'/001-'+str(nesm).zfill(3)+'EM'):
    #     fnameins = ifc.input_file_cmips(varname+'ga', model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = False, showcomment=False, suff = '.dat')
                
    for n in range(nesm):
        esm = esms[n]
        fnameinso = ifc.input_file_cmips(varnames[0]+'ga', model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = False, showcomment=False, suff = '.dat')
        fnameinsa = ifc.input_file_cmips(varnames[1]+'ga', model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = False, showcomment=False, suff = '.dat')

        # if int(np.sort(fnameinso)[-1][-10:-6]) == 2300:
        #     os.remove(fnameinso[-1])
        # if int(np.sort(fnameinsa)[-1][-10:-6]) == 2300:
        #     os.remove(fnameinsa[-1])
        
        if int(np.sort(fnameinso)[-1][-10:-6]) < yend:
            continue
        if int(np.sort(fnameinso)[0][-17:-13]) > ybgn:
            continue
        for nf in range(np.size(fnameinso)):
            if nf == 0:
                tosga = np.fromfile(fnameinso[nf], '<f')
            else:
                tosga = np.r_[tosga, np.fromfile(fnameinso[nf], '<f')]


        if int(np.sort(fnameinsa)[-1][-10:-6]) < yend:
            continue
        if int(np.sort(fnameinsa)[0][-17:-13]) > ybgn:
            continue
        for nf in range(np.size(fnameinsa)):
            if nf == 0:
                tasga = np.fromfile(fnameinsa[nf], '<f')
            else:
                tasga = np.r_[tasga, np.fromfile(fnameinsa[nf], '<f')]

        if n == 0:
            tosgaems = tosga.copy().reshape(1,-1,12)
            tasgaems = tasga.copy().reshape(1,-1,12)
        else:
            tosgaems = np.vstack((tosgaems, tosga.reshape(1,-1,12)))
            tasgaems = np.vstack((tasgaems, tasga.reshape(1,-1,12)))

    tosgaM = np.mean(tosgaems, axis=0)
    tosgaS = np.std(tosgaems, axis=0)
    tosgamonM = np.mean(tosgaM, axis=0)
    tosgamonS = np.std(tosgaM, axis=0)
    tosgaannM = np.mean(np.average(tosgaM, axis=1, weights=day), axis=0)
    tosgaannS = np.std(np.average(tosgaM, axis=1, weights=day), axis=0)

    tasgaM = np.mean(tasgaems, axis=0)
    tasgaS = np.std(tasgaems, axis=0)
    tasgamonM = np.mean(tasgaM, axis=0)
    tasgamonS = np.std(tasgaM, axis=0)
    tasgaannM = np.mean(np.average(tasgaM, axis=1, weights=day), axis=0)
    tasgaannS = np.std(np.average(tasgaM, axis=1, weights=day), axis=0)

    mon = 0
    nes = 3
    if yendp > 2014:
        lon, lat, vfrm, pcnm, cvnm, tosMM, tosMVm, area, fnadd = teem.ReadEOF(mon, mon, model, varname, scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedgp, nes = nes, cout = False) 
    else:
        lon, lat, vfrm, pcnm, cvnm, tosMM, tosMVm, area, fnadd = teem.ReadEOF(mon, mon, model, varname, 'historical', esmsh, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedgp, nes = nes, cout = False) 


    # esmout = cd.EsmEMout(esms)
    # fnameins = cd.datafiles(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM')

    esmout = cd.EsmEMout(esmsh)
    fnameinhs = cd.datafiles(varname, model, 'historical', ybgn = ybgn, yend = 2014, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM')

    esmout = cd.EsmEMout(esms)
    fnameinss = cd.datafiles(varname, model, scenario, ybgn = 2015, yend = yend, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM')

    fnameins = np.r_[fnameinhs, fnameinss]
    lon, lat, time, tosM = cd.ReadData2d(fnameins, varname, ybgn, yend)
    tosM = tosM.reshape(-1,12,180,360)    
    tosM = np.average(tosM, axis=1, weights = day)

    # if clp:
    #     # tosM = lp.lowpass(tosM, coy, filttyp = lpt)
    #     if clpp:
    #         tosM = lp.lowpass(tosM, coy, filttyp = lpt)

    tosMM0 = np.mean(tosM[ybgnp-ybgn:yendp-ybgn+1], axis=0)
    tosMA = tosM - tosMM0
    
    for n in range(nes):
        prjt0 = np.sum(tosMA*cvnm[0,n]*area, axis=(-2,-1))/np.sum(cvnm[0,n]*cvnm[0,n]*area, axis=(-2,-1))
        if n == 0:
            prjt = prjt0[np.newaxis]
        else:
            prjt = np.vstack((prjt, prjt0[np.newaxis]))

    if clp:
        if clpp:
            prjt[:,ybgnp-ybgn:yendp-ybgn+1] = pcnm

    # nes = 3
    # nc = netCDF4.Dataset(ifptn, 'r')
    # lon = nc.variables['lon'][:]
    # lat = nc.variables['lat'][:]
    # cvn = nc.variables[varname][:nes]

    # if yend > 2014:
    #     pcn = np.fromfile(ifscr, '<f').reshape(86,86)[:nes]
    
    # msk = 1 - cvn[0].mask.astype(float)
    # area = msk * np.cos(np.deg2rad(lat)[:,np.newaxis])
    # tosgaeofs = (pcn.T * np.sum(cvn * area, axis=(-2,-1))/np.sum(area)).T
    tosgaeofs = (prjt[:nes].T * np.sum(cvnm[0,:nes] * area, axis=(-2,-1))/np.sum(area)).T

def read_obs(ybgn, yend):

    # # fbase = '/pub/Obs/Ocean/M.Ishii/cobe-sst2/cobe-sst2.'
    # # dam = 3    
    # fbase =  '/home/maish/pub/cobe-sst2/orig/sst-glb.'
    # dam = 5

    # year = ybgn
    # grbf = pygrib.open(fbase+str(year)+'.dat')
    # lon0 = grbf.message(1).data()[2][0]
    # lat0 = grbf.message(1).data()[1].T[0]
    # im = np.size(lon0); jm = np.size(lat0)

    # n0 = 1
    # nn = 0
    # for year in range(ybgn, yend+1):
    #     print(year)
    #     grbf = pygrib.open(fbase+str(year)+'.dat')
    #     for mon in range(12):
    #         var0 = grbf.message(dam*mon+n0).data()[0]            

    #         if nn == 0:
    #             var = var0.reshape(1,jm,im)
    #         else:
    #             var = np.ma.concatenate([var, var0.reshape(1,jm,im)], axis=0)
            
    #         nn += 1

    # var = var.reshape(-1,12,jm,im)

    # fbase =  varsrv.datadirname()+'/obs/SST/CLIM_SRV/netCDF/cobe-sst2.'
    fbase =  varsrv.datadirname()+'/obs/SST/COBESST2_CLIMSRV/netCDF/cobe-sst2.'
    for year in range(ybgn, yend+1):
        nc = netCDF4.Dataset(fbase+str(year)+'.nc')
        var0 = nc.variables['WTMP_surface'][:]
        if year == ybgn:
            var = var0.copy()
        else:
            var = np.ma.concatenate([var, var0.copy()], axis=0)
            
    # lon0 = nc.variables['lon'][:]
    # lat0 = nc.variables['lat'][:]
    lon0 = nc.variables['longitude'][:]
    lat0 = nc.variables['latitude'][:]
    im = np.size(lon0); jm = np.size(lat0)
    var = var.reshape(-1,12,jm,im)

    return lon0, lat0, var

    

if __name__ == '__main__':
    main()
    # for scenario in scenarios:
    #     main()
