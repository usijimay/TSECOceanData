import os
import sys
import numpy as np
import calendar
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import seaborn as sns
pldir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(pldir+'.')
import figconf as ff
sys.path.append(pldir+"../cmip")
import cmip.cmip_data as cd
sys.path.append(pldir+"../machine")
import varsrv
import matplotlib.gridspec as gridspec
from scipy import signal
import tos_eof_em_em_mm as teem
sys.path.append(pldir+"../ANL/filter")
import lowpass as lp
sys.path.append(pldir+'../obs')
import obs.read_sst_module as rs
import esms_user as em

sns.set_theme(style = 'whitegrid', font_scale = 1.)

ybgn = 1850; yend = 2100
ybgnt = 1961; yendt = 2020
ybgnr = ybgnt; yendr = yendt
ybgno = ybgn; yendo = 2022

ybgnp = 1855; yendp = 2025; ycedgp = 5
scenario = 'ssp245'
models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
          'IPSL-CM6A-LR', 'MIROC6', 
          'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
nes = [2,2,1,2,1,2,2,2,2]
cem = True

varname = 'tos'

clp = True
lpt = 'butter'; order = 1; coy = 10
ctd = False
tdt = 'linear'
shsm = True
clpp = True
clpo = False

nf = 1
# dpi = None
dpi = 900

