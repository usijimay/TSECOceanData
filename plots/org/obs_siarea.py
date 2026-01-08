import os
import sys
import numpy as np
import netCDF4
import pygrib
import tsec.input_file_cmip as ifc
from datetime import datetime
import calendar
sys.path.append("../io_interface")
import io_interface.nc_write as ncw

import matplotlib.pyplot as plt
from matplotlib import cm

dataname = 'COBESIC2'	
varname0 = 'siconc'	
# ybgn = 1950; yend = 2020
ybgn = 1950; yend = 1980
# ybgn = 1950; yend = 2013
# ybgn = 1950; yend = 2017
# ybgn = 1956; yend = 2018
ybgn = 1850; yend = 2020
    
def main():
    global model, lon, lat, var, areacello, siareas, siarean
    global sint, sist    
 
    configulation()

    for year in range(ybgn, yend+1):
        # lon, lat, var = data(ifbase + str(year) + '.nc', varname0)
        lon, lat, var = data_grb2(ifbase + str(year) + '.grb2', varname0)        
        siarean, siareas = calc(lon, lat, var)
        time = np.arange(1,13)
        print(year)
        print(siarean, siareas)        
        if year == ybgn:
            sint = siarean.reshape(1,12)
            sist = siareas.reshape(1,12)
        else:
            sint = np.concatenate([sint, siarean.reshape(1,12)], axis=0)
            sist = np.concatenate([sist, siareas.reshape(1,12)], axis=0)

        ncw.write_1d(ofbasen+ str(year) + '.nc', time, siarean, 'siarean', long_name = 'Sea-Ice Area North')
        ncw.write_1d(ofbases+ str(year) + '.nc', time, siareas, 'siareas', long_name = 'Sea-Ice Area South')        

    plot(ybgn, yend, sint, varname='siarean')                            
    plot(ybgn, yend, sist, varname='siareas')

        
def configulation():
    global ifbase, ofbasen, ofbases
    
    # ifbase = '/nas/personal/usijimay/obs/SeaIce/COBESIC2/netCDF/cobe-sic2.'
    # ofbasen = '/nas/personal/usijimay/obs/SeaIce/COBESIC2/netCDF/siarean.'
    # ofbases = '/nas/personal/usijimay/obs/SeaIce/COBESIC2/netCDF/siareas.'

    # ifbase = '/nas/personal/usijimay/TSE-C/input/PAST/cobe-sic2_1x1_'
    ifbase = '/nas/personal/usijimay/TSE-C/input/PAST_COBESIC/cobe-sic2_1x1_' 
    ofbasen = '/nas/personal/usijimay/obs/SeaIce/COBESIC2/netCDF/siarean_input.'
    ofbases = '/nas/personal/usijimay/obs/SeaIce/COBESIC2/netCDF/siareas_input.'    

    if yend == 2013:
        ifbase = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_pub/netCDF/cobe-sic2.'
        ofbasen = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_pub/netCDF/siarean.'
        ofbases = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_pub/netCDF/siareas.'
    if yend == 2017:
        ifbase = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_pub_Ishii/netCDF/cobe-sic2.'
        ofbasen = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_pub_Ishii/netCDF/siarean.'
        ofbases = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_pub_Ishii/netCDF/siareas.'

    if ybgn == 1956:
        ifbase = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_tsec_Ishii/netCDF/cobe-sic2.'
        ofbasen = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_tsec_Ishii/netCDF/siarean.'
        ofbases = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_tsec_Ishii/netCDF/siareas.'
        
def data(filename, varname):

    nc = netCDF4.Dataset(filename, 'r')
    lon = nc.variables['lon'][:]
    lat = nc.variables['lat'][:]    
    var = nc.variables[varname][:]

    return lon, lat, var

def data_grb2(filename, varname):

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
    
    siarean = np.tensordot(var, areacellon, axes =([1,2], [0,1])) * 1.e-12
    siareas = np.tensordot(var, areacellos, axes =([1,2], [0,1])) * 1.e-12    

    return siarean, siareas


def save_siarea(ofile, var, time, nc_format = 'NETCDF4', tbgn_name = '0000-01', ERR = -9.99e33):
    nc_out = netCDF4.Dataset(ofile, 'w', format= nc_format)
    nc_out.createDimension('time', None) 
    
    time_out = nc_out.createVariable('time', np.dtype('double').char, ('time', ))
    # time_out.long_name = 'time'
    time_out.units = 'days since ' + (tbgn_name) + '-01 00:00:00'
    time_out.axis = 'T'
    # time_out.calendar = 'proleptic_gregorian'

    standard_name = 'sea_ice_area'
    var_unit = '1e6 km2'
    if 'siareas' in ofile:
        varname = 'siareas'
        longname= 'Sea-Ice Area South'
    elif 'siarean' in ofile:
        varname = 'siarean'
        longname= 'Sea-Ice Area North'        

        
    var_out = nc_out.createVariable(varname, np.dtype('float32').char, ('time'), fill_value = ERR)
    var_out.units = var_unit
    var_out.standard_name = standard_name
    var_out.long_name = longname    

    time_out[:] = time
    var_out[:] = var.astype('float32')

    nc_out.close()

