import os
import sys
import numpy as np
import read_sst_module as rs
import read_ts_module as rts
sys.path.append('../remap_tools')
import mri_wnp2gr_scalar as w2g
sys.path.append("../SHARED_SCRIPT")
import map_cartopy as mc
import cmocean.cm as cmo

ybgn = 2000; yend = 2000
lonmin = 120; lonmax = 160; lonint = 10
latmin = 20; latmax = 60; latint = 10
lonmin = 120; lonmax = 150; lonint = 10
latmin = 20; latmax = 50; latint = 10

lonmin = 125; lonmax = 145; lonint = 5
latmin = 30; latmax = 55; latint = 5

lon, lat, sstcc = rs.read_sst_clim(ybgn, yend, 'COBESST2', dsrv = 'CLIM', cann = True)
lon, lat, sstcj = rs.read_sst_clim(ybgn, yend, 'COBESST2', dsrv = 'JMA', cann = True)
lon, lat, sstmg = rs.read_sst_clim(ybgn, yend, 'MGD-SST', res = 'mon1x1', cann = True)

lon, lat, depth, tpp73  = rts.ReadProjClim(ybgn, yend, version=73, cptn = True, cann = True)
lon, lat, depth, tpp75  = rts.ReadProjClim(ybgn, yend, version=75, cptn = True, cann = True)

lon, lat, depth, top73  = rts.ReadProjClim(ybgn, yend, version=73, cptn = False, cann = True)
lon, lat, depth, top75  = rts.ReadProjClim(ybgn, yend, version=75, cptn = False, cann = True)

lon, lat, depth, tap75  = rts.ReadProjAClim(ybgn, yend, cann = True)
tcp75  = rts.ReadProjClimData('thetao', cann = True)

lon0, lat0, depthf, tfor0 = rts.ReadFORAWNP30ClimData(1982, 2016, varname = 'thetao', cann = True)

lon, lat, tfora = w2g.wnp2woa1x1(lon0, lat0, tfor0)

ibgn = np.argmin(np.abs(lon-lonmin-0.5))
iend = np.argmin(np.abs(lon-lonmax+0.5))+1
jbgn = np.argmin(np.abs(lat-latmin-0.5))
jend = np.argmin(np.abs(lat-latmax+0.5))+1

lonbnd = np.arange(0, 361)
latbnd = np.arange(-90,91)

varf0 = np.ma.array([sstcc, sstcj, sstmg,
                     tpp73[0], tpp75[0], top73[0],
                     top75[0], tap75[0], tcp75[0], tfora[0]])
label0 = np.array(['COBE-SST2 (MRI)', 'COBE-SST2 (JMA)', 'MGD-SST',
                  'ProjD 73 (PT)', 'ProjD 75 (PT)', 'ProjD 73 (LT)', 
                  'ProjD 73 (LT)', 'ProjD 75 (ANM)', 'ProjD 75 (CLM)', 'FORA-WNP30'])

figdir = 'fig/SSTs/'

if os.path.isdir(figdir) == False:
    os.makedirs(figdir)

varf = 1 - varf0.mask.astype(float)
label = label0.copy()   
X, Y = np.meshgrid(lonbnd[ibgn:iend+1], latbnd[jbgn:jend+1])
pngfile = figdir + 'sst_msks'+str(np.shape(varf0)[0])+'_JPN.png'
print(pngfile)
mc.surface_map_mc_ctp(pngfile, X, Y, varf[:,jbgn:jend,ibgn:iend], 5, 2, level = np.linspace(-0.01,1.01,52), vticklabel = np.r_[['Mask'], np.tile(' ', 50), ['Data']].astype(object), cmap = cmo.amp, fsizex = 8, fsizey = 16, xlim = [lonmin, lonmax], ylim = [latmin, latmax], lon_interval = lonint, lat_interval = latint, sngl_cbar = True, cform = True, labels = label, fontsize = 12)

