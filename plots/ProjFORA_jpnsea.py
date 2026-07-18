import os
import sys
import subprocess
import numpy as np
import netCDF4
import calendar
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d
pldir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(pldir+'.')
import figconf as ff
sys.path.append(pldir+'../obs')
import obs.read_sst_module as rs    
import obs.read_ts_module as rts
sys.path.append(pldir+'../remap_tools')
import remap_tools.mri_wnp2gr_scalar as w2g
sys.path.append(pldir+"../machine")
import varsrv
sys.path.append(pldir+"../io_interface")
import io_interface.nc_write as ncw
sys.path.append(pldir+"../map")
import map_cartopy as mc
# sys.path.append('/S/data00/G6002/d0112/TSE-C/analy/')
# import mri_gn2gr_scalar_mod as rgd
# sys.path.append('/S/data00/G6002/d0112/anl_esm/anlpy/tsec')
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.ticker as mticker
import matplotlib.path as mpath
import cmocean.cm as cmo

dpi = None
# dpi = 900
nf = 4

ybgn = 1982; yend = 2016
expdir = 'FORA-Proj/'
filemsk = pldir+'../monitor/jpnsea/msk_jpnsea_glbgnwoa1x1_2d.dat'

def main(ybgn = 1982, yend = 2016, expdir = 'FORA-Proj/', filemsk = pldir+'../monitor/jpnsea/msk_jpnsea_glbgnwoa1x1_2d.dat', dpi = None, nf = 3):

    ERR = -9.99e33
    figdir = ff.figdir(dpi = dpi)
    # figdir = 'fig/20250919/'
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)

    # pngfile = figdir+'figA1.png'
    # pngfile = figdir+'fig3.png'
    pngfile = figdir+'fig'+str(nf)+'.png'        
    print(pngfile)

    # inputdir = varsrv.datadirname()+'/TSE-C/BIAS/'+expdir
    # ifile = inputdir + 'hs_t_bias.'+str(ybgn)+'-'+str(yend)        
    # nc = netCDF4.Dataset(ifile, 'r')
    

    lon, lat, depth, tprj = rts.ReadProjClim(ybgn, yend, varname = 'thetao', dtype = 'nc', cann = False, cmg = False, cptn = False)
    mskp = 1 - tprj.mask.astype(float)[:,0]

    lon0, lat0, depth0, tfor0 = rts.ReadFORAWNP30ClimData(ybgn, yend, varname = 'thetao', cann = False)
    lonf, latf, tfora = w2g.wnp2woa1x1(lon0, lat0, tfor0[:,0])

    mskf = 1 - tfora.mask.astype(float)[:]
                    
    mskjs = np.fromfile(filemsk, '<f').reshape(180,360)
    mskjs0 = mskjs.copy()
    # Tsushima
    mskjs[124,126:129] = 0.
    # mskjs[123,129] = 0.     
    # Souya
    mskjs[135:137,142] = 0.
    # Tsugaru
    mskjs[131,140] = 0.
    # # Mamiya
    # mskjs[143,141] = 0.

    msk = mskf * mskp * mskjs
    tanom = (tfora - tprj[:,0]).data*msk    
    tanom = np.ma.masked_array(tanom, mask = (msk==0), fill_value = ERR)

    lonc, latc, sstc = rs.read_sst_clim(ybgn, yend, dataname = 'COBESST2', dsrv = 'CLIM', cann = False)
    lonm0, latm0, sstm0 = read_mgdsst_clm(ybgn, yend)    
    lonm,  latm,  sstm  = w2g.wnp2woa1x1(lonm0, latm0, sstm0) 

    mskc = 1 - sstc.mask.astype(float)[:]
    msk = mskc * mskp * mskjs    
    tanomc = (sstc - tprj[:,0]).data*msk    
    tanomc = np.ma.masked_array(tanomc, mask = (msk==0), fill_value = ERR)    

    mskm = 1 - sstm.mask.astype(float)[:]
    msk = mskm * mskp * mskjs    
    tanomm = (sstm - tprj[:,0]).data*msk    
    tanomm = np.ma.masked_array(tanomm, mask = (msk==0), fill_value = ERR)    
    

    label = ['(a) COBE-SST2 ', '(b) MGD-SST ', '(c) FORA-WNP30 ']
    vr = [-1.2,1.2, 5]
    ncols = 3
    nrows = 1

    imin = np.argmin(np.abs(lon-120.5))
    imax = np.argmin(np.abs(lon-149.5))+1
    jmin = np.argmin(np.abs(lat-25.5))
    jmax = np.argmin(np.abs(lat-54.5))+1
    varf = [tanomc[1,jmin:jmax,imin:imax], tanomm[1,jmin:jmax,imin:imax], tanom[1,jmin:jmax,imin:imax]]
    lone = 0.5*(lon[imin-1:imax]+lon[imin:imax+1])
    late = 0.5*(lat[jmin-1:jmax]+lat[jmin:jmax+1])    

    projection = mc.projection_type_ctp('PlateCarree', 180, 0)

    plt.rcParams['font.size'] = 10
    plt.rcParams["axes.titlesize"] = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    

    fig = plt.figure(figsize = (8, 3))
    ax = fig.subplots(nrows, ncols, subplot_kw = dict(projection = projection))
    for nn in range(3):        
        if nn == 0:
            cformy = True
        else:
            cformy = False
            
        ax[nn].add_feature(cfeature.LAND, color = 'w')
        ax[nn].coastlines(lw=0.5)
        ax[nn] = mc.ax_setgrd(ax[nn], cformx = True, cformy = cformy, lw_ax=0.25, lon_interval=10, lat_interval=10, xlim = [125, 145], ylim = [32, 52])
        ax0, image0, vtick0, vticklabel0 = mc.imcf_pc(ax[nn], lone, late, varf[nn], vr=vr, cmap = cmo.balance)
        ax[nn] = ax0
        ax[nn].set_title(label[nn])

    plt.tight_layout()
    # cax = fig.add_axes([0.2,0.08,0.6,0.02])
    cax = fig.add_axes([0.2,0.1,0.6,0.02])        
    cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = np.linspace(vr[0],vr[1],vr[2]))
    cax.text(1.04, -4.5, r"[${}^\circ {\rm C}$]", transform=cax.transAxes, ha='left', va = 'bottom')                
    # ax.axis("off")    
    # fig.subplots_adjust(top=0.96, bottom=0.1, left = 0.08, right=0.95, hspace = 0.5, wspace=0.4)
    fig.subplots_adjust(top=0.98, bottom=0.12, left = 0.08, right=0.95, hspace = 0.5, wspace=0.4)    
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)    
    plt.close()

    
