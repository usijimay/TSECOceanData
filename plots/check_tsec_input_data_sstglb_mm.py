import os
import sys
import numpy as np
from eofs.standard import Eof
import netCDF4 
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import pygrib 
import calendar  
import subprocess
import tsec.input_file_cmip as ifc
import tsec.regrid as rgd

sys.path.append("../SHARED_SCRIPT")
import map_cartopy
import cmocean.cm as cmo

sys.path.append("../remap_tools")
import remap_tools.create_remap_table_cmip as crt
import cmip_gn2gr as cg2r

import seaborn as sns
sns.set_style("whitegrid")


# ybgn = 2021
ybgn = 1961
# ybgn = 2020
yend = 2100
# yend = 2040


dtyp = 'grb'
# expdir = 'SSP585_BIAS_FORA-Proj_cobesim/'
expdir = 'SSP585_BIAS_FORA-Proj_defsi/'
expids = np.array(['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
                   'IPSL-CM6A-LR', 'MIROC6', 
                   'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL', 'EMS09'], dtype = object) + '_v00'
esmdir = ''

# expdir = 'SSP126_BIAS_FORA-Proj_defsi/'
# expdir = 'SSP126_BIAS_FORA-Proj_defsi_20240401/'
# # expdir = 'SSP126_BIAS_FORA-Proj_cobesi/'
# expdir = 'SSP126_BIAS_FORA-Proj_cobesim/'
# expdir = 'SSP245_BIAS_FORA-Proj_defsi/'
# # expdir = 'SSP245_BIAS_FORA-Proj_cobesi/'
# expdir = 'SSP245_BIAS_FORA-Proj_cobesim/'
# expids = np.array(['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0'], dtype = object) + '_v01'
# esmdir = ''
# expids = 'MRI-ESM2-0_v0' + np.arange(1,7).astype(int).astype(str).astype(object)
# esmdir = 'iv/'
# expids = 'MIROC6_v0' + np.arange(1,7).astype(int).astype(str).astype(object)
# esmdir = 'iv_MRC/'
# expids = 'MPI-ESM1-2-LR_v0' + np.arange(1,7).astype(int).astype(str).astype(object)
# esmdir = 'iv_MPI/'


expdir0 = 'PAST_BIAS/'
model0 = 'FORA-Proj_6120_5525_dy1_mod_20240123'
# models = ['MRI-ESM2-0', 'MIROC6', 'GFDL-CM4', 'IPSL-CM6A-LR', 'ACCESS-CM2', 'MPI-ESM1-2-HR', 'EMS27']
cext = False
cext = True
cmod = False
# cmod = True

def main():
    global sstgem, year


    if (ybgn < 2021)*(yend > 2021):
        fbase = '/data16/theme-C/usijimay/TSE-C/input/'+expdir0+model0+'/ProjD-7.5_1x1'    
        sstglb0 = calc_sstglb(fbase, ybgn, 2020)
            
    for model in expids:
        print(model)
        fbase = '/data16/theme-C/usijimay/TSE-C/input/'+expdir+model+'/ProjD-7.5_1x1'
        print(fbase)        
        sstglb = calc_sstglb(fbase, 2021, yend, cmod = cmod)
        
        if (ybgn < 2021)*(yend > 2021):            
            sstglb = np.vstack((sstglb0, sstglb))
            
        if model == expids[0]:
            sstgem = sstglb[np.newaxis]
        else:
            sstgem = np.vstack((sstgem, sstglb[np.newaxis]))
                                
    plot()

        
# def configulation():
#     global fbase



    # fbase = '/nas/personal/usijimay/TSE-C/input/'+model+'/esm001/cobe-sic2_1x1'
    # fbase = '/nas/personal/usijimay/TSE-C/input/MRI-ESM2-0/esm001_v'+str(vsn)+'/cobe-sic2_1x1'        
    # fbase = '/nas/personal/usijimay/TSE-C/input/MRI-ESM2-0/esm001_v'+str(vsn)+'/cobe-sic2S_1x1'        
   
        
    # lon = np.arange(0.5, 360.5)
    # lat = np.arange(-89.5, 90.5)

    # im = np.size(lon);  jm = np.size(lat)
    
    
    
def calc_sstglb(fbase, ybgn, yend, cmod = False):

    lon0 = np.arange(0.5, 360.5)
    lat0 = np.arange(-89.5, 90.5)
    lon, lat = np.meshgrid(lon0,lat0)
    areacello = np.deg2rad(1.) * (np.sin(np.deg2rad(lat+0.5)) - np.sin(np.deg2rad(lat-0.5)))

    if cext:
        mbgn = 0; mend = 13
    else: 
        mbgn = 1; mend = 12

    # sstglb = np.zeros((yend-ybgn+1,12))
    sstglb = np.zeros((yend-ybgn+1,mend-mbgn+1))    

        
    km = 52
    if dtyp == 'grb':
        for year in range(ybgn, yend+1):
            print(year)
            if cmod*(year==2021):
                npos = fbase.find('_v')+2
                grbf = pygrib.open(fbase.replace(fbase[npos:npos+2], str(round(10*(int(fbase[npos:npos+2])-1))).zfill(2))+ '_' +str(year)+'.grb2')
            else:
                grbf = pygrib.open(fbase+ '_' +str(year)+'.grb2')
                
            for m in range(mbgn, mend+1):
                var = grbf.message(2*m*km+1).data()[0]
                msk = 1-var.mask.astype(float)
                var = var.data
                var[msk==0.] = 0.
                # varave = np.sum(var*msk*areacello)/np.sum(msk*areacello)
                sstglb[year-ybgn,m-mbgn] = np.sum(var*msk*areacello)/np.sum(msk*areacello)

                    
    # if varname == 'siconc':
    #     nv = 1
    # for year in range(ybgn, yend+1):
    #     print(year)
    #     for m in range(1,13):        
    #         var = np.fromfile(fbase.replace('YYYYMM', str(year)+str(m).zfill(2)), '>f').reshape(5,jm,im)[nv][1:-2,2:-2]
    #         siareas[year-ybgn,m-1] = np.tensordot(var, areacellos, axes =([0,1], [0,1])) * 1.e-12    
    #         siarean[year-ybgn,m-1] = np.tensordot(var, areacellon, axes =([0,1], [0,1])) * 1.e-12

        
    return sstglb

        
        
