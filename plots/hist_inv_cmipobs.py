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
import matplotlib.gridspec as gridspec

dpi = None
# dpi = 900
nf = 7

def main(dpi = None, nf = 7):

    figdir = ff.figdir(dpi = dpi)
    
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
    
    # sstgmo = rs.read_sst_gm(1850, 2020, dataname = 'COBESST2', dsrv = 'CLIM', cann = True)
    
    # areao = area0 * (1-ssto.mask.astype(float)[0])
    # sstgmo = lp.lowpass(sstgmo, 10)
    # tmp = sstgmo[5:-5]-np.mean(sstgmo[5:-5])
    # tmp = tmp/np.sqrt(np.sum(tmp*tmp/(np.size(tmp)-1)))
    # ptngmo = np.sum(tmp*ssto[5:-5].T, axis=-1).T/np.sum(tmp*tmp)
    # nrmgmo = np.sqrt(np.sum(ptngmo*ptngmo*areao, axis = (-2,-1))/np.sum(areao, axis=(-2,-1)))
    # ptngmo = (ptngmo.T/nrmgmo.T).T    

    # tmp2 = np.sum((ssto-np.mean(ssto[5:-5], axis=0))*ptngmo*areao, axis=(-2,-1))/np.sum(ptngmo*ptngmo*areao, axis=(-2,-1))/nrmgmo
    # tmp3 = np.r_[tmp2[:5], tmp, tmp2[-5:]]
    # # tmp3 = tmp3 - np.mean(tmp3[1961-1850:2020+1-1850])
    # sstto = nrmgmo*(ptngmo[np.newaxis].T*tmp3).T

    
    sstoa = ssto[1961-1850:2020-1850+1]-np.mean(ssto[1961-1850:2020-1850+1], axis=0)
    sstic = sstoa - (var[1961-1850:2020-1850+1]-np.mean(var[1961-1850:2020-1850+1], axis=0))
    # sstio = sstoa - (sstto[1961-1850:2020-1850+1]-np.mean(sstto[1961-1850:2020-1850+1], axis=0))

    areaic = area0 * (1-var.mask.astype(float)[0]) * (1-ssto.mask.astype(float)[0])
    
    # sstlpo = lp.lowpass(ssto, 10, axis=0)    
    # solver = Eof(sstlpo[5:-5]-np.mean(sstlpo[5:-5], axis=0), weights = wgts)
    # egvo = solver.eigenvalues()        
    # pcno = solver.pcs(pcscaling = 1).T
    # cvno = solver.eofsAsCovariance()[:2]
    # nrmo = np.sqrt(np.sum(cvno*cvno*areao, axis = (-2,-1))/np.sum(areao, axis=(-2,-1)))
    # cvno = (cvno.T/nrmo.T).T

    solver = Eof(sstic, weights = wgts)
    pcnic = solver.pcs(pcscaling = 1).T    
    cvnic = solver.eofsAsCovariance()[:2]
    nrmic = np.sqrt(np.sum(cvnic*cvnic*areaic, axis = (-2,-1))/np.sum(areaic, axis=(-2,-1)))
    cvnic = (cvnic.T/nrmic.T).T    
    vfric = solver.varianceFraction()
    picpw = (2*np.abs(np.fft.fft(pcnic, axis=1)[:,:30])**2)/60/59

    # solver = Eof(sstio, weights = wgts)
    # pcnio = solver.pcs(pcscaling = 1).T
    # cvnio = solver.eofsAsCovariance()[:2]
    # nrmio = np.sqrt(np.sum(cvnio*cvnio*areao, axis = (-2,-1))/np.sum(areao, axis=(-2,-1)))
    # cvnio = (cvnio.T/nrmio.T).T    
    # vfrio = solver.varianceFraction()

    # solver = Eof(lp.lowpass(sstic,10), weights = wgts)
    # pcniclp = solver.pcs(pcscaling = 1).T
    # cvniclp = solver.eofsAsCovariance()[:2]
    # nrmiclp = np.sqrt(np.sum(cvniclp*cvniclp*areaic, axis = (-2,-1))/np.sum(areaic, axis=(-2,-1)))
    # cvniclp = (cvniclp.T/nrmiclp.T).T    
    # vfriclp = solver.varianceFraction()
    
    # solver = Eof(lp.lowpass(sstio,10), weights = wgts)
    # pcniolp = solver.pcs(pcscaling = 1).T
    # cvniolp = solver.eofsAsCovariance()[:2]
    # nrmiolp = np.sqrt(np.sum(cvniolp*cvniolp*areao, axis = (-2,-1))/np.sum(areao, axis=(-2,-1)))
    # cvniolp = (cvniolp.T/nrmiolp.T).T    
    # vfriolp = solver.varianceFraction()
    
    # varf = np.ma.array([cvnic[0], cvnio[0], cvnic[1], cvnio[1]])
    # vart = np.ma.array([pcnic[0], pcnio[0], pcnic[1], pcnio[1]])    
    # nrmf = np.ma.array([nrmic[0], nrmio[0], nrmic[1], nrmio[1]])
    # varf = np.ma.array([cvnic[0], cvnio[0], cvnic[1], cvnio[1], cvniclp[0], cvniolp[0], cvniclp[1], cvniolp[1]])
    # vart = np.ma.array([pcnic[0], pcnio[0], pcnic[1], pcnio[1], pcniclp[0], pcniolp[0], pcniclp[1], pcniolp[1]])    
    # nrmf = np.ma.array([nrmic[0], nrmio[0], nrmic[1], nrmio[1], nrmiclp[0], nrmiolp[0], nrmiclp[1], nrmiolp[1]])

    varf = np.ma.array([cvnic[0], cvnic[1]])
    vart = np.ma.array([pcnic[0], pcnic[1]])    
    nrmf = np.ma.array([nrmic[0], nrmic[1]])
    
    areaf = area0 * (1-varf.mask.astype(float))
    # vart = (np.sum(varf*areaf, axis=(-2,-1))/np.sum(areaf, axis=(-2,-1)) * nrmf * vart.T).T
    # print(np.corrcoef(pcnic[0], pcnio[0])[1,0])
    # print(np.corrcoef(pcnic[1], pcnio[1])[1,0])    
    # print(np.sum(cvnic[0]*cvnio[0]*np.sqrt(areaic*areao))/np.sum(np.sqrt(areaic*areao)))
    # print(np.sum(cvnic[1]*cvnio[1]*np.sqrt(areaic*areao))/np.sum(np.sqrt(areaic*areao)))

    # print(np.corrcoef(pcniclp[0], pcniolp[1])[1,0])
    # print(np.corrcoef(pcniclp[1], pcniolp[0])[1,0])    
    # print(np.sum(cvniclp[0]*cvniolp[1]*np.sqrt(areaic*areao))/np.sum(np.sqrt(areaic*areao)))
    # print(np.sum(cvniclp[1]*cvniolp[0]*np.sqrt(areaic*areao))/np.sum(np.sqrt(areaic*areao)))
    
    
    # label = ["EOF 1 \n multi-model", "EOF 1 \n observed GMSST", "EOF 2 \n multi-model", "EOF 2 \n observed GMSST"]

    label = ["EOF 1", "EOF 2"]
    
    nvs = np.shape(varf)[0]
    vr = [-4, 4, 5]
    ncols = 2
    y0 = 0.04
    dy = 0.02    
    nncols = ncols
    nrows = int(nvs/ncols)
    nnrows = 2*nrows
    projection = mc.projection_type_ctp('PlateCarree', 180, 0)

    plt.rcParams['font.size'] = 10
    plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    fig = plt.figure(figsize=(8,5), constrained_layout=True)    
    gs = gridspec.GridSpec(nnrows, nncols, figure=fig)    
    for nn in range(nvs):
        nr = int(nn/ncols)
        nc = np.mod(nn,ncols)
        if nc == 0:
            cformy = True
        else:
            cformy = False
        
        ax = fig.add_subplot(gs[2*nr+1,nc])                
        ax.plot(np.arange(1961, 2021), vart[nn], color = 'k')
        # ax.text(1961, 2.9, '('+chr(ord('a')+(2*nr+1)*ncols+nc)+')', ha = 'left', va = 'top')
        if np.abs(nrmf[nn]) >= 1.e-1:
            ax.text(1961, 2.9, '('+chr(ord('a')+(2*nr+1)*ncols+nc)+') '+'{:.2f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$", ha = 'left', va = 'top', bbox = dict(facecolor='white', alpha=0.7, pad = 0.2))
        elif np.abs(nrmf[nn]) >= 1.e-2:
            ax.text(1961, 2.9, '('+chr(ord('a')+(2*nr+1)*ncols+nc)+') '+'{:.3f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$", ha = 'left', va = 'top', bbox = dict(facecolor='white', alpha=0.7, pad = 0.2))

        ax.set_xlim(1960, 2020)
        ax.set_xticks(np.arange(1960, 2020+1, 20))
        ax.set_ylim(-3,3)
        ax.set_yticks(np.linspace(-3,3,7))
        ax.tick_params(axis="x", pad=-2)                                    
        ax.tick_params(axis="y", pad=-2)                                    
        if nc > 0:
            ax.tick_params(labelleft=False)                 

        ax = fig.add_subplot(gs[2*nr,nc], projection = projection)
        ax.add_feature(cfeature.LAND, color = 'w')
        ax.coastlines(lw=0.5)
        ax = mc.ax_setgrd(ax, cformx = True, cformy = cformy, lw_ax=0.25, lon_interval=90, lat_interval = 45, xpad = -2, ypad = -2)
        # ax.set_global()
        image = ax.contourf(lon, lat, varf[nn], np.linspace(vr[0], vr[1], (vr[2]-1)*10+1), extend = "both", cmap = cmo.balance, transform = ccrs.PlateCarree())
        # ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')', ha = 'left', va = 'top', transform = ccrs.PlateCarree(), backgroundcolor = 'w')
        ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')', ha = 'left', va = 'top', transform = ccrs.PlateCarree(), bbox = dict(facecolor='white', alpha=0.9, pad = 0.2))        
        # ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')', ha = 'left', va = 'top', transform = ccrs.PlateCarree(), backgroundcolor = 'w')
        # if np.abs(nrmf[nn]) >= 1.e-1:
        #     ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')'+'{:.2f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$", ha = 'left', va = 'top', transform = ccrs.PlateCarree(), backgroundcolor = 'w')            
        # elif np.abs(nrmf[nn]) >= 1.e-2:
        #     ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')'+'{:.3f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$", ha = 'left', va = 'top', transform = ccrs.PlateCarree(), backgroundcolor = 'w')
        
        if nr == 0:
            ax.set_title(label[nn])

    cax = fig.add_axes([0.2,0.52,0.6,0.02])    
    cbar = plt.colorbar(image, cax = cax, orientation = 'horizontal', ticks = np.linspace(vr[0],vr[1],vr[2]))
    fig.subplots_adjust(top=0.98, bottom=0.06, left = 0.08, right=0.95, hspace = 0.3, wspace=0.15)        
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)    

    
    # nvs = np.shape(varf)[0]
    # vr = [-4, 4, 5]
    # # vr = [-2, 2, 5]
    # # vr = [-3, 3, 7]        
    # # ncols = 2
    # # y0 = 0.08
    # # dy = 0.02
    # ncols = 4
    # y0 = 0.04
    # dy = 0.02    
    # # dy = 0.01*3/nrows    
    # nncols = ncols
    # nrows = int(nvs/ncols)
    # # nnrows = 2*nrows+1
    # nnrows = 2*nrows
    # projection = mc.projection_type_ctp('PlateCarree', 180, 0)

    
    # # hratio = 5*np.ones(nnrows); hratio[-1] = 1
    # # gs_kw = dict(height_ratios = hratio) 
    # # wdt = 1/nncols

    # plt.rcParams['font.size'] = 10
    # plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    # plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    # plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    # plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    # plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    # fig = plt.figure(figsize=(8,2.5*nrows+1), constrained_layout=True)    
    # gs = gridspec.GridSpec(nnrows, nncols, figure=fig)    
    # for nn in range(nvs):
    #     nr = int(nn/ncols)
    #     nc = np.mod(nn,ncols)
    #     if nc == 0:
    #         cformy = True
    #     else:
    #         cformy = False
        
    #     ax = fig.add_subplot(gs[2*nr+1,nc])                
    #     ax.plot(np.arange(1961, 2021), vart[nn], color = 'k')
    #     # ax.text(1961, 2.9, '('+chr(ord('a')+(2*nr+1)*ncols+nc)+')', ha = 'left', va = 'top')
    #     if np.abs(nrmf[nn]) >= 1.e-1:
    #         ax.text(1961, 2.9, '('+chr(ord('a')+(2*nr+1)*ncols+nc)+') '+'{:.2f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$", ha = 'left', va = 'top', bbox = dict(facecolor='white', alpha=0.7, pad = 0.2))
    #     elif np.abs(nrmf[nn]) >= 1.e-2:
    #         ax.text(1961, 2.9, '('+chr(ord('a')+(2*nr+1)*ncols+nc)+') '+'{:.3f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$", ha = 'left', va = 'top', bbox = dict(facecolor='white', alpha=0.7, pad = 0.2))

    #     ax.set_xlim(1960, 2020)
    #     ax.set_xticks(np.arange(1960, 2020+1, 20))
    #     ax.set_ylim(-3,3)
    #     ax.set_yticks(np.linspace(-3,3,7))
    #     if nc > 0:
    #         ax.tick_params(labelleft=False)                 

    #     ax = fig.add_subplot(gs[2*nr,nc], projection = projection)
    #     ax.add_feature(cfeature.LAND, color = 'w')
    #     ax.coastlines(lw=0.5)
    #     ax = mc.ax_setgrd(ax, cformx = True, cformy = cformy, lw_ax=0.25, lon_interval=90, lat_interval = 45)
    #     # ax.set_global()
    #     image = ax.contourf(lon, lat, varf[nn], np.linspace(vr[0], vr[1], (vr[2]-1)*10+1), extend = "both", cmap = cmo.balance, transform = ccrs.PlateCarree())
    #     # ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')', ha = 'left', va = 'top', transform = ccrs.PlateCarree(), backgroundcolor = 'w')
    #     ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')', ha = 'left', va = 'top', transform = ccrs.PlateCarree(), bbox = dict(facecolor='white', alpha=0.9, pad = 0.2))        
    #     # ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')', ha = 'left', va = 'top', transform = ccrs.PlateCarree(), backgroundcolor = 'w')
    #     # if np.abs(nrmf[nn]) >= 1.e-1:
    #     #     ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')'+'{:.2f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$", ha = 'left', va = 'top', transform = ccrs.PlateCarree(), backgroundcolor = 'w')            
    #     # elif np.abs(nrmf[nn]) >= 1.e-2:
    #     #     ax.text(5, 85, '('+chr(ord('a')+2*nr*ncols+nc)+')'+'{:.3f}'.format(nrmf[nn])+r"$\!{}^\circ\!\mathrm{C}$", ha = 'left', va = 'top', transform = ccrs.PlateCarree(), backgroundcolor = 'w')
        
    #     # if nr == 0:
    #     #     ax.set_title(label[nn])

    # cax = fig.add_axes([0.2,0.15-0.05*nrows,0.6,0.02])    
    # cbar = plt.colorbar(image, cax = cax, orientation = 'horizontal', ticks = np.linspace(vr[0],vr[1],vr[2]))
    # fig.subplots_adjust(top=0.85+0.05*nrows, bottom=0.14, left = 0.08, right=0.95, hspace = 0.2, wspace=0.3)        
    # # plt.savefig(pngfile)
    # if dpi is None:
    #     plt.savefig(pngfile)
    # else:
    #     plt.savefig(pngfile, dpi = dpi)    


    # fig = plt.figure(figsize=(8,2.5*nrows+1), constrained_layout=True)    
    # gs = gridspec.GridSpec(nnrows, nncols, figure=fig)    
    # for nn in range(nvs):
    #     nr = int(nn/ncols)
    #     nc = np.mod(nn,ncols)
        
    #     ax = fig.add_subplot(gs[2*nr,nc])        
    #     ax.plot(np.arange(1961, 2021), vart[nn], color = 'k')
    #     if nr == 0:
    #         ax.set_title(label[nn])
    #     ax.set_xlim(1960, 2020)
    #     ax.set_xticks(np.arange(1960, 2020+1, 20))
    #     ax.set_ylim(-3,3)
    #     ax.set_yticks(np.linspace(-3,3,7))

    #     ax = fig.add_subplot(gs[2*nr+1,nc], projection = projection)
    #     ax.add_feature(cfeature.LAND, color = 'w')
    #     ax.coastlines(lw=0.5)
    #     ax.set_global()
    #     image = ax.contourf(lon, lat, varf[nn], np.linspace(vr[0], vr[1], (vr[2]-1)*10+1), extend = "both", cmap = cmo.balance, transform = ccrs.PlateCarree())
    # cax = fig.add_axes([0.2,0.15-0.05*nrows,0.6,0.02])    
    # cbar = plt.colorbar(image, cax = cax, orientation = 'horizontal', ticks = np.linspace(vr[0],vr[1],vr[2]))
    # # ax.axis("off")
    # # fig.subplots_adjust(top=0.85+0.05*nrows, bottom=0.08, left = 0.05, right=0.95, hspace = 0.1, wspace=0.3)
    # fig.subplots_adjust(top=0.80+0.05*nrows, bottom=0.08, left = 0.05, right=0.95, hspace = 0.1, wspace=0.3)    
    # plt.savefig(pngfile)
    
    

if __name__ == '__main__':
    main(dpi = dpi, nf = nf)
