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
dpi = 900
nf = 16

def main(dpi = None, nf = 16):

    figdir = ff.figdir(dpi = dpi)
    
    # years = [1961, 1981, 2001]
    # years = [1971, 1991, 2011]
    years = [1970, 1990, 2010]        
    mons = [2,8]
    expdir0 = 'PAST_BIAS/'
    model0 = 'FORA-Proj_6120_5525_dy1_mod_20240123'
    
    # expdir = 'NWM_BIAS/'
    # model = 'FORA-Proj_6120_5525_dy1_nwm'

    expdir = 'NWM_BIAS/'
    model = 'FORA-Proj_6120_5525_dy1_cobesim'

    fbase0 = varsrv.datadirname()+'/TSE-C/input/'+expdir0+model0+'/cobe-sic2_1x1'
    fbase  = varsrv.datadirname()+'/TSE-C/input/'+expdir +model +'/cobe-sic2_1x1'        
    for year in years:
        print(year)
        grbf0 = pygrib.open(fbase0+ '_' +str(year)+'.grb2')
        grbf  = pygrib.open(fbase + '_' +str(year)+'.grb2')        
        for m in mons:
            sicp0 = grbf0.message(m+1).data()[0]
            sicn0 =  grbf.message(m+1).data()[0]
            if m == mons[0]:
                sicp = sicp0[np.newaxis]
                sicn = sicn0[np.newaxis]                
            else:
                sicp = np.ma.vstack((sicp,sicp0[np.newaxis]))
                sicn = np.ma.vstack((sicn,sicn0[np.newaxis]))
                
        if year == years[0]:
            sicps = sicp[np.newaxis]
            sicns = sicn[np.newaxis]                
        else:
            sicps = np.ma.vstack((sicps,sicp[np.newaxis]))
            sicns = np.ma.vstack((sicns,sicn[np.newaxis]))            

    lon = np.arange(0.5, 360.5)
    lat = np.arange(-89.5, 90.5)    

    # figdir = 'fig/20250919/'
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)                


    nys = np.shape(sicps)[0]
    nms = np.shape(sicps)[1]
        
    fontsize = 10
    plt.rcParams['font.size'] = fontsize            
    plt.rcParams["axes.titlesize"]  = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"]  = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    
    
    # pngfile = figdir+'fig16.png'
    pngfile = figdir+'fig'+str(nf)+'.png'        
    print(pngfile)
    fig = plt.figure(figsize=(8,4), constrained_layout=True)
    gs = gridspec.GridSpec(nms, 2*nys, figure=fig)
    for nm in range(nms):
        for ny in range(nys):
            ax = fig.add_subplot(gs[nm,ny], projection = ccrs.SouthPolarStereo())
            ax.add_feature(cfeature.LAND, color = 'w')
            ax.coastlines(lw=0.5)
            ax.set_extent([-180, 180, -90, -45], crs = ccrs.PlateCarree())
            mc.ctp_set_boundary_ax(ax, 'SouthPolarStereo') 
            image = ax.contourf(lon, lat, sicps[ny,nm], np.linspace(0, 1, 21), extend = "neither", cmap = cmo.ice, transform = ccrs.PlateCarree())
            # ax.set_title(calendar.month_abbr[mons[nm]] + '/' + str(years[ny])+' (Pres.)')
            if ny == 1:
                ax.set_title('Present Climate ('+calendar.month_abbr[mons[nm]]+')\n'+'('+chr(ord('a')+2*nm*nys+ny)+') '+str(years[ny])+'   ')
            else:
                ax.set_title(' \n'+'('+chr(ord('a')+2*nm*nys+ny)+') '+str(years[ny])+'   ')


            ax = fig.add_subplot(gs[nm,nys+ny], projection = ccrs.SouthPolarStereo())            
            ax.add_feature(cfeature.LAND, color = 'w')
            ax.coastlines(lw=0.5)
            ax.set_extent([-180, 180, -90, -45], crs = ccrs.PlateCarree())
            mc.ctp_set_boundary_ax(ax, 'SouthPolarStereo') 
            image = ax.contourf(lon, lat, sicns[ny,nm], np.linspace(0, 1, 21), extend = "neither", cmap = cmo.ice, transform = ccrs.PlateCarree())
            # ax.set_title(calendar.month_abbr[mons[nm]] + '/' + str(years[ny])+' (NWM)')
            if ny == 1:
                ax.set_title('Coefficient of COBE-SST2 ('+calendar.month_abbr[mons[nm]]+')\n'+'('+chr(ord('a')+2*nm*nys+ny+3)+') '+str(years[ny])+'   ')
            else:
                ax.set_title(' \n'+'('+chr(ord('a')+2*nm*nys+ny+3)+') '+str(years[ny])+'   ')


    cax = fig.add_axes([0.2,0.08,0.6,0.02])    
    cbar = plt.colorbar(image, cax = cax, orientation = 'horizontal', ticks = np.linspace(0,1,6))
    fig.subplots_adjust(top=0.9, bottom=0.1, left = 0.05, right=0.95, hspace = 0.1, wspace=0.1)
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)
    


if __name__ == '__main__':
    main(dpi = dpi, nf = nf)    

        
    
    
    
        