def plot(ybgn, yend, var, varname='siareas'):
    
    figdir = 'fig/obs/'
    year = np.arange(ybgn, yend+1)
    month = 1.5 + np.arange(12)

    yearc = str(ybgn) + '-' + str(yend)
    ynbgn = 2001; ynend = 2020    
    yearcn = str(ynbgn) + '-' + str(ynend)        
    
    plt.rcParams['font.size'] = 20    

    # varf = var.reshape(-1)
    # pngfile = figdir + dataname + '_'+varname+'-t_'+yearc+'_monthly.png'
    # plt.figure()
    # ax = plt.subplot(1,1,1)
    # ax.plot(ybgn+np.arange(12*(yend-ybgn+1))/12, varf, color = 'k', linewidth = 4)

    # # ax.set_ylim(0, 3.e1)
    # ax.set_ylim(1.e1, 1.3e1)    
    # ax.set_xlim(ybgn, yend)
    # # ax.set_xticks(1+np.arange(12))
    # # ax.legend()
    # plt.tight_layout()
    # plt.savefig(pngfile)

    varf = np.mean(var, axis=1)
    pngfile = figdir + dataname + '_'+varname+'-t_'+yearc+'_annmean.png'
    print(pngfile)
    plt.figure()
    ax = plt.subplot(1,1,1)
    ax.plot(year, varf, color = 'k', linewidth = 4)

    # ax.set_ylim(0, 3.e1)
    if yend == 1980:
        ax.set_ylim(1.15e1, 1.3e1)
    else:
        ax.set_ylim(1.e1, 1.3e1)        
    ax.set_xlim(ybgn, yend)
    # ax.set_xticks(1+np.arange(12))
    # ax.legend()
    plt.tight_layout()
    plt.savefig(pngfile)
    

    # for mon in range(12):
    #     varf = var[:,mon]
    #     pngfile = figdir + dataname + '_siareas-t_'+yearc+'_'+str(mon+1).zfill(2)+'.png'
    #     plt.figure()
    #     ax = plt.subplot(1,1,1)
    #     ax.plot(year, varf, color = 'k', linewidth = 4)
        
    #     # ax.set_ylim(0, 3.e1)
    #     # ax.set_ylim(1.e1, 1.3e1) 
    #     ax.set_ylim(1.e0, 2.0e1)         
    #     ax.set_xlim(ybgn, yend)
    #     # ax.set_xticks(1+np.arange(12))
    #     # ax.legend()
    #     plt.tight_layout()
    #     plt.savefig(pngfile)

    # # for n in range(4):
    # for n in range(10):        
    #     if int((n-1)/3) == 0:
    #         rmy = 11
    #     elif int((n-1)/3) == 1:
    #         rmy = 15
    #     elif int((n-1)/3) == 2:
    #         rmy = 21
    #     elif int((n-1)/3) == 3:
    #         rmy = 41

    #     if n == 0:
    #         varf0 = var.copy()
    #         pngbase = figdir + dataname + '_siareas-t_'+yearc
    #         ymin, ymax = 1.e1, 1.3e1
    #         yminm, ymaxm = 1.e0, 2.e1
    #     elif np.mod(n-1,3) == 0:
    #         hrmy = int(0.5*(rmy-1))
    #         varf0 = running_mean(var, rmy)
    #         varf0 = np.concatenate([np.tile(varf0[0], (hrmy,1)), varf0, np.tile(varf0[-1], (hrmy,1))], axis=0)
    #         pngbase = figdir + dataname + '_siareas-t_'+str(rmy)+'yrm_'+yearc
    #         ymin, ymax = 1.e1, 1.3e1
    #         yminm, ymaxm = 1.e0, 2.e1
    #     elif np.mod(n-1,3) == 1:
    #         hrmy = int(0.5*(rmy-1))
    #         varf0 = running_mean(var, rmy)
    #         varf0 = np.concatenate([np.tile(varf0[0], (hrmy,1)), varf0, np.tile(varf0[-1], (hrmy,1))], axis=0)
    #         varf0 = varf0/varf0[-1]
    #         pngbase = figdir + dataname + '_siareas-t_'+str(rmy)+'yrm_n'+str(yend-rmy+1)+'-'+str(yend)+'_'+yearc
    #         ymin, ymax = 0.8e0, 1.2e0
    #         yminm, ymaxm = 0.8e0, 1.2e0
    #     elif np.mod(n-1,3) == 2:
    #         hrmy = int(0.5*(rmy-1))
    #         varf0 = running_mean(var, rmy)
    #         varf0 = np.concatenate([np.tile(varf0[0], (hrmy,1)), varf0, np.tile(varf0[-1], (hrmy,1))], axis=0)
    #         varf0 = var - varf0
    #         pngbase = figdir + dataname + '_siareas-t_ex'+str(rmy)+'yrm_'+yearc
    #         ymin, ymax = -3.e0, 3e0
    #         yminm, ymaxm = -3.e0, 3.e0
        


    #     varf = np.mean(varf0, axis=1)        
    #     pngfile = pngbase+'_annmean.png'
    #     plt.figure()
    #     ax = plt.subplot(1,1,1)
    #     ax.plot(year, varf, color = 'k', linewidth = 4)
        
    #     ax.set_ylim(ymin, ymax)    
    #     ax.set_xlim(ybgn, yend)
    #     plt.tight_layout()
    #     plt.savefig(pngfile)
        
    #     for mon in range(12):
    #         if n == 0:
    #             ymin, ymax = 1.e1, 1.3e1
                

    #         varf = varf0[:,mon]
    #         pngfile = pngbase+'_'+str(mon+1).zfill(2)+'.png'
    #         plt.figure()
    #         ax = plt.subplot(1,1,1)
    #         ax.plot(year, varf, color = 'k', linewidth = 4)
    #         ax.set_ylim(yminm, ymaxm)         
    #         ax.set_xlim(ybgn, yend)
    #         plt.tight_layout()
    #         plt.savefig(pngfile)
            

            
    
if __name__ == '__main__':
    main()