def main(dpi = None, nf = 1):

    ERR = -9.99e33
    figdir = ff.figdir(dpi = dpi)
    
    nmadd = 0
    if cem:
        nmadd += 1

    moda = list(map(lambda x:x[:2], models))
    day = calendar.mdays[1:]    
    ERR = -9.99e33
    yearc = str(ybgn) +'-'+ str(yend)
    nms = np.size(models)    
    for nm in range(nms):
        model = models[nm]
        print(nm, nms, model)
        
        ifdir = varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/'
        esms = em.esms_user(scenario, model, ybgn, yend)     
        tosgaems, tosgaeofs = data(scenario, model, esms, ybgn = ybgn, yend = yend, ybgnp = ybgnp, yendp = yendp, ycedgp = ycedgp, ifdir = ifdir, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order = order, coy = coy)
        tosgaannems = np.average(tosgaems, axis=-1, weights=day)
        
        trd = 10*np.polyfit(np.arange(ybgnt, yendt+1), tosgaannems.T[ybgnt-ybgn:yendt+1-ybgn], 1)[:1]
            
        if nm == 0:
            tosgaMem = np.mean(tosgaems, axis=0).reshape(1,-1,12)
            tosgaeofem = tosgaeofs[np.newaxis]
            trdMs = np.mean(trd, axis=1)
            trdSs =  np.std(trd, axis=1)
        else:
            tosgaMem = np.vstack((tosgaMem, np.mean(tosgaems, axis=0).reshape(1,-1,12)))
            tosgaeofem = np.vstack((tosgaeofem, tosgaeofs[np.newaxis]))
            trdMs = np.vstack((trdMs, np.mean(trd, axis=1)))
            trdSs = np.vstack((trdSs,  np.std(trd, axis=1)))


    # # figdir = 'fig/20250919/'
    # figdir = 'fig/20251217/'    
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)
        
    tosgaanno = rs.read_sst_gm(np.maximum(ybgno, 1850), np.minimum(2021, yendo), dataname = 'COBESST2', dsrv = 'CLIM', cann = True)
    tosgaanne = rs.read_sst_gm(np.maximum(ybgno, 1854), np.minimum(2022, yendo), dataname = 'ERSSTv5', cann = True)
    tosgaannh = rs.read_HadSST4_GM_csv(np.maximum(1850, ybgno), np.minimum(2022, yendo), cann = True)   
    tosgaanni = rs.read_sst_gm(np.maximum(1870, ybgno), np.minimum(2022, yendo), dataname = 'HadISST1', cann = True)
    
    if clpo:
        tosgaanno = lp.lowpass(tosgaanno, coy, filttyp = lpt)
        tosgaanne = lp.lowpass(tosgaanne, coy, filttyp = lpt)
        tosgaannh = lp.lowpass(tosgaannh, coy, filttyp = lpt)
        tosgaanni = lp.lowpass(tosgaanni, coy, filttyp = lpt)
        
    trdo = 10*np.polyfit(np.arange(ybgnt, yendt+1), tosgaanno[ybgnt-ybgn:yendt+1-ybgn], 1)[0]
    
    tosgarcemh = np.zeros_like(tosgaeofem[:,0])
    for nm in range(nms):
        tosgarcemh[nm] = np.sum(tosgaeofem[nm,:nes[nm]], axis=0)

    trdrch = 10*np.polyfit(np.arange(ybgnt, yendt+1), tosgarcemh.T[ybgnt-ybgn:yendt+1-ybgn], 1)[0]

    if nms > 8:
        tmax = .24; tint = 5
        tmax1 = 1.2; tmin1 = -.8; tint1 = 6            
    else:
        tmax = .15; tint = 4
        tmax1 = .8; tmin1 = -.8; tint1 = 5
            
    colh = ['khaki', 'darkkhaki']
    lts = ['dashed', 'dotted', 'dashdot']
    titles = ['1st mode', '2nd mode', '3rd mode']    

    nb = 2
    
    fontsize = 10
    plt.rcParams['font.size'] = fontsize
    plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    
    pngfile = figdir+'fig'+str(nf)+'.png'    
    print(pngfile)
    fig = plt.figure(figsize=(8,6), constrained_layout=True)
    gs = gridspec.GridSpec(int((nms+1)/4)+1, 4, figure=fig)
    for nm in range(nms):
        ax = fig.add_subplot(gs[int(nm/4),np.mod(nm,4)])
        
        tmp0 = tosgaanno.copy()
        ref0 = np.mean(tmp0[ybgnr-np.maximum(1850, ybgno):yendr-np.maximum(1850, ybgno)+1])
        tmp0 = tmp0 - ref0
        ax.plot(np.arange(np.maximum(1850, ybgno),np.minimum(2021, yendo)+1), tmp0, 'k', linewidth = 0.5)        
        tmp = np.average(tosgaMem[nm,:], axis=-1, weights=day)
        ref = np.mean(tmp[ybgnr-ybgn:yendr-ybgn+1])
        tmp = tmp - ref
        ax.plot(np.arange(ybgn,yend+1), tmp, 'r')
        ax.set_title('('+chr(ord('a')+nm)+') '+models[nm])
        ref = np.mean(tosgaeofem[nm,:,ybgnr-ybgn:yendr-ybgn+1], axis=-1)
        for ne in range(nes[nm]):
            ax.plot(np.arange(ybgn,yend+1), tosgaeofem[nm,ne]-ref[ne], 'b', linestyle = lts[ne], label = titles[ne][:3])      
        ax.plot(np.arange(ybgn,yend+1), np.sum(tosgaeofem[nm,:nes[nm]], axis=0)-np.sum(ref[:nes[nm]]), 'b')

        sf = trdo/trdMs[nm,-1]
        for ne in range(nes[nm]):
            ax.plot(np.arange(ybgn,yend+1), sf*(tosgaeofem[nm,ne]-ref[ne]), 'g', linestyle = lts[ne])            
        ax.plot(np.arange(ybgn,yend+1), sf * (np.sum(tosgaeofem[nm,:nes[nm]], axis=0)-np.sum(ref[:nes[nm]])), 'g')

        if np.mod(nm,4)>0:
            ax.tick_params(labelleft=False)             
        ax.set_xlim(1850,2030)
        ax.set_xticks(np.linspace(1850,2030,4))
        ax.set_ylim(tmin1, tmax1)
        ax.set_yticks(np.linspace(tmin1,tmax1,tint1))
        ax.legend(loc = 'upper left')
        
    nm = nm + 1
    ax = fig.add_subplot(gs[int(nm/4),np.mod(nm,4)])
    tmp0 = tosgaannh.copy()            
    ref0 = np.mean(tmp0[ybgnr-np.maximum(1850, ybgno):yendr-np.maximum(1850, ybgno)+1])
    tmp0 = tmp0 - ref0
    ax.plot(np.arange(np.maximum(1850, ybgno),np.minimum(2022, yendo)+1), tmp0, 'y', label = 'HadSST4', linewidth = 1.)            
    
    tmp0 = tosgaanni.copy()
    ref0 = np.mean(tmp0[ybgnr-np.maximum(1870, ybgno):yendr-np.maximum(1850, ybgno)+1])
    tmp0 = tmp0 - ref0
    ax.plot(np.arange(np.maximum(1870, ybgno),np.minimum(2022, yendo)+1), tmp0, 'c', label = 'HadISST1', linewidth = 1.)            
    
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
        ax.plot(np.arange(ybgn,yend+1), tmp, 'r', linewidth=2)
        ax.set_title('('+chr(ord('a')+nms)+') Multi-Model Mean')

    if np.mod(nm,4)>0:
        ax.tick_params(labelleft=False)                     
    ax.set_xlim(1850,2030)
    ax.set_xticks(np.linspace(1850,2030,4))
    ax.set_ylim(tmin1, tmax1)
    ax.set_yticks(np.linspace(tmin1,tmax1,tint1))
    # ax.legend(loc = 'upper left')
    # ax.legend(ncol=2, loc='center left', bbox_to_anchor=(-0.05,0.5), handlelength=1, labelspacing = 0.25, columnspacing=1., handletextpad = 0.5)
    ax.legend(ncol=1, loc='upper left', bbox_to_anchor=(-0.04,1.04), handlelength=1, labelspacing = 0.1, columnspacing=1., handletextpad = 0.5)        
    
    ax = fig.add_subplot(gs[int((nms+2)/4),np.mod(nms+1,4):])    
    ax.bar(1/(nb+1)+np.arange(nms), trdrch, width = 1/(nb+1), color=colh[0], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')
    ax.plot(1/(nb+1)+np.arange(nms), trdrch*trdo/trdMs.T[-1], 'o', color = 'grey', markersize=4)
    ax.bar(2/(nb+1)+np.arange(nms), trdMs.T[-1], width = 1/(nb+1), color=colh[1], label = 'SST [(1985-2014) - (1850-1900)]', edgecolor='k')
    ax.errorbar(2/(nb+1)+np.arange(nms), trdMs.T[-1], yerr = trdSs.T[-1], fmt='o', markersize=4, ecolor='k', markeredgecolor = "k", capsize=3, color = 'w')
    
    ax.bar(0.5+nms, trdo, width = 1/(nb+1), color=colh[1], label = 'SST [(2081-2100) - (2021-2040)]', edgecolor='k')

    # ax.text(0.1, 0.99*tmax, '('+chr(ord('a')+nms+1)+')', ha='left', va='top')
    ax.set_title('('+chr(ord('a')+nms+1)+r') SST linear trend [${\rm {}^\circ C/decade}$]')    
    ax.set_xlim(0, nms+1)
    ax.set_ylim(0, tmax)
    ax.set_yticks(np.linspace(0,tmax,tint))
    ax.set_xticks(0.5+np.arange(nms+1))
    # ax.set_xticklabels(np.r_[models, ['COBE-SST2']])
    ax.set_xticklabels(np.r_[moda, ['COBE-SST2']])    
    ax.tick_params(axis='x', labelrotation=15)
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)
    plt.close()
    
        