def plot():

    nms = np.size(expids)
    figdir = 'fig/TSE-C/'+expdir+str(nms)+'models/'+esmdir+'time-series/'  
    # figdir = 'fig/TSE-C/'+expdir+'/'+esmdir+'' 
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)
        
    figbase = figdir+str(nms)+'models_'    
    yearc = str(ybgn) + '-' + str(yend)
    # ynbgn = 2001; ynend = 2020
    # ynbgn = 1979; ynend = 2018
    # ynbgn = 2004; ynend = 2014
    ynbgn = 1995; ynend = 2014        


    # plt.rcParams['font.size'] = 6
    # plt.rcParams['font.size'] = 5
    # plt.rcParams['font.size'] = 11
    # plt.rcParams['font.size'] = 20
    plt.rcParams['font.size'] = 16    

    ymin = 17
    ymax = 22
    if cmod:
        addname = 'mod_'
    else:
        addname = ''        
    
    if cext:
        pngfile = figbase + 'sstglb-t_input_'+addname+yearc+'_MON_ext.png'
        print(pngfile)
        plt.figure()
        ax = plt.subplot(1,1,1)
        for nm in range(nms):
            for year in range(ybgn, yend+1):
                if year < 2021:
                    ax.plot(year+(0.5+np.arange(-1,13))/12, sstgem[nm,year-ybgn], color = 'k', linewidth = 2)                   
                elif year == yend:
                    ax.plot(year+(0.5+np.arange(-1,13))/12, sstgem[nm,year-ybgn], color = cm.viridis(nm/(nms-1)), label = expids[nm])
                else:
                    ax.plot(year+(0.5+np.arange(-1,13))/12, sstgem[nm,year-ybgn], color = cm.viridis(nm/(nms-1)))
        ax.set_ylim(ymin,ymax)    
        # ax.set_xlim(10*int(0.1*ybgn), 10*int(0.1*(yend-1)+1))
        ax.set_xlim(ybgn, yend+2)                
        ax.legend(ncol=2, fontsize = 6)
        plt.tight_layout()
        plt.savefig(pngfile)

        year = np.arange(ybgn, yend+1)        
        sstgemann = np.mean(0.25*(sstgem[:,:,:-2]+2*sstgem[:,:,1:-1]+sstgem[:,:,2:]), axis=-1)
        pngfile = figbase + 'sstglb-t_input_'+addname+yearc+'_ANN_ext.png'
        print(pngfile)
        plt.figure()
        ax = plt.subplot(1,1,1)
        for nm in range(nms):
            ax.plot(year, sstgemann[nm], color = cm.viridis(nm/(nms-1)), label = expids[nm])
        if (ybgn < 2021)*(yend > 2021):                                
            ax.plot(year[:2021-ybgn], sstgemann[0,:2021-ybgn], color = 'k', linewidth = 2)                   

        ax.set_ylim(ymin,ymax)    
        ax.set_xlim(10*int(0.1*ybgn), 10*int(0.1*(yend-1)+1))        
        ax.legend(ncol=2, fontsize = 6)
        plt.tight_layout()
        plt.savefig(pngfile)
        
    else:
        ymon = np.arange(12*ybgn, 12*(yend+1))/12        
        pngfile = figbase + 'sstglb-t_input_'+addname+yearc+'_MON.png'
        print(pngfile)
        plt.figure()
        ax = plt.subplot(1,1,1)
        for nm in range(nms):
            ax.plot(ymon, sstgem[nm,:].reshape(-1), color = cm.viridis(nm/(nms-1)), label = expids[nm])
        if (ybgn < 2021)*(yend > 2021):            
            ax.plot(ymon[:(2021-ybgn)*12], sstgem[0,:2021-ybgn].reshape(-1), color = 'k', linewidth = 2)  
        ax.set_ylim(ymin, ymax)    
        # ax.set_xlim(ybgn, yend)
        ax.set_xlim(10*int(0.1*ybgn), 10*int(0.1*(yend-1)+1))        
        ax.legend(ncol=2, fontsize = 6)
        plt.tight_layout()
        plt.savefig(pngfile)

        year = np.arange(ybgn, yend+1)        
        pngfile = figbase + 'sstglb-t_input_'+addname+yearc+'_ANN.png'
        print(pngfile)
        plt.figure()
        ax = plt.subplot(1,1,1)
        for nm in range(nms):
            ax.plot(year, np.mean(sstgem[nm,:], axis=-1), color = cm.viridis(nm/(nms-1)), label = expids[nm])
        if (ybgn < 2021)*(yend > 2021):            
            ax.plot(year[:(2021-ybgn)], np.mean(sstgem[0,:2021-ybgn], axis=-1), color = 'k', linewidth = 2)  
        ax.set_ylim(ymin, ymax)    
        # ax.set_xlim(ybgn, yend)
        ax.set_xlim(10*int(0.1*ybgn), 10*int(0.1*(yend-1)+1))        
        ax.legend(ncol=2, fontsize = 6)
        plt.tight_layout()
        plt.savefig(pngfile)
        
        

    
main()
# for model in models:
#     main()