# def main():
    
#     sys.path.append("../SHARED_SCRIPT")
#     import map_cartopy as mc
#     import cmocean.cm as cmo
#     import locale
#     locale.setlocale(locale.LC_TIME, 'en_US.UTF-8')

    
#     for varname in ['thetao', 'so']:        
#         lonmin = 125; lonmax = 145; lonint = 5
#         latmin = 30; latmax = 55; latint = 5
        
#         ibgn = np.argmin(np.abs(lon-lonmin-0.5))-1
#         iend = np.argmin(np.abs(lon-lonmax+0.5))+2
#         jbgn = np.argmin(np.abs(lat-latmin-0.5))-1
#         jend = np.argmin(np.abs(lat-latmax+0.5))+2
        
#         lonbnd = np.arange(0,361)
#         latbnd = np.arange(-90,91)
#         X, Y = np.meshgrid(lonbnd, latbnd)
        
#         figdir = 'fig/BIAS/'+expdir+'monthly/'
#         if os.path.isdir(figdir) == False:
#             os.makedirs(figdir)    
            
#         # kr = [0,13, 23, 28, 31, 34]
#         kr = [0, 13, 23, 28, 31, 40, 51]
#         # for varname in ['thetao', 'so']:
#         if varname == 'thetao':
#             vr = [-1, 1, 5]
#         else:
#             vr = [-.2, .2, 5]
            
#         dv = 1.e-3*(vr[1]-vr[0])/vr[2]
#         for kk in range(np.size(kr)):
#             k = kr[kk]
#             varf = tanom[:,k,jbgn:jend,ibgn:iend]
#             varf[varf < vr[0]+dv] = vr[0] + dv
#             varf[varf > vr[1]-dv] = vr[1] - dv
#             dpt = str(int(depth[k])).zfill(4)
#             pngfile = figdir+expdir[:-1]+'_'+varname+'_d'+dpt+'_'+str(ybgn)+'-'+str(yend)+'_monthly_JPN.png'
#             print(pngfile)    
#             mc.surface_map_mc_ctp(pngfile, X[jbgn:jend+1,ibgn:iend+1], Y[jbgn:jend+1,ibgn:iend+1], varf, 4, 3, vr=vr, rt = 5, extend = 'both', cmap = cmo.balance, fsizex=11, fsizey= 12, sngl_cbar=True, labels = calendar.month_abbr[1:], fontsize=12, xlim = [lonmin, lonmax], ylim = [latmin, latmax], lon_interval = lonint, lat_interval = latint)


#     # kr = [0, 13, 28, 31, 40, 51]
#     # ncol = 2
#     kr = np.arange(52).astype(int)
#     ncol = 4
#     nrow = int((np.size(kr)-1)/ncol) + 1
    
