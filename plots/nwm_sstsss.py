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
# import tos_eof_em_em_mm as teem
sys.path.append(pldir+"../cmip")
import cmip.cmip_data as cd
import esms_user as em
import var2d_eof_em_em_out as vout
import tostrnd2thetaosotrnd as tos23d
sys.path.append(pldir+"../ANL/filter")
import lowpass as lp
sys.path.append(pldir+"../io_interface")
import io_interface.nc_write as ncw
sys.path.append(pldir+"../map")
import map_cartopy as mc
sys.path.append(pldir+"../machine")
import varsrv
sys.path.append(pldir+"../obs")    
import obs.read_sst_module as rs    
# sys.path.append(cmdir + "../eof")
# import eof.eofs as eof
from eofs.standard import Eof
import calendar    
import FigureModule as FM
import matplotlib.cm as cm
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.ticker as mticker
import matplotlib.path as mpath
import cmocean.cm as cmo

dpi = None
# dpi = 900
nf = 8

def main(dpi = None, nf = 8):

    figdir = ff.figdir(dpi = dpi)

    pngfile = figdir+'fig'+str(nf)+'.png'
    print(pngfile)
    
    ybgnp = 1850; yendp = 2025
    # ybgnp = 1855; yendp = 2025; ycedgp = 5
    mon = 2
    scenario = 'ssp245'
    day = calendar.mdays[1:]

    ksb = 28 # 300 m 

    lon, lat, ssto = rs.read_sst(1850, 2020, dataname = 'COBESST2', dsrv = 'CLIM', cann = True)
    
    fbaset0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/thetao_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'
    fbases0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/so_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'    
    for year in range(ybgnp, yendp+1):
        print(year)
        nc = netCDF4.Dataset(fbaset0+str(year), 'r')
        sst0 = np.average(nc.variables['thetao'][:,0], weights= day, axis=0)[np.newaxis]
        tsb0 = np.average(nc.variables['thetao'][:,ksb], weights= day, axis=0)[np.newaxis]
        nc.close()
        
        nc = netCDF4.Dataset(fbases0+str(year), 'r')        
        sss0 = np.average(nc.variables['so'][:,0], weights= day, axis=0)[np.newaxis]        
        nc.close()        
        if year == ybgnp:
            sst = sst0.copy()
            sss = sss0.copy()
            tsb = tsb0.copy()                        
        else:
            sst = np.ma.vstack((sst, sst0.copy()))
            sss = np.ma.vstack((sss, sss0.copy()))
            tsb = np.ma.vstack((tsb, tsb0.copy()))

    dsstc = np.mean(sst[ :50],axis=0)-np.mean(sst[ 1961-1850:2021-1850],axis=0)
    dsssc = np.mean(sss[ :50],axis=0)-np.mean(sss[ 1961-1850:2021-1850],axis=0)
    dtsbc = np.mean(tsb[ :50],axis=0)-np.mean(tsb[ 1961-1850:2021-1850],axis=0)        
    dssto = np.mean(ssto[:50],axis=0)-np.mean(ssto[1961-1850:2021-1850],axis=0)

    areac = np.deg2rad(1)*np.deg2rad(1)*np.cos(np.deg2rad(lat))[:,np.newaxis]*(1-dsstc.mask.astype(float))
    areao = np.deg2rad(1)*np.deg2rad(1)*np.cos(np.deg2rad(lat))[:,np.newaxis]*(1-dssto.mask.astype(float))

    dtgmc = np.sum(dsstc*areac)/np.sum(areac)
    dtgmo = np.sum(dssto*areao)/np.sum(areao)    
    # print(dtgmc, dtgmo, dtgmc-dtgmo)
    
    # varf = np.ma.array([dsstc, dsssc, dssto, dsstc-dssto])
    # label = ["(a) Ensemble Mean SST", "(b) Ensemble Mean SSS", "(c) COBE-SST2", "(d) (a)-(c)"]

    varf = np.ma.array([dsstc, dssto, dsstc-dssto, dtsbc, dsssc])
    # label = ["(a) Ensemble Mean SST", "(b) COBE-SST2", "(c) (a)-(b)", "(d) Ensemble Mean 300m Temperature", "(e) Ensemble Mean SSS"]
    label = ["(a) Forced SST Change", "(b) COBE-SST2", "(c) (a)-(b)", "(d) Forced 300m Temperature Change", "(e) Forced SSS Change"]    


    nvs = np.shape(varf)[0]
    # vrs = [[-0.8,0.8,5], [-0.8,0.8,5], [-0.4,0.4,5], [-0.8,0.8,5], [-0.2,0.2,5]]
    # vrs = [[-0.8,0.8,5], [-0.8,0.8,5], [-0.4,0.4,5], [-0.6,0.6,5], [-0.2,0.2,5]]
    vrs = [[-0.8,0.8,5], [-0.8,0.8,5], [-0.4,0.4,5], [-0.4,0.4,5], [-0.2,0.2,5]]        
    ncols = 2
    nncols = ncols
    nrows = int((nvs+1)/ncols)    
    nnrows = nrows

    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    plt.rcParams['font.size'] = 10
    plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    units = [r"[$\!{}^\circ\!\mathrm{C}$]", r"[$\!{}^\circ\!\mathrm{C}$]", r"[$\!{}^\circ\!\mathrm{C}$]", r"[$\!{}^\circ\!\mathrm{C}$]", "[\u2030]"]
    
    fig = plt.figure(figsize = (8, 8))
    ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection)).reshape(nnrows, nncols)
    for nn in range(ncols*nrows):        
        nr = int(nn/ncols)
        nc = np.mod(nn,ncols)
        if nn < nvs:
            if nc == 0:
                cformy = True
            else:
                cformy = False
            if nr == nrows-1:
                cformx = True            
            else:
                if (nr == nrows-2)*(nc == ncols-1):
                    cformx = True
                else:
                    cformx = False                
            
            ax[nr, nc].add_feature(cfeature.LAND, color = 'w')
            ax[nr, nc].coastlines(lw=0.5)
            ax[nr, nc] = mc.ax_setgrd(ax[nr,nc], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
            ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[nr,nc], lon, lat, varf[nn], vr=vrs[nn], cmap = cmo.balance)
            ax[nr,nc] = ax0
            cbar = plt.colorbar(image0, ax = ax[nr,nc], orientation = 'horizontal', ticks = vtick0, shrink=1., fraction = 0.06)
            cbar.ax.text(1.08, -1.5, units[nn],transform=cbar.ax.transAxes, va='center', ha='left')        
            ax[nr,nc].set_title(label[nn])
        else:
            ax[nr,nc].remove()            
    
        
    plt.tight_layout()
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)    
    plt.close()
    

if __name__ == '__main__':
    main(dpi = dpi, nf = nf)
