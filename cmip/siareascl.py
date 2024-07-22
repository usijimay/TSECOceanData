import os
import sys
import numpy as np
import netCDF4 
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import seaborn as sns
cmdir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(cmdir+".")
# import cmip.cmip_data as cd
import var2d_eof_em_em_out as vout
import esms_user as em    
import cmip.configulations as cc
sys.path.append(cmdir+"../tsec")
import tsec.vfillf90 as vf
import tsec.read_msks as rm
sys.path.append(cmdir + "../ANL/filter")
import lowpass as lp

sns.set_theme(style = 'whitegrid', font_scale = 1.)

models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
          'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
ybgn = 1995; yend = 2100
ybgnr = 1995; yendr = 2014
# ybgnr = 2004; yendr = 2014
scenario = 'ssp245'

def MultiModelMean(models, scenario, esmsem, ybgn, yend, ybgnr, yendr, varname = 'siconc', clp = True, lpt = 'butter', order=1, coy = 10., cvf = True):

    nms = np.size(models)
    for nm in range(nms):
        model = models[nm]
        sisclsm, sisclnm = siscales(model, scenario, ybgn, yend, ybgnr, yendr, varname = varname, esms = esmsem[model], clp = clp, lpt = lpt, order=order, coy = coy, cvf = cvf)
        if nm == 0:
            sisclsmm =  sisclsm/nms
            sisclnmm =  sisclnm/nms            
        else:
            sisclsmm =  sisclsmm + sisclsm/nms
            sisclnmm =  sisclnmm + sisclnm/nms
            
    return sisclsmm, sisclnmm


def siscales(model, scenario, ybgn, yend, ybgnr, yendr, varname = 'siconc', esms = [], clp = True, lpt = 'butter', order=1, coy = 10., cvf = True):

    ybgn0 = np.minimum(ybgn, ybgnr)
    yend0 = np.maximum(yend, yendr)
    esms, lon, lat, sicm = vout.ReadData(varname, model, scenario, ybgn0, yend0, esms = esms)    
    if cvf:
        msk = rm.read_mskB()[0] 
        sicm = vf.vfill(sicm, lon, lat, msk)
    else:
        msk = 1-sicm[0,0].mask.astype(float)

    area = msk * np.cos(np.deg2rad(np.array(lat)))[:,np.newaxis]        
    siarsm = np.sum(sicm.T[:,:90].data.T * area[:90], axis=(-2,-1))
    siarnm = np.sum(sicm.T[:,90:].data.T * area[90:], axis=(-2,-1))

    if clp:
        sisclsm = lp.lowpass(siarsm, coy, filttyp = lpt, axis=0)[ybgn-ybgn0:yend-ybgn0+1]/np.mean(siarsm[ybgnr-ybgn0:yendr-ybgn0+1], axis=0)
        sisclnm = lp.lowpass(siarnm, coy, filttyp = lpt, axis=0)[ybgn-ybgn0:yend-ybgn0+1]/np.mean(siarnm[ybgnr-ybgn0:yendr-ybgn0+1], axis=0)
    else:
        sisclsm = siarsm[ybgn-ybgn0:yend-ybgn0+1]/np.mean(siarsm[ybgnr-ybgn0:yendr-ybgn0+1], axis=0)
        sisclnm = siarnm[ybgn-ybgn0:yend-ybgn0+1]/np.mean(siarnm[ybgnr-ybgn0:yendr-ybgn0+1], axis=0)

    return sisclsm, sisclnm


def MultiPlot(models, scenario, ybgn, yend, ybgnr, yendr, varname = 'siconc', esmsem = [], clp = True, lpt = 'butter', order=1, coy = 10., cvf = True):

    if np.size(esmsem) == 0:
        esmsem = em.EsmsUserMultiModel()  

    nms = np.size(models)
    for model in models:
        print(model)
        sisclsm0, sisclnm0 = siscales(model, scenario, ybgn, yend, ybgnr, yendr, varname = varname, esms = esmsem[model], clp = clp, lpt = lpt, order=order, coy = coy, cvf = cvf)
    
        if model == models[0]:
            sisclsm = sisclsm0[np.newaxis]
            sisclnm = sisclnm0[np.newaxis]
        else:
            sisclsm = np.vstack((sisclsm, sisclsm0[np.newaxis]))
            sisclnm = np.vstack((sisclnm, sisclnm0[np.newaxis]))


    figdir = 'fig/EMS'+str(np.size(models)).zfill(2)+'/'+scenario+'/'+varname+'/EMS/'
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)
    
    yearc = str(ybgn)+'-'+str(yend)
    yearcr = str(ybgnr)+'-'+str(yendr)
    fnadd = cc.fnameadd(clp=clp, lpt=lpt, order=order, coy=coy)

    ltyp = ['solid', 'dashed', 'dotted', 'dashdot']
    for n in range(2):
        if n == 0:
            hemi = 's'
            varf = sisclsm
        else:
            hemi = 'n'
            varf = sisclnm

        pngfile = figdir + 'EMS'+str(np.size(models)).zfill(2)+'_siarea'+hemi+'-t_scl'+fnadd+'_r'+yearcr+'_'+yearc+'_'+'39.png'    
        print(pngfile)
        plt.figure()
        ax = plt.subplot(1,1,1)
        for nm in range(nms):
            ml = 0
            for m in [2, 8]:
                if ml == 0:
                    ax.plot(np.arange(ybgn, yend+1), varf[nm,:,m], color = cm.viridis(nm/(nms-1)), linestyle = ltyp[ml], label = models[nm])      
                else:
                    ax.plot(np.arange(ybgn, yend+1), varf[nm,:,m], color = cm.viridis(nm/(nms-1)), linestyle = ltyp[ml])      
                ml += 1
        if ybgn == ybgnr:
            ax.set_ylim(0, 1.2)
        else:
            ax.set_ylim(0, 1.8)        
        ax.set_xlim(ybgn, yend)
        ax.legend()
        
        plt.tight_layout()
        plt.savefig(pngfile)    
    

# MultiPlot(models, scenario, ybgn, yend, ybgnr, yendr, cvf = False)
# MultiPlot(models, scenario, 1960, yend, ybgnr, yendr, cvf = False)
