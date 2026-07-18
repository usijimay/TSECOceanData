import os
import sys
import numpy as np
import netCDF4
import pygrib
import calendar
import matplotlib.pyplot as plt
from matplotlib import cm
import matplotlib.gridspec as gridspec
pldir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(pldir+'.')
import figconf as ff
sys.path.append(pldir+"../machine")
# sys.path.append("../machine")
import varsrv
# sys.path.append("../cmip")
sys.path.append(pldir+"../cmip")
import siareascl as sias
import esms_user as em
sys.path.append(pldir+"../tsec")
# sys.path.append("../tsec")
import tseq_data_ctl as tdc
import sic_retreats as sr
# sys.path.append("../obs")
sys.path.append(pldir+'../obs')
import obs.read_sst_module as rs
# sys.path.append("../map")
sys.path.append(pldir+"../map")
import map_cartopy as mc
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.ticker as mticker
import matplotlib.path as mpath
import cmocean.cm as cmo
# from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
from cartopy.mpl.ticker import LatitudeFormatter,LongitudeFormatter


dataname = 'COBESIC2'
# varname = 'siareas'
# dsrv = 'INPUT'
# dsrv = 'JMA'
dsrv = 'CLIMSRV'
# dsrv = 'NOAA'

# ybgn = 1955
# yend = 2020

# ybgn = 1956
# yend = 2018
ybgn = 1950
yend = 2016
# yend = 2020

ybgn = 1850
yend = 2020

ybgno = 1961
yendo = 2020
ybgnr = 1995
yendr = 2014
ybgns = 1995
yends = 2100

# ynbgn = 1979; ynend = 2018
ynbgn = 2004; ynend = 2014
rmy = 11
# cftr = True
cftr = False

dpi = None
# dpi = 900
nf = 3

