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
# sys.path.append("../machine")
sys.path.append(pldir+"../machine")
import varsrv
# sys.path.append("../cmip")
sys.path.append(pldir+"../cmip")
import siareascl as sias
import esms_user as em
# sys.path.append("../tsec")
sys.path.append(pldir+"../tsec")
import tseq_data_ctl as tdc
import sic_retreats as sr
# sys.path.append("../obs")
sys.path.append(pldir+'../obs')
import obs.read_sst_module as rs
# sys.path.append("../map")
sys.path.append(pldir+'../map')
import map_cartopy as mc
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.ticker as mticker
import matplotlib.path as mpath
import cmocean.cm as cmo
# from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
from cartopy.mpl.ticker import LatitudeFormatter,LongitudeFormatter

dpi = None
# dpi = 900
nf = 17

def main(dpi = None, nf = 17):

    figdir = ff.figdir(dpi = dpi)
    
    year = 2050
    mons = [2,8]
    # vs = ["_v50", "_v10", "_v30"]
    vs = ["_v05", "_v01", "_v03"]
    label = ['1970', '1990', '2010']
    expdir = 'SSP245_BIAS_FORA-Proj_defsi/'
    models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
              'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']    
    lon = np.arange(0.5, 360.5)
    lat = np.arange(-89.5, 90.5)    
    for model in models:
        for v in vs:
            fbase  = '/data16/theme-C/usijimay/TSE-C/input/'+expdir+model+v+'/cobe-sic2_1x1'            
            grbf  = pygrib.open(fbase + '_' +str(year)+'.grb2')        
            for m in mons:
                sic0 =  grbf.message(m+1).data()[0]
                if m == mons[0]:
                    sic = sic0[np.newaxis]                
                else:
                    sic = np.ma.vstack((sic,sic0[np.newaxis]))
            if v == vs[0]:
                sicv = sic[np.newaxis]
            else:
                sicv = np.ma.vstack((sicv,sic[np.newaxis]))                
                    
        if model == models[0]:
            sics = sicv[np.newaxis]
        else:
            sics = np.ma.vstack((sics,sicv[np.newaxis]))
                
    # figdir = 'fig/20250919/'    
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)                

        
    nms = np.size(models)
    nvs = np.size(vs)
        
    fontsize = 10
    plt.rcParams['font.size'] = fontsize            
    plt.rcParams["axes.titlesize"]  = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"]  = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    


    pngfile = figdir+'fig'+str(nf)+'.png'    
    print(pngfile)
    fig = plt.figure(figsize=(8,6), constrained_layout=True)
    gs = gridspec.GridSpec(int(0.5*nms), 2*nvs, figure=fig)
    for nm in range(nms):
        for nv in range(nvs):
            ax = fig.add_subplot(gs[int(0.5*nm),nv+np.mod(nm,2)*nvs], projection = ccrs.NorthPolarStereo())            
            ax.add_feature(cfeature.LAND, color = 'w')
            ax.coastlines(lw=0.5)
            ax.set_extent([-180, 180, 45, 90], crs = ccrs.PlateCarree())
            mc.ctp_set_boundary_ax(ax, 'NorthPolarStereo') 
            image = ax.contourf(lon, lat, sics[nm,nv,0], np.linspace(0, 1, 21), extend = "neither", cmap = cmo.ice, transform = ccrs.PlateCarree())
            # ax.set_title(calendar.month_abbr[mons[nm]] + '/' + str(years[nv])+' (Pres.)')
            # ax.set_title(str(years[nv]))
            if nv == 1:
                ax.set_title(models[nm]+'\n'+'('+chr(ord('a')+nm*nvs+nv)+') '+label[nv]+'   ')
            else:
                ax.set_title(' \n'+'('+chr(ord('a')+nm*nvs+nv)+') '+label[nv]+'   ')

    cax = fig.add_axes([0.2,0.08,0.6,0.02])    
    cbar = plt.colorbar(image, cax = cax, orientation = 'horizontal', ticks = np.linspace(0,1,6))
    fig.subplots_adjust(top=0.95, bottom=0.1, left = 0.05, right=0.95, hspace = 0.1, wspace=0.1)
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)


    pngfile = figdir+'fig'+str(nf+1)+'.png'    
    print(pngfile)
    fig = plt.figure(figsize=(8,6), constrained_layout=True)
    gs = gridspec.GridSpec(int(0.5*nms), 2*nvs, figure=fig)
    for nm in range(nms):
        for nv in range(nvs):
            ax = fig.add_subplot(gs[int(0.5*nm),nv+np.mod(nm,2)*nvs], projection = ccrs.NorthPolarStereo())            
            ax.add_feature(cfeature.LAND, color = 'w')
            ax.coastlines(lw=0.5)
            ax.set_extent([-180, 180, 45, 90], crs = ccrs.PlateCarree())
            mc.ctp_set_boundary_ax(ax, 'NorthPolarStereo') 
            image = ax.contourf(lon, lat, sics[nm,nv,1], np.linspace(0, 1, 21), extend = "neither", cmap = cmo.ice, transform = ccrs.PlateCarree())
            # ax.set_title(calendar.month_abbr[mons[nm]] + '/' + str(years[nv])+' (Pres.)')
            # ax.set_title(str(years[nv]))
            # ax.set_title(label[nv])
            if nv == 1:
                ax.set_title(models[nm]+'\n'+'('+chr(ord('a')+nm*nvs+nv)+') '+label[nv]+'   ')                                
            else:
                ax.set_title(' \n'+'('+chr(ord('a')+nm*nvs+nv)+') '+label[nv]+'   ')

    cax = fig.add_axes([0.2,0.08,0.6,0.02])    
    cbar = plt.colorbar(image, cax = cax, orientation = 'horizontal', ticks = np.linspace(0,1,6))
    fig.subplots_adjust(top=0.95, bottom=0.1, left = 0.05, right=0.95, hspace = 0.1, wspace=0.1)
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)  


if __name__ == '__main__':
    main(dpi = dpi, nf = nf)    


        
    
    
    
        
