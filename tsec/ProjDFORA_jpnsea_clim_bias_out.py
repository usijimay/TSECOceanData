import os
import sys
import subprocess
import numpy as np
import netCDF4
import calendar
from scipy.interpolate import interp1d
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(tsdir+'../obs')
import obs.read_ts_module as rts
sys.path.append(tsdir+'../remap_tools')
import remap_tools.mri_wnp2gr_scalar as w2g
sys.path.append(tsdir+"../machine")
import varsrv
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw
# sys.path.append('/S/data00/G6002/d0112/TSE-C/analy/')
# import mri_gn2gr_scalar_mod as rgd
# sys.path.append('/S/data00/G6002/d0112/anl_esm/anlpy/tsec')


def main(ybgn = 1982, yend = 2016, expdir = 'FORA-Proj/', filemsk = tsdir+'../monitor/jpnsea/msk_jpnsea_glbgnwoa1x1_2d.dat', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):

    ERR = -9.99e33
    for varname in ['thetao', 'so']:

        outputdir = varsrv.datadirname()+'/TSE-C/BIAS/'+expdir
        if os.path.isdir(outputdir) == False:
            os.makedirs(outputdir)    
        
        if varname == 'thetao':
            ofile = outputdir + 'hs_t_bias.'+str(ybgn)+'-'+str(yend)
        else:
            ofile = outputdir + 'hs_s_bias.'+str(ybgn)+'-'+str(yend)

        if os.path.isfile(ofile) == False:
            renew = True        

        ifile = ofile.replace(varsrv.datadirname(), varsrv.datadirname(user = user0))
        if os.path.isfile(ifile) == False:
            ccp0 = False
            clnk = False            

        if renew:
            if os.path.isfile(ofile):
                subprocess.run('rm '+ofile, shell=True)         
            if ccp0:
                subprocess.run('cp '+ifile+' '+ofile, shell=True)
            else:
                if clnk:
                    subprocess.run('ln -sfn '+ifile+' '+ofile, shell=True)
                else:                                    
                    lon, lat, depth, tprj = rts.ReadProjClim(ybgn, yend, varname = varname, dtype = 'grads', cann = False, cmg = True, cptn = True)
                    mskp = 1 - tprj.mask.astype(float)

                    lon0, lat0, depth0, tfor0 = rts.ReadFORAWNP30ClimData(ybgn, yend, varname = varname, cann = False)
                    lon, lat, tfora = w2g.wnp2woa1x1(lon0, lat0, tfor0)
                    tftmp = tfora.data
                    tftmp[tfora.mask] = np.nan
                    
                    tfrmg = interp1d(np.array(depth0), tftmp, axis=1)(np.array(depth))
                    mskf = 1 - np.isnan(tfrmg).astype(float)
                    tfrmg[np.isnan(tfrmg)] = ERR
                    tfrmg = np.ma.masked_array(tfrmg, mask = (tfrmg == ERR))
                    
                    mskjs = np.fromfile(filemsk, '<f').reshape(180,360)
                    mskjs0 = mskjs.copy()
                    # Tsushima
                    mskjs[124,126:129] = 0. 
                    # Souya
                    mskjs[135:137,142] = 0.
                    # Tsugaru
                    mskjs[131,140] = 0.
                    
                    msk = mskf * mskp * mskjs
                    tanom = (tfrmg - tprj).data*msk
                    # tanom[msk == 0.] = ERR
                    # tanom = np.ma.masked_array(tanom, mask = (msk==0), fill_value = ERR)
                    tanom[mskp == 0.] = ERR
                    tanom[(mskp*mskjs==1.)*(mskf==0.)] = ERR
                    # Tsushima
                    tanom[:,:,124,128] = ERR
                    tanom[:,:,123,129] = ERR
                    # Souya
                    tanom[:,:,135:137,142] = ERR
                    # Tsugaru
                    tanom[:,:,131,140] = ERR
                    # Mamiya
                    tanom[:,:,143,141] = ERR
                    tanom = np.ma.masked_array(tanom, mask = (tanom==ERR), fill_value = ERR)                            
                    ncw.write_woa1x1_4d(ofile, 1+np.arange(12), depth, lon, lat, tanom, varname)


# def plot():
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


        
if __name__ == '__main__':
    main()