def main(dpi = None, nf = 3):

    figdir = ff.figdir(dpi = dpi)

    
    siarean, siareas = obs_siarea(ybgno, yendo, dsrv = dsrv)    
    sisclsms, sisclnms = cmip_siscl(ybgns, yends, ybgnr, yendr)
    # lon, lat, sicn = rs.read_COBESST2_clim(1850, 1899, filename = varsrv.datadirname()+'/obs/SST/COBESST2_CLIMSRV/netCDF/cobe-sst2mg.YYYY.nc', varname = 'siconc')
    lon, lat, sicr = rs.read_COBESST2_clim(ybgnr, yendr, filename = varsrv.datadirname()+'/obs/SST/COBESST2_CLIMSRV/netCDF/cobe-sst2mg.YYYY.nc', varname = 'siconc')    

    trndn = 10*np.polyfit(np.arange(1978, 2021), siarean[1978-ybgno:2021-ybgno], 1)[0]
    trnds = 10*np.polyfit(np.arange(1978, 2021), siareas[1978-ybgno:2021-ybgno], 1)[0]    
    
    print(1+np.argmax(trndn), np.max(trndn), 1+np.argmin(trndn), np.min(trndn))
    print(1+np.argmax(trnds), np.max(trnds), 1+np.argmin(trnds), np.min(trnds))    
    
    # pcts = np.array([60, 30])
    pcts = np.array([80, 60, 40, 20])
    # pcts = np.array([75, 50, 25])
    # pcts = np.array([67, 33])    
    nps = np.size(pcts)
    for n in range(nps):
        pml = round(10*pcts[n])
        lonS, latS, sic0 = sr.read_retreat_1000(pml, ybgn = ybgnr, yend = yendr)
        if n == 0:
            sics = sic0[np.newaxis]
        else:
            sics = np.ma.vstack((sics, sic0[np.newaxis]))
    
    # # figdir = 'fig/20250919/'
    # figdir = 'fig/20251217/'    
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)                


    nrs = 1+np.size(pcts)
    nhr = int(0.5*nrs)

    model9 = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']

    mn = 'MMM'    
    model10 = np.r_[np.array(model9).astype(object), np.array([mn]).astype(object)]
    cols = {}    
    for nm in range(np.size(model10)):
        model = model10[nm]
        cols[model] = cm.viridis(nm/9)
        
    fontsize = 10
    plt.rcParams['font.size'] = fontsize            
    plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    # pngfile = figdir+'fig4.png'
    pngfile = figdir+'fig'+str(nf)+'.png'            
    print(pngfile)
    fig = plt.figure(figsize=(8,10), constrained_layout=True)
    gs = gridspec.GridSpec(6, nrs, figure=fig)
    ax = fig.add_subplot(gs[0,:nhr])
    for m in range(1,12,3):
        ax.plot(np.arange(ybgno, yendo+1), siarean[:,m], color = cm.viridis(m/(12-1)), label = calendar.month_abbr[1:][m])
        
    ax.text(1960.5, 19.5, '(a)', color = 'k', ha = 'left', va = 'top')
    ax.text(1.2*1960-0.2*2020, 20*1.25, r'[$\times 10^{12} \ {\rm m^2}$]', color = 'k', ha = 'left', va = 'top')    
    ax.set_title('NH')
    ax.set_xlim(1960, 2020)
    ax.set_xticks(np.arange(1960, 2020+1, 20))
    ax.set_ylim(0,20)
    ax.set_yticks(np.linspace(0, 20, 5))
    
    ax = fig.add_subplot(gs[0,nhr:2*nhr])
    for m in range(1,12,3):
        ax.plot(np.arange(ybgno, yendo+1), siareas[:,m], color = cm.viridis(m/(12-1)), label = calendar.month_abbr[1:][m]) 

    ax.text(1960.5, 19.5, '(b)', color = 'k', ha = 'left', va = 'top')
    ax.set_title('SH')    
    ax.set_xlim(1960, 2020)
    ax.set_xticks(np.arange(1960, 2020+1, 20))
    ax.set_ylim(0,16)
    ax.set_yticks(np.linspace(0, 20, 5))
    ax.tick_params(labelleft=False)     
    
    ax = fig.add_subplot(gs[0,-1])
    for m in range(1,12,3):
        ax.plot(np.arange(ybgno, yendo+1), siarean[:,m], color = cm.viridis(m/(12-1)), label = calendar.month_abbr[1:][m])
    ax.set_xlim(9999, 10000)
    ax.axis("off")    
    ax.legend(ncol=1, loc='center left', bbox_to_anchor=(-0.05,0.5), handlelength=1)

    nn = 0    
    for scenario in ['ssp126', 'ssp245', 'ssp585']:
        nn += 1
        ax = fig.add_subplot(gs[nn,:nhr])
        models = tdc.ModelsDefaults(scenario)
        nms = np.size(models)
        for nm in range(nms):
            ax.plot(np.arange(ybgns, yends+1), sisclnms[scenario][nm].T[1], color = cols[models[nm]], label = models[nm][:2]) 
            ax.plot(np.arange(ybgns, yends+1), sisclnms[scenario][nm].T[7], '--', color = cols[models[nm]])

        ax.plot([2000,2008], [0.12, 0.12], '--k')
        ax.text(2010, 0.0, 'Aug', ha = 'left', va = 'bottom')
        ax.plot([2000,2008], [0.37, 0.37], 'k')
        ax.text(2010, 0.25, 'Feb', ha = 'left', va = 'bottom')                
        
        ax.text(0.99*ybgns+0.01*yends, 0.98*1.5, '('+chr(ord('a')+2*nn)+')', color = 'k', ha = 'left', va = 'top')
        ax.text(1.22*ybgns-0.22*yends, 0.5*1.5, 'SSP'+scenario[3]+'-'+scenario[4]+'.'+scenario[5], color = 'k', ha = 'left', va = 'center', rotation=90)
        ax.set_xlim(ybgns, yends)
        ax.set_xticks(np.arange(2000, 2100+1, 20))
        ax.set_ylim(0,1.5)
        ax.set_yticks(np.linspace(0, 1.5, 4))
        
        ax = fig.add_subplot(gs[nn,nhr:2*nhr])
        for nm in range(nms):
            ax.plot(np.arange(ybgns, yends+1), sisclsms[scenario][nm].T[1], color = cols[models[nm]], label = models[nm][:2])
            ax.plot(np.arange(ybgns, yends+1), sisclsms[scenario][nm].T[7], '--', color = cols[models[nm]])

        ax.plot([2000,2008], [0.12, 0.12], '--k')
        ax.text(2010, 0.0, 'Aug', ha = 'left', va = 'bottom')
        ax.plot([2000,2008], [0.37, 0.37], 'k')
        ax.text(2010, 0.25, 'Feb', ha = 'left', va = 'bottom')
            
        ax.text(0.99*ybgns+0.01*yends, 0.98*1.5, '('+chr(ord('a')+2*nn+1)+')', color = 'k', ha = 'left', va = 'top')                 
        ax.set_xlim(ybgns, yends)
        ax.set_xticks(np.arange(2000, 2100+1, 20))
        ax.set_ylim(0,1.5)
        ax.set_yticks(np.linspace(0, 1.5, 4))        
        ax.tick_params(labelleft=False)
        
        ax = fig.add_subplot(gs[nn,-1])
        for nm in range(nms):
            ax.plot(np.arange(ybgns, yends+1), sisclnms[scenario][nm].T[1], color = cols[models[nm]], label = models[nm][:2])
        ax.legend(ncol=2, loc='center left', bbox_to_anchor=(-0.05,0.5), handlelength=1, labelspacing = 0.25, columnspacing=1., handletextpad = 0.5)
        ax.set_xlim(9999, 10000)
        ax.axis("off")        

    for m in [1,7]:
        nn += 1
        for nr in range(nrs):
            if nr == 0:
                label = '1995-2014'                
                varf = sicr[m]
            else:
                label = str(pcts[nr-1])+'%'
                varf = sics[nr-1,m]

            ax = fig.add_subplot(gs[nn,nr], projection = ccrs.SouthPolarStereo())
            ax.add_feature(cfeature.LAND, color = 'w')
            ax.coastlines(lw=0.5)
            ax.set_extent([-180, 180, -90, -45], crs = ccrs.PlateCarree())
            mc.ctp_set_boundary_ax(ax, 'SouthPolarStereo') 
            image = ax.contourf(lon, lat, varf, np.linspace(0, 1, 21), extend = "neither", cmap = cmo.ice, transform = ccrs.PlateCarree())
            if m == 1:
                ax.set_title('('+chr(ord('a')+8+nr)+') '+label+'   ')       
            else:
                ax.set_title( '('+chr(ord('a')+8+nrs+nr)+') '+ label+'   ')
            if nr == 0:
                ax.text(-90, -20, calendar.month_abbr[1:][m], rotation = 90, color = 'k', transform = ccrs.PlateCarree(), va = 'center', ha='center') 
            
    cax = fig.add_axes([0.2,0.05,0.6,0.01])    
    cbar = plt.colorbar(image, cax = cax, orientation = 'horizontal', ticks = np.linspace(0,1,6))
    ax.axis("off")
    fig.subplots_adjust(top=0.96, bottom=0.08, left = 0.08, right=0.95, hspace = 0.5, wspace=0.4)    
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)    
        
    # nmp = (1+np.size(pcts))
    # nrs = 3*nmp
    # nhr = int(0.5*nrs)

    # model9 = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
    #           'IPSL-CM6A-LR', 'MIROC6', 
    #           'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']

    # mn = 'MMM'    
    # model10 = np.r_[np.array(model9).astype(object), np.array([mn]).astype(object)]
    # cols = {}    
    # for nm in range(np.size(model10)):
    #     model = model10[nm]
    #     cols[model] = cm.viridis(nm/9)
        
    # fontsize = 10
    # plt.rcParams['font.size'] = fontsize            
    # plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    # plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    # plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    # plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    # plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    # pngfile = figdir+'fig3.png'    
    # print(pngfile)
    # fig = plt.figure(figsize=(8,10), constrained_layout=True)
    # gs = gridspec.GridSpec(6, nrs, figure=fig)
    # ax = fig.add_subplot(gs[0,:nhr])
    # for m in range(1,12,3):
    #     ax.plot(np.arange(ybgno, yendo+1), siarean[:,m], color = cm.viridis(m/(12-1)), label = calendar.month_abbr[1:][m])
        
    # ax.text(1960.5, 19.5, '(a)', color = 'k', ha = 'left', va = 'top')
    # ax.text(1.2*1960-0.2*2020, 20*1.25, r'[$\times 10^{12} \ {\rm m^2}$]', color = 'k', ha = 'left', va = 'top')    
    # ax.set_title('NH')
    # ax.set_xlim(1960, 2020)
    # ax.set_xticks(np.arange(1960, 2020+1, 20))
    # ax.set_ylim(0,20)
    # ax.set_yticks(np.linspace(0, 20, 5))
    
    # ax = fig.add_subplot(gs[0,nhr:2*nhr])
    # for m in range(1,12,3):
    #     ax.plot(np.arange(ybgno, yendo+1), siareas[:,m], color = cm.viridis(m/(12-1)), label = calendar.month_abbr[1:][m]) 

    # ax.text(1960.5, 19.5, '(b)', color = 'k', ha = 'left', va = 'top')
    # ax.set_title('SH')    
    # ax.set_xlim(1960, 2020)
    # ax.set_xticks(np.arange(1960, 2020+1, 20))
    # ax.set_ylim(0,16)
    # ax.set_yticks(np.linspace(0, 20, 5))
    # ax.tick_params(labelleft=False)     
    
    # ax = fig.add_subplot(gs[0,-1])
    # for m in range(1,12,3):
    #     ax.plot(np.arange(ybgno, yendo+1), siarean[:,m], color = cm.viridis(m/(12-1)), label = calendar.month_abbr[1:][m])
    # ax.set_xlim(9999, 10000)
    # ax.axis("off")    
    # ax.legend(ncol=1, loc='center left', bbox_to_anchor=(-0.05,0.5), handlelength=1)

    # nn = 0    
    # for scenario in ['ssp126', 'ssp245', 'ssp585']:
    #     nn += 1
    #     ax = fig.add_subplot(gs[nn,:nhr])
    #     models = tdc.ModelsDefaults(scenario)
    #     nms = np.size(models)
    #     for nm in range(nms):
    #         ax.plot(np.arange(ybgns, yends+1), sisclnms[scenario][nm].T[1], color = cols[models[nm]], label = models[nm][:2]) 
    #         ax.plot(np.arange(ybgns, yends+1), sisclnms[scenario][nm].T[7], '--', color = cols[models[nm]])

    #     ax.plot([2000,2008], [0.12, 0.12], '--k')
    #     ax.text(2010, 0.0, 'Aug', ha = 'left', va = 'bottom')
    #     ax.plot([2000,2008], [0.37, 0.37], 'k')
    #     ax.text(2010, 0.25, 'Feb', ha = 'left', va = 'bottom')                
        
    #     ax.text(0.99*ybgns+0.01*yends, 0.98*1.5, '('+chr(ord('a')+2*nn)+')', color = 'k', ha = 'left', va = 'top')
    #     ax.text(1.22*ybgns-0.22*yends, 0.5*1.5, 'SSP'+scenario[3]+'-'+scenario[4]+'.'+scenario[5], color = 'k', ha = 'left', va = 'center', rotation=90)
    #     ax.set_xlim(ybgns, yends)
    #     ax.set_xticks(np.arange(2000, 2100+1, 20))
    #     ax.set_ylim(0,1.5)
    #     ax.set_yticks(np.linspace(0, 1.5, 4))
        
    #     ax = fig.add_subplot(gs[nn,nhr:2*nhr])
    #     for nm in range(nms):
    #         ax.plot(np.arange(ybgns, yends+1), sisclsms[scenario][nm].T[1], color = cols[models[nm]], label = models[nm][:2])
    #         ax.plot(np.arange(ybgns, yends+1), sisclsms[scenario][nm].T[7], '--', color = cols[models[nm]])

    #     ax.plot([2000,2008], [0.12, 0.12], '--k')
    #     ax.text(2010, 0.0, 'Aug', ha = 'left', va = 'bottom')
    #     ax.plot([2000,2008], [0.37, 0.37], 'k')
    #     ax.text(2010, 0.25, 'Feb', ha = 'left', va = 'bottom')
            
    #     ax.text(0.99*ybgns+0.01*yends, 0.98*1.5, '('+chr(ord('a')+2*nn+1)+')', color = 'k', ha = 'left', va = 'top')                 
    #     ax.set_xlim(ybgns, yends)
    #     ax.set_xticks(np.arange(2000, 2100+1, 20))
    #     ax.set_ylim(0,1.5)
    #     ax.set_yticks(np.linspace(0, 1.5, 4))        
    #     ax.tick_params(labelleft=False)
        
    #     ax = fig.add_subplot(gs[nn,-1])
    #     for nm in range(nms):
    #         ax.plot(np.arange(ybgns, yends+1), sisclnms[scenario][nm].T[1], color = cols[models[nm]], label = models[nm][:2])
    #     ax.legend(ncol=2, loc='center left', bbox_to_anchor=(-0.05,0.5), handlelength=1, labelspacing = 0.25, columnspacing=1., handletextpad = 0.5)
    #     ax.set_xlim(9999, 10000)
    #     ax.axis("off")        

    # for m in [1,7]:
    #     nn += 1
    #     for nr in range(nmp):
    #         if nr == 0:
    #             label = '1995-2014'                
    #             varf = sicr[m]
    #         else:
    #             label = str(pcts[nr-1])+'%'
    #             varf = sics[nr-1,m]

    #         ax = fig.add_subplot(gs[nn,3*nr], projection = ccrs.SouthPolarStereo())
    #         ax.add_feature(cfeature.LAND, color = 'w')
    #         ax.coastlines(lw=0.5)
    #         ax.set_extent([-180, 180, -90, -45], crs = ccrs.PlateCarree())
    #         mc.ctp_set_boundary_ax(ax, 'SouthPolarStereo') 
    #         image = ax.contourf(lon, lat, varf, np.linspace(0, 1, 21), extend = "neither", cmap = cmo.ice, transform = ccrs.PlateCarree())
    #         if m == 1:
    #             ax.set_title('('+chr(ord('a')+8+nr)+') '+label+'   ')       
    #         else:
    #             ax.set_title( '('+chr(ord('a')+8+nmp+nr)+') '+ label+'   ')
    #         if nr == 0:
    #             ax.text(-90, -20, calendar.month_abbr[1:][m], rotation = 90, color = 'k', transform = ccrs.PlateCarree(), va = 'center', ha='center') 
            
    # cax = fig.add_axes([0.2,0.05,0.6,0.01])    
    # cbar = plt.colorbar(image, cax = cax, orientation = 'horizontal', ticks = np.linspace(0,1,6))
    # ax.axis("off")
    # fig.subplots_adjust(top=0.96, bottom=0.08, left = 0.08, right=0.95, hspace = 0.5, wspace=0.4)    
    # plt.savefig(pngfile)


    # # nrs = 2+np.size(pcts)
    # # nhr = round(0.5*nrs)
    # nrs = 2+np.size(pcts)
    # nhr = int(0.5*nrs)

    # model9 = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
    #           'IPSL-CM6A-LR', 'MIROC6', 
    #           'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']

    # mn = 'MMM'    
    # model10 = np.r_[np.array(model9).astype(object), np.array([mn]).astype(object)]
    # cols = {}    
    # for nm in range(np.size(model10)):
    #     model = model10[nm]
    #     cols[model] = cm.viridis(nm/9)
        
    # fontsize = 10
    # plt.rcParams['font.size'] = fontsize            
    # plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    # plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    # plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    # plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    # plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    # pngfile = figdir+'fig3.png'    
    # print(pngfile)
    # fig = plt.figure(figsize=(8,10), constrained_layout=True)
    # # fig = plt.figure(figsize=(8,10))
    # # gs = gridspec.GridSpec(7, nrs, figure=fig, height_ratios=[1,1,1,1,1,1,0.2])
    # gs = gridspec.GridSpec(6, nrs, figure=fig)
    # # gs0 = gridspec.GridSpec(3,1,figure=fig, height_ratios=[2,6,3])
    # # gs1 = gridspec.GridSpecFromSubplotSpec(nrows=1, ncols=3, subplot_spec=gs0[0,0], width_ratios=[3,3,1])    
    # ax = fig.add_subplot(gs[0,:nhr])
    # # ax = fig.add_subplot(gs1[0,0])    
    # for m in range(1,12,3):
    #     ax.plot(np.arange(ybgno, yendo+1), siarean[:,m], color = cm.viridis(m/(12-1)), label = calendar.month_abbr[1:][m])
        
    # ax.text(1960.5, 19.5, '(a)', color = 'k', ha = 'left', va = 'top')
    # ax.text(1.2*1960-0.2*2020, 20*1.25, r'[$\times 10^{12} \ {\rm m^2}$]', color = 'k', ha = 'left', va = 'top')    
    # ax.set_title('NH')
    # ax.set_xlim(1960, 2020)
    # ax.set_xticks(np.arange(1960, 2020+1, 20))
    # ax.set_ylim(0,20)
    # ax.set_yticks(np.linspace(0, 20, 5))
    
    # ax = fig.add_subplot(gs[0,nhr:2*nhr])
    # # ax = fig.add_subplot(gs[:2,nhr:2*nhr])
    # # ax = fig.add_subplot(gs1[0,1])        
    # for m in range(1,12,3):
    #     ax.plot(np.arange(ybgno, yendo+1), siareas[:,m], color = cm.viridis(m/(12-1)), label = calendar.month_abbr[1:][m]) 

    # ax.text(1960.5, 19.5, '(b)', color = 'k', ha = 'left', va = 'top')
    # ax.set_title('SH')    
    # ax.set_xlim(1960, 2020)
    # ax.set_xticks(np.arange(1960, 2020+1, 20))
    # ax.set_ylim(0,16)
    # ax.set_yticks(np.linspace(0, 20, 5))
    # ax.tick_params(labelleft=False)     
    # # ax.legend(ncol=1, loc='lower left', bbox_to_anchor=(1.02,0.0), handlelength=1)
    
    # ax = fig.add_subplot(gs[0,-1])
    # # ax = fig.add_subplot(gs2[0,2])        
    # for m in range(1,12,3):
    #     ax.plot(np.arange(ybgno, yendo+1), siarean[:,m], color = cm.viridis(m/(12-1)), label = calendar.month_abbr[1:][m])
    # ax.set_xlim(9999, 10000)
    # ax.axis("off")    
    # ax.legend(ncol=1, loc='center left', bbox_to_anchor=(-0.05,0.5), handlelength=1)

    # # gs2 = gridspec.GridSpecFromSubplotSpec(nrows=3, ncols=3, subplot_spec=gs0[1,0], width_ratios=[3,3,1])            
    # # nn = -1
    # nn = 0    
    # for scenario in ['ssp126', 'ssp245', 'ssp585']:
    #     nn += 1
    #     ax = fig.add_subplot(gs[nn,:nhr])
    #     # ax = fig.add_subplot(gs2[nn,0])        
    #     models = tdc.ModelsDefaults(scenario)
    #     nms = np.size(models)
    #     for nm in range(nms):
    #         # ax.plot(np.arange(ybgns, yends+1), sisclsms[scenario][nm].T[1], color = cm.viridis(nm/(nms-1)), label = models[nm])
    #         ax.plot(np.arange(ybgns, yends+1), sisclnms[scenario][nm].T[1], color = cols[models[nm]], label = models[nm][:2]) 
    #         ax.plot(np.arange(ybgns, yends+1), sisclnms[scenario][nm].T[7], '--', color = cols[models[nm]])

    #     ax.plot([2000,2008], [0.12, 0.12], '--k')
    #     ax.text(2010, 0.0, 'Aug', ha = 'left', va = 'bottom')
    #     ax.plot([2000,2008], [0.37, 0.37], 'k')
    #     ax.text(2010, 0.25, 'Feb', ha = 'left', va = 'bottom')                
        
    #     ax.text(0.99*ybgns+0.01*yends, 0.98*1.5, '('+chr(ord('a')+2*nn)+')', color = 'k', ha = 'left', va = 'top')
    #     ax.text(1.22*ybgns-0.22*yends, 0.5*1.5, 'SSP'+scenario[3]+'-'+scenario[4]+'.'+scenario[5], color = 'k', ha = 'left', va = 'center', rotation=90)
    #     ax.set_xlim(ybgns, yends)
    #     ax.set_xticks(np.arange(2000, 2100+1, 20))
    #     ax.set_ylim(0,1.5)
    #     ax.set_yticks(np.linspace(0, 1.5, 4))
        
    #     ax = fig.add_subplot(gs[nn,nhr:2*nhr])
    #     # ax = fig.add_subplot(gs2[nn,1])            
    #     for nm in range(nms):
    #         ax.plot(np.arange(ybgns, yends+1), sisclsms[scenario][nm].T[1], color = cols[models[nm]], label = models[nm][:2])
    #         ax.plot(np.arange(ybgns, yends+1), sisclsms[scenario][nm].T[7], '--', color = cols[models[nm]])

    #     ax.plot([2000,2008], [0.12, 0.12], '--k')
    #     ax.text(2010, 0.0, 'Aug', ha = 'left', va = 'bottom')
    #     ax.plot([2000,2008], [0.37, 0.37], 'k')
    #     ax.text(2010, 0.25, 'Feb', ha = 'left', va = 'bottom')
            
    #     ax.text(0.99*ybgns+0.01*yends, 0.98*1.5, '('+chr(ord('a')+2*nn+1)+')', color = 'k', ha = 'left', va = 'top')                 
    #     ax.set_xlim(ybgns, yends)
    #     ax.set_xticks(np.arange(2000, 2100+1, 20))
    #     ax.set_ylim(0,1.5)
    #     ax.set_yticks(np.linspace(0, 1.5, 4))        
    #     ax.tick_params(labelleft=False)
        
    #     # ax.legend(ncol=1, loc='lower left', bbox_to_anchor=(1.02,0.0), handlelength=1)
    #     ax = fig.add_subplot(gs[nn,-1])
    #     # ax = fig.add_subplot(gs2[nn,2])                
    #     for nm in range(nms):
    #         ax.plot(np.arange(ybgns, yends+1), sisclnms[scenario][nm].T[1], color = cols[models[nm]], label = models[nm][:2])
    #     ax.legend(ncol=2, loc='center left', bbox_to_anchor=(-0.05,0.5), handlelength=1, labelspacing = 0.25, columnspacing=1., handletextpad = 0.5)
    #     ax.set_xlim(9999, 10000)
    #     ax.axis("off")        

    # for m in [1,7]:
    #     nn += 1
    #     for nr in range(nrs):
    #         if nr == 0:
    #             label = '1850-1899'
    #             varf = sicn[m]
    #         elif nr == 1:
    #             label = '1995-2014'                
    #             varf = sicr[m]
    #         else:
    #             label = str(pcts[nr-2])+'%'
    #             varf = sics[nr-2,m]

    #         # label = label + '\n Feb'
    #         ax = fig.add_subplot(gs[nn,nr], projection = ccrs.SouthPolarStereo())
    #         # ax = fig.add_subplot(gs3[nn,nr], projection = ccrs.SouthPolarStereo())
    #         ax.add_feature(cfeature.LAND, color = 'w')
    #         ax.coastlines(lw=0.5)
    #         ax.set_extent([-180, 180, -90, -45], crs = ccrs.PlateCarree())
    #         mc.ctp_set_boundary_ax(ax, 'SouthPolarStereo') 
    #         image = ax.contourf(lon, lat, varf, np.linspace(0, 1, 21), extend = "neither", cmap = cmo.ice, transform = ccrs.PlateCarree())
    #         if m == 1:
    #             # ax.set_title(label)
    #             # ax.text(-60, -30, '('+chr(ord('a')+8+nr)+')', color = 'k', transform = ccrs.PlateCarree())
    #             ax.set_title('('+chr(ord('a')+8+nr)+') '+label+'   ')       
    #         else:
    #             # ax.set_title(label)                
    #             # ax.text(-60, -30, '('+chr(ord('a')+8+nrs+nr)+')', color = 'k', transform = ccrs.PlateCarree())
    #             ax.set_title( '('+chr(ord('a')+8+nrs+nr)+') '+ label+'   ')
    #         if nr == 0:
    #             ax.text(-90, -20, calendar.month_abbr[1:][m], rotation = 90, color = 'k', transform = ccrs.PlateCarree(), va = 'center', ha='center') 
            
    # cax = fig.add_axes([0.2,0.05,0.6,0.01])    
    # cbar = plt.colorbar(image, cax = cax, orientation = 'horizontal', ticks = np.linspace(0,1,6))
    # ax.axis("off")
    # fig.subplots_adjust(top=0.96, bottom=0.08, left = 0.08, right=0.95, hspace = 0.5, wspace=0.4)    
    # plt.savefig(pngfile)
    
    

