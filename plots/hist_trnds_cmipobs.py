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
import matplotlib.gridspec as gridspec
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.ticker as mticker
import matplotlib.path as mpath
import cmocean.cm as cmo

dpi = None
# dpi = 900
nf = 9

def main(dpi = None, nf = 9):

    figdir = ff.figdir(dpi = dpi)
    
    # figdir = 'fig/20250919/'
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)
        
    # pngfile = figdir+'fig9.png'
    pngfile = figdir+'fig'+str(nf)+'.png'
    print(pngfile)
    ybgn = 1850; yendp = 2025
    ybgnp = 1855; yendp = 2025; ycedgp = 5
    mon = 2
    scenario = 'ssp245'
    varname = 'thetao'
    day = calendar.mdays[1:]

    lon, lat, ssto = rs.read_sst(1850, 2020, dataname = 'COBESST2', dsrv = 'CLIM', cann = True)        
    coslat = np.cos(np.deg2rad(lat)).clip(0.,1.)
    wgts = np.sqrt(coslat/np.sum(coslat))[np.newaxis].T
    area0 = np.deg2rad(1)*coslat[:,np.newaxis]*np.deg2rad(np.ones(360))
    
    fbase0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/'+varname+'_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'
    for year in range(ybgnp, yendp+1):
        nc = netCDF4.Dataset(fbase0+str(year), 'r')
        var0 = np.average(nc.variables[varname][:,0], weights= day, axis=0)[np.newaxis]
        # var0 = nc.variables[varname][mon-1:mon,0]
        nc.close()
        if year == ybgnp:
            var = var0.copy()
        else:
            var = np.ma.vstack((var, var0.copy()))

    areac = area0 * (1-var.mask.astype(float)[0])
    solver = Eof(var[5:]-np.mean(var[5:], axis=0), weights = wgts)
    egvc = solver.eigenvalues()        
    pcnc = solver.pcs(pcscaling = 1).T
    cvnc = solver.eofsAsCovariance()[:2]
    vfrc = solver.varianceFraction()
    
    
    nrmc = np.sqrt(np.sum(cvnc*cvnc*areac, axis = (-2,-1))/np.sum(areac, axis=(-2,-1)))
    cvnc = (cvnc.T/nrmc.T).T    
    
    sstgmo = rs.read_sst_gm(1850, 2020, dataname = 'COBESST2', dsrv = 'CLIM', cann = True)
    
    areao = area0 * (1-ssto.mask.astype(float)[0])
    sstgmo = lp.lowpass(sstgmo, 10)
    tmp = sstgmo[5:-5]-np.mean(sstgmo[5:-5])
    tmp = tmp/np.sqrt(np.sum(tmp*tmp/(np.size(tmp)-1)))
    ptngmo = np.sum(tmp*ssto[5:-5].T, axis=-1).T/np.sum(tmp*tmp)
    nrmgmo = np.sqrt(np.sum(ptngmo*ptngmo*areao, axis = (-2,-1))/np.sum(areao, axis=(-2,-1)))
    ptngmo = (ptngmo.T/nrmgmo.T).T    

    
    sstlpo = lp.lowpass(ssto, 10, axis=0)
    
    solver = Eof(sstlpo[5:-5]-np.mean(sstlpo[5:-5], axis=0), weights = wgts)
    egvo = solver.eigenvalues()        
    pcno = solver.pcs(pcscaling = 1).T
    cvno = solver.eofsAsCovariance()[:2]

    nrmo = np.sqrt(np.sum(cvno*cvno*areao, axis = (-2,-1))/np.sum(areao, axis=(-2,-1)))
    cvno = (cvno.T/nrmo.T).T


    varf = np.ma.array([cvnc[0], cvnc[1], ptngmo, cvno[0], cvno[1]])
    nrmf = np.ma.array([nrmc[0], nrmc[1], nrmgmo, nrmo[0], nrmo[1]])
    vart = np.ma.array([pcnc[0][:-5], pcnc[1][:-5], tmp, pcno[0], pcno[1]])
    # areaf = area0 * (1-varf.mask.astype(float))    
    # vart = (np.sum(varf*areaf, axis=(-2,-1))/np.sum(areaf, axis=(-2,-1)) * nrmf * vart.T).T
    
    label = ["(a) multi-model EOF 1", "(b) multi-model EOF 2", "(c) observed GMSST", "(d) observed EOF 1", "(e) observed EOF 2"]    

    cols = ['r', 'b', 'g', 'orange', 'c']
    vr = [-4, 4, 5]
    vr = [-2, 2, 5]
    vr = [-3, 3, 7]
    # vr = [-.6, .6, 7]
    yr = [-3,3,7]
    # yr = [-.6, .6, 7]    
    ncols = 3
    y0 = 0.08
    dy = 0.02
    nncols = ncols
    nrows = int(6/ncols)
    nnrows = nrows
    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    hratio = 5*np.ones(nnrows); hratio[-1] = 1
    gs_kw = dict(height_ratios = hratio) 
    wdt = 1/nncols

    plt.rcParams['font.size'] = 10
    plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    fig = plt.figure(figsize = (8, 4))
    gs = gridspec.GridSpec(nnrows, nncols, figure=fig)        
    for nn in range(5):        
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

        ax = fig.add_subplot(gs[nr,nc], projection = projection)            
        ax.add_feature(cfeature.LAND, color = 'w')
        ax.coastlines(lw=0.5)
        ax = mc.ax_setgrd(ax, cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
        ax0, image0, vtick0, vticklabel0 = mc.imcf(ax, lon, lat, varf[nn], vr=vr, cmap = cmo.balance)
        ax = ax0                
        # ax.set_title(label[nn]+' ('+'{:.2f}'.format(nrmf[nn])+')')                    
        if np.abs(nrmf[nn]) >= 1.e-1:
            ax.set_title(label[nn]+' ('+'{:.2f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$"+")")
        elif np.abs(nrmf[nn]) >= 1.e-2:
            ax.set_title(label[nn]+' ('+'{:.3f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$"+")")      
            
    cax = fig.add_axes([0.2,0.1,0.6,0.02])    
    cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = np.linspace(vr[0],vr[1],vr[2]))
    fig.subplots_adjust(top=0.98, bottom=0.12, left = 0.08, right=0.98, hspace = -0.2, wspace=0.1)            
    ax = fig.add_subplot(gs[-1,-1])
    pos = ax.get_position()
    # ax.set_position([0.9*pos.x0+0.1*pos.x1, 0.8*pos.y0+0.2*pos.y1, 0.9*pos.width, pos.height * 0.6])
    ax.set_position([0.9*pos.x0+0.1*pos.x1, 0.8*pos.y0+0.2*pos.y1, 0.6*pos.width, pos.height * 0.6])        
    for nn in range(5):
        if nn == 3:
            ax.plot(np.arange(1855,2016), vart[nn], color = cols[nn], linewidth = 1, label = '('+chr(ord('a')+nn)+')')
        else:
            ax.plot(np.arange(1855,2016), vart[nn], color = cols[nn], linewidth = 2, label = '('+chr(ord('a')+nn)+')')
            
    ax.set_xlim(1850,2015)
    ax.set_xticks(np.arange(1850,2025,50))
    ax.set_ylim(yr[0],yr[1])
    ax.set_yticks(np.linspace(yr[0],yr[1],yr[2]))
    ax.set_title('(f) time series of PCs') 
    ax.legend(ncol=1, loc='center left', bbox_to_anchor=(1.0,0.5), handlelength=1)
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)    
    plt.close()

    

if __name__ == '__main__':
    main(dpi = dpi, nf = nf)