def data(scenario, model, esms, ybgn = 1850, yend = 2100, ybgnp = 1855, yendp = 2025, ycedgp = 5, ifdir = varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/', ctd = False, tdt = 'linear', clp = True, lpt = 'butter', order = 1, coy = 10):

    day = calendar.mdays[1:]    
    nesm = np.size(esms)
    for n in range(nesm):
        esm = esms[n]
        fnameinso = cd.datafiles('tosga', model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = False, showcomment=False, suff = '.dat')

        if int(np.sort(fnameinso)[-1][-10:-6]) < yend:
            continue
        if int(np.sort(fnameinso)[0][-17:-13]) > ybgn:
            continue
        for nf in range(np.size(fnameinso)):
            if nf == 0:
                tosga = np.fromfile(fnameinso[nf], '<f')
            else:
                tosga = np.r_[tosga, np.fromfile(fnameinso[nf], '<f')]

        if n == 0:
            tosgaems = tosga.copy().reshape(1,-1,12)
        else:
            tosgaems = np.vstack((tosgaems, tosga.reshape(1,-1,12)))

    mon = 0
    nes = 3
    lon, lat, vfrm, pcnm, cvnm, tosMM, tosMVm, area, fnadd = teem.ReadEOF(mon, mon, model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedgp, nes = nes, cout = False) 

    esmout = cd.EsmEMout(esms)
    fnameinhs = cd.datafiles(varname, model, 'historical', ybgn = ybgn, yend = 2014, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM')

    esmout = cd.EsmEMout(esms)
    fnameinss = cd.datafiles(varname, model, scenario, ybgn = 2015, yend = yend, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM')

    fnameins = np.r_[fnameinhs, fnameinss]
    lon, lat, time, tosM = cd.ReadData2d(fnameins, varname, ybgn, yend)
    tosM = tosM.reshape(-1,12,180,360)    
    tosM = np.average(tosM, axis=1, weights = day)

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

    tosgaeofs = (prjt[:nes].T * np.sum(cvnm[0,:nes] * area, axis=(-2,-1))/np.sum(area)).T

    return tosgaems, tosgaeofs

if __name__ == '__main__':
    main(dpi = dpi, nf = nf)