def data(ifbase, ybgn, yend, varname = 'siareas'):
    print(ifbase)
    var = np.array([])
    for year in range(ybgn, yend+1):
        nc = netCDF4.Dataset(ifbase + str(year) + '.nc', 'r')
        var = np.concatenate([var, nc.variables[varname][:]], axis=0)        

    return var

def data_scl(fscl):

    scl = np.fromfile(fscl, '<f').reshape(-1,12)
    # scl = running_mean(scl, rmy)
    scl = np.concatenate([np.tile(scl[0], (int(0.5*(rmy-1)),1)), scl, np.tile(scl[-1], (int(0.5*(rmy-1)),1))], axis=0)
    scl = scl[ybgn-1850:]    

    return scl 
            
            
def running_mean(var, rmy):

    varrm = np.zeros_like(var)
    varrm[0] = np.mean(var[:rmy], axis=0)
    for n in range(np.shape(var)[0]-rmy):
        varrm[n+1] = varrm[n] + (var[n+rmy]-var[n])/rmy

    return varrm[:-rmy+1]

def obs_siarea(ybgno, yendo, dsrv = 'CLIMSRV'):

    lon, lat, sic = read_sic(ybgno, yendo, dsrv = dsrv)
    siarean, siareas = calc(lon, lat, sic)    

    return siarean, siareas

