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
nf = 11

def main(dpi = None, nf = 11):

    figdir = ff.figdir(dpi = dpi)
    
    # figdir = 'fig/20250919/'
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)

    pngfile = figdir+'fig11.png'
    print(pngfile)
    
    ybgn = 1850; yendp = 2025
    ybgnp = 1855; yendp = 2025; ycedgp = 5
    mon = 2
    scenario = 'ssp245'
    day = calendar.mdays[1:]

    lon, lat, ssto = rs.read_sst(1850, 2020, dataname = 'COBESST2', dsrv = 'CLIM', cann = True)        
    
    fbaset0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/thetao_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'
    fbases0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/so_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'    
    for year in range(ybgnp, yendp+1):
        print(year)
        nc = netCDF4.Dataset(fbaset0+str(year), 'r')
        sst0 = np.average(nc.variables['thetao'][:,0], weights= day, axis=0)[np.newaxis]
        nc.close()
        
        nc = netCDF4.Dataset(fbases0+str(year), 'r')        
        sss0 = np.average(nc.variables['so'][:,0], weights= day, axis=0)[np.newaxis]        
        nc.close()        
        if year == ybgnp:
            sst = sst0.copy()
            sss = sss0.copy()            
        else:
            sst = np.ma.vstack((sst, sst0.copy()))
            sss = np.ma.vstack((sss, sss0.copy()))            

    dsstc = np.mean(sst[ :50],axis=0)-np.mean(sst[ 1961-1850:2021-1850],axis=0)
    dsssc = np.mean(sss[ :50],axis=0)-np.mean(sss[ 1961-1850:2021-1850],axis=0)    
    dssto = np.mean(ssto[:50],axis=0)-np.mean(ssto[1961-1850:2021-1850],axis=0)

    areac = np.deg2rad(1)*np.deg2rad(1)*np.cos(np.deg2rad(lat))[:,np.newaxis]*(1-dsstc.mask.astype(float))
    areao = np.deg2rad(1)*np.deg2rad(1)*np.cos(np.deg2rad(lat))[:,np.newaxis]*(1-dssto.mask.astype(float))

    dtgmc = np.sum(dsstc*areac)/np.sum(areac)
    dtgmo = np.sum(dssto*areao)/np.sum(areao)    
    # print(dtgmc, dtgmo, dtgmc-dtgmo)
    
    varf = np.ma.array([dsstc, dsssc, dssto, dsstc-dssto])
    label = ["(a) Ensemble Mean SST", "(b) Ensemble Mean SSS", "(c) COBE-SST2", "(d) (a)-(c)"] 

    
    vrs = [[-0.8,0.8,5], [-0.2,0.2,5], [-0.8,0.8,5], [-0.4,0.4,5]]
    ncols = 2
    nncols = ncols
    nrows = int(4/ncols)
    nnrows = nrows

    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    plt.rcParams['font.size'] = 10
    plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    fig = plt.figure(figsize = (8, 6))
    ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection)).reshape(nnrows, nncols)
    for nn in range(4):        
        nr = int(nn/ncols)
        nc = np.mod(nn,ncols)
        if nc == 0:
            cformy = True
        else:
            cformy = False
        if nr == nrows-1:
            cformx = True            
        else:
            cformx = False
            
        ax[nr, nc].add_feature(cfeature.LAND, color = 'w')
        ax[nr, nc].coastlines(lw=0.5)
        ax[nr, nc] = mc.ax_setgrd(ax[nr,nc], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
        ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[nr,nc], lon, lat, varf[nn], vr=vrs[nn], cmap = cmo.balance)
        ax[nr,nc] = ax0
        cbar = plt.colorbar(image0, ax = ax[nr,nc], orientation = 'horizontal', ticks = vtick0)  
        ax[nr,nc].set_title(label[nn])
        
    plt.tight_layout()
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)    
    plt.close()



    # figdir = 'fig/MIZUTA/'
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)

    # pngfile = figdir+'SST1960s.png'
    

    
    # vr = [-2, 2, 5]
    # vr = [-3, 3, 7]        
    # ncols = 3
    # y0 = 0.08
    # dy = 0.02
    # nncols = ncols
    # nrows = int(6/ncols)
    # nnrows = nrows
    # projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    # hratio = 5*np.ones(nnrows); hratio[-1] = 1
    # gs_kw = dict(height_ratios = hratio) 
    # wdt = 1/nncols
    # figdir = os.path.dirname(pngfile)
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)

    # plt.rcParams['font.size'] = 11

    # fig = plt.figure(figsize = (8, 4))
    # gs = gridspec.GridSpec(nnrows, nncols, figure=fig)        
    # for nn in range(5):        
    #     nr = int(nn/ncols)
    #     nc = np.mod(nn,ncols)
    #     if nc == 0:
    #         cformy = True
    #     else:
    #         cformy = False
    #     if nr == nrows-1:
    #         cformx = True            
    #     else:
    #         cformx = False

    #     ax = fig.add_subplot(gs[nr,nc], projection = projection)            
    #     ax.add_feature(cfeature.LAND, color = 'w')
    #     ax.coastlines(lw=0.5)
    #     ax = mc.ax_setgrd(ax, cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #     ax0, image0, vtick0, vticklabel0 = mc.imcf(ax, lon, lat, varf[nn], vr=vr, cmap = cmo.balance)
    #     ax = ax0                
    #     ax.set_title(label[nn]+' ('+'{:.2f}'.format(nrmf[nn])+')')                    

    # cax = fig.add_axes([0.2,0.1,0.6,0.02])    
    # cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = np.linspace(vr[0],vr[1],vr[2]))
    # fig.subplots_adjust(top=0.98, bottom=0.12, left = 0.08, right=0.98, hspace = -0.2, wspace=0.1)            
    # ax = fig.add_subplot(gs[-1,-1])
    # pos = ax.get_position()
    # # ax.set_position([0.9*pos.x0+0.1*pos.x1, 0.8*pos.y0+0.2*pos.y1, 0.9*pos.width, pos.height * 0.6])
    # ax.set_position([0.9*pos.x0+0.1*pos.x1, 0.8*pos.y0+0.2*pos.y1, 0.6*pos.width, pos.height * 0.6])        
    # for nn in range(5):
    #     ax.plot(np.arange(1855,2016), vart[nn], color = cols[nn], label = '('+chr(ord('a')+nn)+')')
    # ax.set_xlim(1850,2015)
    # ax.set_xticks(np.arange(1850,2025,50))
    # ax.set_ylim(-3,3)
    # ax.set_yticks(np.linspace(-3,3,7))
    # ax.legend(ncol=1, loc='center left', bbox_to_anchor=(0.,0.5), handlelength=1)
    # plt.savefig(pngfile)    
    # plt.close()



    
    # varf = np.ma.array([cvnc[0], cvnc[1], ptngmo, cvno[0]])
    # nrmf = np.ma.array([nrmc[0], nrmc[1], nrmgmo, nrmo[0]])
    # label = ["Ensemble Mean EOF 1", "Ensemble Mean EOF 2", "Global Mean", "COBE-SST2 EOF1"]
    
    
    # vr = [-4, 4, 5]
    # vr = [-2, 2, 5]
    # vr = [-3, 3, 7]        
    # ncols = 2
    # y0 = 0.08
    # dy = 0.02
    # # ncols = 4
    # # y0 = 0.04
    # # dy = 0.01*3/nrows    
    # nncols = ncols
    # nrows = int(4/ncols)
    # nnrows = nrows+1
    # projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    # hratio = 5*np.ones(nnrows); hratio[-1] = 1
    # gs_kw = dict(height_ratios = hratio) 
    # wdt = 1/nncols
    # figdir = os.path.dirname(pngfile)
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)

    # plt.rcParams['font.size'] = 11

    # fig = plt.figure(figsize = (8, 5))
    # ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)
    # for nn in range(4):        
    #     nr = int(nn/ncols)
    #     nc = np.mod(nn,ncols)
    #     if nc == 0:
    #         cformy = True
    #     else:
    #         cformy = False
    #     if nr == nrows-1:
    #         cformx = True            
    #     else:
    #         cformx = False
            
    #     ax[nr, nc].add_feature(cfeature.LAND, color = 'w')
    #     ax[nr, nc].coastlines(lw=0.5)
    #     ax[nr, nc] = mc.ax_setgrd(ax[nr,nc], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #     ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[nr,nc], lon, lat, varf[nn], vr=vr, cmap = cmo.balance)
    #     ax[nr,nc] = ax0
                
    #     ax[nr,nc].set_title(label[nn]+' ('+'{:.2f}'.format(nrmf[nn])+')')
        
            
    # cax = fig.add_axes([0.05+0.1*wdt, y0, 0.9*(ncols-0.2)*wdt, dy])        
    # cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
        
    # for nc in range(ncols):
    #     ax[-1,nc].remove()

    # plt.tight_layout()
    # plt.savefig(pngfile)    
    # plt.close()


    

if __name__ == '__main__':
    main(dpi = dpi, nf = nf)
