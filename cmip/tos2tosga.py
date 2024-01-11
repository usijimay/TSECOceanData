import os
import sys
import numpy as np
import netCDF4 
import subprocess
import calendar
import matplotlib.pyplot as plt
import matplotlib.cm as cm
sys.path.append("../tsec")
import tsec.input_file_cmip as ifc
import tsec.vertical_interpolate as vi
import varsrv
sys.path.append("../io_interface")
import io_interface.nc_write as ncw
from eofs.standard import Eof

# model_names = ['MIROC6']
# model_names = ['ACCESS-CM2', 'CanESM5', 'CNRM-CM6-1', 
#                'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
#                'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
model_names = ['UKESM1-0-LL']
model_names = ['CESM2']
# scenarios = ['historical']
# scenarios = ['ssp585', 'ssp126', 'ssp245', 'ssp370']
# scenarios = ['piControl']
# scenarios = ['historical', 'ssp126', 'ssp245', 'ssp585']
scenarios = ['ssp126', 'ssp245', 'ssp585']
# scenarios = ['ssp126']
varnames = ['tos']

#ybgn0 = 1; yend0 = 9999

# def main(model_name, scenario, varname, ybgn0 = 1, yend0 = 9999):
def main(model_name, scenario, varname):
    global ybgn0, yend0
    global lon, lat, depth
    global tos, tosga
    # global scenario
    
    if scenario == 'historical':
        ybgn0 = 1850; yend0 = 2014
    elif 'ssp' in scenario:
        ybgn0 = 2015; yend0 = 2100
    elif scenario == 'piControl':
        ybgn0 = 1; yend0 = 9999

    ERR = -9.99e33
    m = 0
    print(model_name, scenario, varname)
    configulation()
    
    fnamearea = ifc.input_file_cmip_fx('areacello', model_name, 'piControl')[0]
    nc = netCDF4.Dataset(fnamearea, 'r')
    area = nc.variables['areacello'][:]
    area0 = area.copy()
    nesm = np.size(esms)
    for n in range(nesm):
        esm = esms[n]
        fnameins = ifc.input_file_cmip(varname, model_name, scenario, ybgn = ybgn0, yend = yend0, dirbase = ifdir, pforcingdir = esm, spf = True, showcomment=False)
    
        ybgn = int(fnameins[0][-16:-12])
        yend = int(fnameins[-1][-9:-5])

        # lon, lat, depth, time, var = ifc.var_func(fnameins, varname, ybgn, yend, levname = 'depth')    
        lon, lat, time, tos = ifc.var_func_2D(fnameins, varname, ybgn, yend)

        if 'UKESM1' in model_name:
            if np.shape(tos)[1:] == (332, 362):
                tos = tos[:,1:-1,1:-1]
        if 'CESM2' in model_name:
            area = area0.copy()
            area[tos[0].mask] = 0.            

        tosga = np.sum((tos * area), axis=(-2,-1))/np.sum(area)

        outputfile = fnameins[-1][:-16].replace('/Public/CMIPs/CMIP6/', varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/').replace('tos', 'tosga')+ str(ybgn)+'01-'+str(yend)+'12.dat'
        outputdir = os.path.dirname(outputfile)
        if os.path.isdir(outputdir) == False:
            os.makedirs(outputdir)
        tosga.data.astype('<f').tofile(outputfile)

        print(n, esm, np.mean(tosga[:20*12]), np.mean(tosga[-20*12:]), np.mean(tosga[-20*12:])-np.mean(tosga[:20*12]))

        if n == 0:
            tosgaM = tosga/nesm
        else:
            tosgaM = tosgaM + tosga/nesm

    print(np.mean(tosgaM[20*12:]), np.mean(tosgaM[-20*12:]), np.mean(tosgaM[-20*12:])-np.mean(tosgaM[:20*12]))
    outputfile = outputfile.replace(esm, '001-'+str(nesm).zfill(3)+'EM')
    outputdir = os.path.dirname(outputfile)
    if os.path.isdir(outputdir) == False:
        os.makedirs(outputdir)
    tosga.data.astype('<f').tofile(outputfile)


        # outputfile = fnameins[-1][:-16].replace('/Public/CMIPs/CMIP6/', varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/').replace('tos', 'tosga')+ str(ybgn)+'01-'+str(yend)+'12.nc'
        # outputdir = os.path.dirname(outputfile)
        # if os.path.isdir(outputdir) == False:
        #     os.makedirs(outputdir)
        # ncw.write_1d(outputfile, time, tosga, 'tosga')        
    
def configulation():
    global ifdir, esms, ofbase, ofbasew

    # ifdir = varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/'
    ifdir = '/Public/CMIPs/CMIP6/'
    scdir = ifc.scnr2scnrdir(scenario)
    TID = ifc.TableID(varname)
    esms = np.sort(os.listdir(ifdir+scdir+scenario+'/'+TID+'/'+varname+'/'+model_name)).astype(object)
    mdir = ifdir+scdir+scenario+'/'+TID+'/'+varname+'/'+model_name
    if os.path.isdir(mdir):
        esms = np.sort(os.listdir(mdir)).astype(object)
        esma = np.array([], 'object')
        esmb = np.array([], 'object')
        esmc = np.array([], 'object')
        for esm in esms:
            fnameins = ifc.input_file_cmip(varname, model_name, scenario, ybgn = ybgn0, yend = yend0, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = True, showcomment=False)
            if int(np.sort(fnameins)[-1][-9:-5]) < yend0:
                continue
            if int(np.sort(fnameins)[0][-16:-12]) > ybgn0:
                continue
            if ('CanESM5' in model_name)*('p1f' in esm):
                continue
            if ('CNRM-ESM2-1' in model_name)*('126' in scenario)*('r4' in esm):
                continue
            if esm[2] == 'i':
                if (esm[3:5] == '1p'):
                    esma = np.append(esma, esm)        
                # esma = np.append(esma, esm)        
            if esm[3] == 'i':
                esmb = np.append(esmb, esm)
            if esm[4] == 'i':
                esmc = np.append(esmc, esm)

    esms = np.r_[esma, esmb, esmc]
    


if __name__ == '__main__':
    # main()
    for model_name in model_names:        
        for scenario in scenarios:
            for varname in varnames:            
                # main()
                main(model_name, scenario, varname)