def cmip_siscl(ybgns, yends, ybgnr, yendr):
    
    sisclsms = {}
    sisclnms = {}    
    esmsem = em.EsmsUserMultiModel()
    for scenario in ['ssp126', 'ssp245', 'ssp585']:
        models = tdc.ModelsDefaults(scenario)
        nms = np.size(models)
        for model in models:
            print(model)
            sisclsm0, sisclnm0 = sias.siscales(model, scenario, ybgns, yends, ybgnr, yendr, varname = 'siconc', esms = esmsem[model])
    
            if model == models[0]:
                sisclsm = sisclsm0[np.newaxis]
                sisclnm = sisclnm0[np.newaxis]
            else:
                sisclsm = np.vstack((sisclsm, sisclsm0[np.newaxis]))
                sisclnm = np.vstack((sisclnm, sisclnm0[np.newaxis]))
                
        sisclsms[scenario] = sisclsm
        sisclnms[scenario] = sisclnm        

    return sisclsms, sisclnms            
            

def read_sic(ybgno, yendo, dsrv = 'CLIMSRV'):


    if dsrv == 'NOAA':
        fname = varsrv.datadirname()+'/obs/SeaIce/COBESIC2_NOAA/icec.mon.mean.nc'
        nc = netCDF4.Dataset(fname, 'r')
        lon = nc.variables['lon'][:]
        lat = nc.variables['lat'][:]        
        var = nc.variables['icec'][(ybgno-1850)*12:(yendo+1-1850)*12].reshape(-1,12,180,360)
    else:
        for year in range(ybgno, yendo+1):
            if dsrv == 'INPUT':
                ifbase = varsrv.datadirname()+'/TSE-C/input/PAST_BIAS/FORA-Proj_6120_5525_dy1_mod_20240123/cobe-sic2_1x1_'            
                lon, lat, var0 = data_grb2(ifbase + str(year) + '.grb2')
            else:
                if dsrv == 'CLIMSRV':
                    ifbase = varsrv.datadirname()+'/obs/SST/COBESST2_CLIMSRV/netCDF/cobe-sst2.'                    
                    varname = 'siconc'
                elif dsrv == 'JMA': 
                    ifbase = varsrv.datadirname()+'/obs/SeaIce/COBESIC2_JMA/netCDF/cobe-sic2.'
                    varname = 'siconc'                    
                elif dsrv == 'pub':
                    ifbase = varsrv.datadirname()+'/obs/SeaIce/COBESIC2_JMA/netCDF/cobe-sic2.' 
                    varname = 'siconc'
                    
                lon, lat, var0 = data_nc(ifbase + str(year) + '.nc', varname)
                
            if year == ybgno:
                var = var0[np.newaxis]
            else:
                var = np.ma.vstack((var, var0[np.newaxis]))

    return lon, lat, var
                