#     varf = ((mskf-mskp)*mskjs)[0,kr,jbgn:jend,ibgn:iend]
#     varf = np.ma.array(varf, mask = (varf==0))
#     pngfile = figdir+expdir[:-1]+'_msks_fora_dev_enkf_JPN.png'
#     label = 'depth = ' + depth[kr].astype(int).astype(str).astype(object) + ' m' 
#     print(pngfile)    
#     mc.surface_map_mc_ctp(pngfile, X[jbgn:jend+1,ibgn:iend+1], Y[jbgn:jend+1,ibgn:iend+1], varf, nrow, ncol, level = np.linspace(-1.01,1.01,102), vticklabel = np.r_[['Data (ref)'], np.tile(' ', 100), ['Data (TGT)']].astype(object), cmap = cmo.balance, fsizex = 4*ncol, fsizey = 4*nrow, xlim = [lonmin, lonmax], ylim = [latmin, latmax], lon_interval = lonint, lat_interval = latint, sngl_cbar = True, cform = True, labels = label, fontsize = 12)



#     import pygrib
#     filemskA = varsrv.datadirname()+'/TSE-C/cnst/seanum.grb'
#     grbf = pygrib.open(filemskA)
#     mskA = grbf.message(3).data()[0]



#     varf = np.array([mskp[0,0], mskf[0,0], mskA, mskjs, 
#                      mskp[0,0]-mskA, mskf[0,0]-mskA, 
#                      (mskp[0,0]-mskA)*mskjs, (mskf[0,0]-mskA)*mskjs, 
#                      (mskf[0,0]-mskp[0,0]), (mskf[0,0]-mskp[0,0])*mskjs, 
#                      (mskA-mskjs), (mskA-mskjs)*mskjs])[:,jbgn:jend,ibgn:iend]
#     varf = np.ma.masked_array(varf, mask = (varf == 0))
#     label = ['Enkf', 'FORA', 'Prj', 'JPN Sea',
#              'Enkf - Prj', 'FORA - Prj', 
#              'Enkf - Prj (JPN Sea)', 'FORA - Prj (JPN Sea)', 
#              'FORA - Enkf', 'FORA - Enkf (JPN Sea)', 
#              'Prj - JPN Sea', 'Prj - JPN Sea (JPN Sea)']
    
#     ncol = 4
#     nrow = int((np.size(label)-1)/ncol) + 1
    
#     pngfile = figdir+expdir[:-1]+'_msks_JPN.png'
#     print(pngfile)    
#     mc.surface_map_mc_ctp(pngfile, X[jbgn:jend+1,ibgn:iend+1], Y[jbgn:jend+1,ibgn:iend+1], varf, nrow, ncol, level = np.linspace(-1.01,1.01,102), vticklabel = np.r_[['Data (ref)'], np.tile(' ', 100), ['Data (TGT)']].astype(object), cmap = cmo.balance, fsizex = 4*ncol, fsizey = 4*nrow, xlim = [lonmin, lonmax], ylim = [latmin, latmax], lon_interval = lonint, lat_interval = latint, sngl_cbar = True, cform = True, labels = label, fontsize = 12)


def read_mgdsst_clm(ybgn, yend, fdir = varsrv.datadirname()+'/obs/SST/MGD-SST/near-goos/'):
    import pandas as pd
    
    nlon, nlat = 1440, 720
    lon = np.linspace(0.125, 359.875, nlon)
    lat = np.linspace(89.875, -89.875, nlat)
    lat = lat[::-1]

    if not os.path.isdir(fdir + '/monthly/'):
        os.makedirs(fdir + '/monthly/')
        
    fbase = fdir + '/monthly/mgd_sst_glb_'
    
    for year in range(ybgn, yend+1):
        for mon in range(1,13):
            filename = fbase+str(year)+str(mon).zfill(2)+'.nc'
            if os.path.isfile(filename):
                nc = netCDF4.Dataset(filename, 'r')
                sstd = nc.variables['tos'][0]
            else:
                dbgn=1
                dend=calendar.monthrange(year, mon)[1]        
                for day in range(dbgn, dend+1):
                    print(year, mon, day)
                    fname=fdir+str(year)+'/re_mgd_sst_glb_D'+str(year)+str(mon).zfill(2)+str(day).zfill(2)+'.txt'
                    df = pd.read_fwf(fname, widths=[3]*nlon, skiprows=1, header=None,
                                     na_values=[888, 999], nrows=nlat)
                    sst0 = 0.1*np.array(df)
                    sst0[np.isnan(sst0)] = -9.99e33
                    sst0 = np.ma.masked_array(sst0, mask = (sst0<-9.99e32), fill_value=-9.99e33)
                    
                    sst0 = sst0[::-1]
                
                    if day==dbgn:
                        sstd  = sst0/(dend-dbgn+1)
                    else:
                        sstd += sst0/(dend-dbgn+1)

                ncw.write_woa1x1_3d(filename, np.arange(1), lon, lat, sstd[np.newaxis], 'tos')                 
                        
            if mon == 1:
                sstm = sstd[np.newaxis]
            else:
                sstm = np.ma.vstack((sstm, sstd[np.newaxis]))        
                
        if year == ybgn:
            sstc  = sstm/(yend-ybgn+1)
        else:
            sstc += sstm/(yend-ybgn+1)

    return lon, lat, sstc

        
if __name__ == '__main__':
    main(dpi = dpi, nf = nf)