varf = varf0.mask.astype(float)[0] - varf0.mask.astype(float)
pngfile = figdir + 'sst_msks'+str(np.shape(varf0)[0])+'_devCOBEMRI_JPN.png'
print(pngfile)
mc.surface_map_mc_ctp(pngfile, X, Y, varf[:,jbgn:jend,ibgn:iend], 5, 2, level = np.linspace(-1.01,1.01,102), vticklabel = np.r_[['Data (ref)'], np.tile(' ', 100), ['Data (TGT)']].astype(object), cmap = cmo.balance, fsizex = 8, fsizey = 16, xlim = [lonmin, lonmax], ylim = [latmin, latmax], lon_interval = lonint, lat_interval = latint, sngl_cbar = True, cform = True, labels = label, fontsize = 12)


kr = [0, 11, 20, 32, 43, 52]
varf = 1-tfora[kr,jbgn:jend,ibgn:iend].mask.astype(float)
varf = np.ma.array(varf, mask = (varf == 0.))

label = 'depth = ' + depthf[kr].astype(int).astype(str).astype(object) + ' m' 
pngfile = figdir + 't_fora1x1_msks_JPN.png'
mc.surface_map_mc_ctp(pngfile, X, Y, varf, 3, 2, level = np.linspace(-1.01,1.01,102), vticklabel = np.r_[['Data (ref)'], np.tile(' ', 100), ['Data (TGT)']].astype(object), cmap = cmo.amp, fsizex = 8, fsizey = 12, xlim = [lonmin, lonmax], ylim = [latmin, latmax], lon_interval = lonint, lat_interval = latint, sngl_cbar = True, cform = True, labels = label, fontsize = 12)

ifile = '../monitor/jpnsea/msk_jpnsea_glbgnwoa1x1.dat'
mskjpn = np.fromfile(ifile, '<f').reshape(61,180, 360)
kr0 = [0, 13, 28, 40, 51, 58]

varf = 1-tfora[kr,jbgn:jend,ibgn:iend].mask.astype(float) - mskjpn[kr0,jbgn:jend,ibgn:iend]
varf = np.ma.array(varf, mask = (varf == 0.))
pngfile = figdir + 't_fora1x1_msks_devglbgn1x1_JPN.png'
print(pngfile)
mc.surface_map_mc_ctp(pngfile, X, Y, varf, 3, 2, level = np.linspace(-1.01,1.01,102), vticklabel = np.r_[['Data (ref)'], np.tile(' ', 100), ['Data (TGT)']].astype(object), cmap = cmo.balance, fsizex = 8, fsizey = 12, xlim = [lonmin, lonmax], ylim = [latmin, latmax], lon_interval = lonint, lat_interval = latint, sngl_cbar = True, cform = True, labels = label, fontsize = 12)


# sys.path.append("../tsec")
# import tsec.vertical_interpolate as vi
from scipy.interpolate import interp1d
tftmp = tfora.data
tftmp[tfora.mask] = np.nan

# tfrmg = vi.vertical_interpolate(depthf.data, depth0.data, var_trend)
tfrmg = interp1d(depthf.data, tftmp, axis=0)(depth0.data[:-2])
tfrmg = np.ma.masked_array(tfrmg, mask = np.isnan(tfrmg))

varf = 1-tfrmg[kr0,jbgn:jend,ibgn:iend].mask.astype(float) - mskjpn[kr0,jbgn:jend,ibgn:iend]
varf = np.ma.array(varf, mask = (varf == 0.))
label = 'depth = ' + depth0[kr0].astype(int).astype(str).astype(object) + ' m' 
pngfile = figdir + 't_fora1x1_msks_devglbgn1x1_JPN.png'
print(pngfile)
mc.surface_map_mc_ctp(pngfile, X, Y, varf, 3, 2, level = np.linspace(-1.01,1.01,102), vticklabel = np.r_[['Data (ref)'], np.tile(' ', 100), ['Data (TGT)']].astype(object), cmap = cmo.balance, fsizex = 8, fsizey = 12, xlim = [lonmin, lonmax], ylim = [latmin, latmax], lon_interval = lonint, lat_interval = latint, sngl_cbar = True, cform = True, labels = label, fontsize = 12)