def data_grb2(filename):

    grbf = pygrib.open(filename)
    
    lon = grbf.message(1).data()[2][0]
    lat = grbf.message(1).data()[1].T[0]
    im = np.size(lon); jm = np.size(lat)
    for m in range(2,14):
        if m == 2:
            var = grbf.message(m).data()[0].reshape(1,jm,im)
        else:
            var = np.ma.concatenate([var, grbf.message(m).data()[0].reshape(1,jm,im)], axis=0)
            
    return lon, lat, var


def data_nc(filename, varname):

    nc = netCDF4.Dataset(filename, 'r')
    lon = nc.variables['lon'][:]
    lat = nc.variables['lat'][:]        
    var = nc.variables[varname][:]    

    return lon, lat, var


def calc(lon, lat, var, msk = np.array([])):

    R0 = 6.375e6
    areae = 4.*np.pi*R0*R0
    dlat = np.diff(lat)[0]
    dlon = np.diff(lon)[0]
    lons, lats = np.meshgrid(lon, lat)
    areacello = 0.5 * areae * (np.sin(np.deg2rad(lats+0.5*dlat)) - np.sin(np.deg2rad(lats-0.5*dlat)))*dlon/360.
    msk = var.mask
    areacellon = areacello.copy()
    areacellos = areacello.copy()    
    areacellon[lats < 0.] = 0.
    areacellos[lats > 0.] = 0.
    var[msk] = 0.
    
    siarean = np.tensordot(var, areacellon, axes =([-2,-1], [-2,-1])) * 1.e-12
    siareas = np.tensordot(var, areacellos, axes =([-2,-1], [-2,-1])) * 1.e-12    

    return siarean, siareas


if __name__ == '__main__':
    main(dpi = dpi, nf = nf)

        
    
    
    
        
