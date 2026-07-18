import os
import sys
import numpy as np
import calendar
import matplotlib.pyplot as plt
import matplotlib.cm as cm
pldir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(pldir+'.')
import figconf as ff
sys.path.append(pldir+"../cmip")
import cmip.cmip_data as cd
# sys.path.append("../machine")
sys.path.append(pldir+"../machine")
import varsrv
import matplotlib.gridspec as gridspec
from scipy import signal
import tos_eof_em_em_mm as teem
sys.path.append(pldir+"../ANL/filter")
# sys.path.append("../ANL/filter")
import lowpass as lp
# sys.path.append("../obs")
sys.path.append(pldir+'../obs')
import obs.read_sst_module as rs
import esms_user as em
import seaborn as sns
sns.set_theme(style = 'whitegrid', font_scale = 1.)


ybgn = 1850; yend = 2100
# dpi = None
dpi = 900
nf = 2

def main(ybgn, yend, dpi = None, nf = 2):

    figdir = ff.figdir(dpi = dpi)
    
    fontsize = 10
    plt.rcParams['font.size'] = fontsize    
    plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    # figdir = 'fig/20250919/'    
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)
    
    day = calendar.mdays[1:]
    
    models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    
    nb = 2
    tcn = [.9, 1.8, 3.5]
    ter = np.abs((np.array([[0.5,1.2,2.4], [1.5,2.6,4.8]]) - tcn).T)    

    col = ['b', 'darkblue', 'orange', 'darkorange', 'r', 'darkred']
    
    scenarios = ['ssp126', 'ssp245', 'ssp585']    
    for scenario in scenarios:
        nms = np.size(models)    
        for nm in range(nms):
            model = models[nm]
            print(model, scenario)
            
            tosgaems, tasgaems = data(scenario, model, ybgn, yend)            
            
            tosgaannems = np.average(tosgaems, axis=-1, weights=day)
            tasgaannems = np.average(tasgaems, axis=-1, weights=day)
            trds = np.array([np.mean(tosgaannems.T[-20:],axis=0)-np.mean(tosgaannems.T[1995-ybgn:2015-ybgn], axis=0), 
                             np.mean(tasgaannems.T[-20:],axis=0)-np.mean(tasgaannems.T[1995-ybgn:2015-ybgn], axis=0)])

            if nm == 0:
                trdMs = np.mean(trds, axis=1)[np.newaxis]
                trdSs =  np.std(trds, axis=1)[np.newaxis]
            else:
                trdMs = np.vstack((trdMs, np.mean(trds, axis=1)[np.newaxis]))
                trdSs = np.vstack((trdSs,  np.std(trds, axis=1)[np.newaxis]))
        
        if scenario == scenarios[0]:
            trdMss = trdMs[np.newaxis]
            trdSss = trdSs[np.newaxis]
        else:
            trdMss = np.vstack((trdMss, trdMs[np.newaxis]))
            trdSss = np.vstack((trdSss, trdSs[np.newaxis]))        

    tmax = 6.4; tint = 5            
    # pngfile = figdir+'fig2.png'
    pngfile = figdir+'fig'+str(nf)+'.png'        
    print(pngfile)
    fig, ax = plt.subplots(figsize=(8,2.5))        
    for n in range(np.size(scenarios)-1, -1, -1):
        ax.bar((nb-1)/(nb+1)+np.arange(nms), trdMss[n].T[0], width = 1/(nb+1), color=col[nb*n], label = 'SST [(2081-2100) - (1995-2014)]', edgecolor='k')
        ax.bar(nb/(nb+1)+np.arange(nms), trdMss[n].T[1], width = 1/(nb+1), color=col[nb*n+1], label = 'SAT [(2081-2100) - (1995-2014)]', edgecolor='k')
        
        ax.errorbar(nb/(nb+1)+np.arange(nms)+(n-1)/(nb+1)/(np.size(scenarios)+1), np.tile(tcn[n], nms), yerr = np.tile(ter[n], (nms,1)).T, fmt='o', markersize=4, ecolor='grey', markeredgecolor = "grey", capsize=3, color = 'grey')

    ax.text(-0.03, 1.06, r"[${}^\circ {\rm C}$]", transform=ax.transAxes, ha='center', va = 'bottom')        
    ax.set_xlim(0, nms)
    ax.set_ylim(0, tmax)
    ax.set_yticks(np.linspace(0, tmax, tint))
    ax.set_xticks(0.5+np.arange(nms))
    ax.set_xticklabels(list(models))
    ax.tick_params(axis='x', labelrotation=15)
    plt.tight_layout()
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)    
    plt.close()

    
def data(scenario, model, ybgn, yend, ifdir = varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/'):

    esms = em.esms_user(scenario, model, ybgn, yend)         
    nesm = np.size(esms)
    for n in range(nesm):
        esm = esms[n]
        fnameinso = cd.datafiles('tosga', model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = False, showcomment=False, suff = '.dat')
        fnameinsa = cd.datafiles('tasga', model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = False, showcomment=False, suff = '.dat')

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

    return tosgaems, tasgaems


if __name__ == '__main__':
    main(ybgn, yend, dpi = dpi, nf = nf)
