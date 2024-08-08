import os
import sys
import subprocess
import numpy as np
import netCDF4 
cmdir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(cmdir+".")
import cmip.cmip_data as cd
import esms_user as em
sys.path.append(cmdir+"../machine")
import varsrv


models = ['MIROC6']
# models = ['ACCESS-CM2', 'CanESM5', 'CNRM-CM6-1', 
#                'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
#                'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
# models = ['CESM2']
# scenarios = ['historical']
# scenarios = ['ssp585', 'ssp126', 'ssp245', 'ssp370']
# scenarios = ['piControl']
# scenarios = ['historical', 'ssp126', 'ssp245', 'ssp585']
scenarios = ['ssp245']
varnames = ['tas']

ybgn0 = 1; yend0 = 9999


def main(model, scenario, varname, esms = [], ifdir = '', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):

    if scenario == 'historical':
        ybgn0 = 1850; yend0 = 2014
    elif 'ssp' in scenario:
        ybgn0 = 2015; yend0 = 2100
    elif scenario == 'piControl':
        ybgn0 = 1; yend0 = 9999

    ERR = -9.99e33
    m = 0
    print(model, scenario, varname)
    # configulation()    
    if np.size(esms) == 0:
        esms = em.esms_user(scenario, model, ybgn0, yend0)
    if 'EC-Earth' in model:
        fnamearea = cd.datafile_fx('areacella', 'EC-Earth3-CC', 'piControl')[0]
    else:
        fnamearea = cd.datafile_fx('areacella', model, 'piControl')[0]
    nc = netCDF4.Dataset(fnamearea, 'r')
    area = nc.variables['areacella'][:]
    nesm = np.size(esms)
    
    for n in range(nesm):
        esm = esms[n]
        fnameins = cd.datafile(varname, model, scenario, ybgn = ybgn0, yend = yend0, pforcingdir = esm, spf = True, showcomment=False)
        ybgn = int(fnameins[0][-16:-12])
        yend = int(fnameins[-1][-9:-5])
        outputfile = fnameins[-1][:-16].replace('/Public/CMIPs/CMIP6/', varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/').replace('tas', 'tasga')+ str(ybgn)+'01-'+str(yend)+'12.dat'

        if os.path.isfile(outputfile) == False:
            renew = True

        inputfile = outputfile.replace(cd.datadirbase(regrid = True), cd.datadirbase(regrid = True, user = user0))
        if os.path.isfile(inputfile) == False:
            ccp0 = False
            clnk = False
        
    # outputfile = outputfile.replace(esm, '001-'+str(nesm).zfill(3)+'EM')
    # if os.path.isfile(outputfile) == False:    
    #     renew = True

    # inputfile = inputfile.replace(esm, '001-'+str(nesm).zfill(3)+'EM')        
    # if os.path.isfile(inputfile) == False:        
    #     ccp0 = False
    #     clnk = False
            
    if renew:
        for n in range(nesm):
            esm = esms[n]
            fnameins = cd.datafile(varname, model, scenario, ybgn = ybgn0, yend = yend0, pforcingdir = esm, spf = True, showcomment=False)
            ybgn = int(fnameins[0][-16:-12])
            yend = int(fnameins[-1][-9:-5])
            outputfile = fnameins[-1][:-16].replace('/Public/CMIPs/CMIP6/', varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/').replace('tas', 'tasga')+ str(ybgn)+'01-'+str(yend)+'12.dat'
            outputdir = os.path.dirname(outputfile)
            if os.path.isdir(outputdir) == False:
                os.makedirs(outputdir)
            print(outputfile)            
            inputfile = outputfile.replace(cd.datadirbase(regrid = True), cd.datadirbase(regrid = True, user = user0))
            
            if os.path.isfile(outputfile):
                subprocess.run('rm '+outputfile, shell=True)         
            if ccp0:
                subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
            else:
                if clnk:
                    subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
                else:                                                              
                    lon, lat, time, tas = cd.ReadData2d(fnameins, varname, ybgn, yend)
                    if int(fnameins[0][-12:-10]) != 1:
                        tas = tas[13-int(fnameins[0][-12:-10]):]
                        ybgn = ybgn + 1

                    tasga = np.sum((tas * area), axis=(-2,-1))/np.sum(area)
                    tasga.data.astype('<f').tofile(outputfile)

                    # if n == 0:
                    #     tasgaM = tasga/nesm
                    # else:
                    #     tasgaM = tasgaM + tasga/nesm

        # outputfile = outputfile.replace(esm, '001-'+str(nesm).zfill(3)+'EM')
        # outputdir = os.path.dirname(outputfile)
        # if os.path.isdir(outputdir) == False:
        #     os.makedirs(outputdir)
        # inputfile = outputfile.replace(cd.datadirbase(regrid = True), cd.datadirbase(regrid = True, user = user0))
        # if os.path.isfile(outputfile):
        #     subprocess.run('rm '+outputfile, shell=True)         
        # if ccp0:
        #     subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
        # else:
        #     if clnk:
        #         subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
        #     else:                                                                  
        #         tasgaM.data.astype('<f').tofile(outputfile)
                

def MultiModel(models, scenarios, varnames, esmsem, ifdir = '', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):
    for model in models:
        esms = esmsem[model]
        for scenario in scenarios:
            for varname in varnames:
                main(model, scenario, varname, esms = esms, ifdir = ifdir, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

if __name__ == '__main__':
    # main()
    for model in models:        
        for scenario in scenarios:
            for varname in varnames:            
                # main()
                main(model, scenario, varname)


