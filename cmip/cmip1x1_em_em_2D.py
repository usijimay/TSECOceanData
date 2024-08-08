import os
import sys
import subprocess
import numpy as np
import cmip.cmip_data as cd
cmdir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(cmdir+"../io_interface")
import io_interface.nc_write as ncw



def main(model, scenario, varname, esms = [], nesm = -1, nbgn = 1, ybgn = -9999, yend = -9999, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):
    # global var, varM

    if ybgn == -9999:
        if scenario == 'historical':
            ybgn = 1850
        elif 'ssp' in scenario:
            ybgn = 2015
    if yend == -9999:
        if scenario == 'historical':
            yend = 2014
        elif 'ssp' in scenario:
            yend = 2100            

    print(model, scenario, varname)
    if np.size(esms) == 0:
        esms = cd.EnsembleMember(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True)    
        if nesm == -1:
            nesm = np.size(esms)                    
        nesm = np.minimum(nesm, np.size(esms[nbgn-1:]))
    else:
        nesm = np.size(esms)   

    dirbase0 = cd.datadirbase(regrid = True, crpublic = True)

    nend = nbgn + nesm - 1
    n = nend-1
    esm = esms[n]
    fnameins = cd.datafile(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esm, spf = True, dirbase = dirbase0)    
    esmout = cd.EsmEMout(esms)
    esm0 = esm
    
    if fnameins[-1][fnameins[-1].find(esm)+len(esm)] != '_':        
        esm0 = fnameins[-1][fnameins[-1].find(esm):]
        esm0 = esm0[:esm0.find('/')]

    outputfile = fnameins[-1][:-16].replace(esm0, esmout+'_'+str(nesm).zfill(3)+'EM') + str(ybgn)+'01-'+str(yend)+'12.nc'
    outputfile = outputfile.replace(dirbase0, cd.datadirbase(regrid = True))
    
    outputdir = os.path.dirname(outputfile)
    if os.path.isdir(outputdir) == False:
        os.makedirs(outputdir)
    print(outputfile)

    if os.path.isfile(outputfile) == False:
        renew = True
        
    inputfile = outputfile.replace(cd.datadirbase(regrid = True), cd.datadirbase(regrid = True, user = user0))
    if os.path.isfile(inputfile) == False:
        ccp0 = False
        clnk = False

    if renew:
        if os.path.isfile(outputfile):
            subprocess.run('rm '+outputfile, shell=True)         
        if ccp0:
            subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
        else:
            if clnk:
                subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
            else:                        
                for n in range(nbgn-1, nend):
                    esm = esms[n]
                    print(n, esm, nesm)
                    # fnameins = cd.datafile(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esm, spf = True)
                    fnameins = cd.datafile(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esm, spf = True, dirbase = dirbase0)        
                    lon, lat, time, var = cd.ReadData2d(fnameins, varname, ybgn, yend)
                    
                    if n == nbgn-1:
                        varM = var/nesm
                    else:
                        varM = varM + var/nesm            
                ncw.write_woa1x1_3d(outputfile, time, lon, lat, varM, varname)
    

if __name__ == '__main__':
    import esms_user as em    
    models = ['ACCESS-CM2', 'CanESM5', 'CESM2','CNRM-CM6-1', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    scenarios = ['historical', 'ssp126', 'ssp245', 'ssp585']
    varnames = ['tos', 'siconc']
    for model in models:        
        for scenario in scenarios:
            for varname in varnames:
                esms = em.esms_user(scenario, model, 1850, 2100)    
                # main(model, scenario, varname, esms = esms)

            

        



