import os
import sys
import numpy as np
import cmip.cmip_data as cd
cmdir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(cmdir+"../io_interface")
import io_interface.nc_write as ncw



def main(model, scenario, varname, esms = [], nesm = -1, nbgn = 1, ybgn = -9999, yend = -9999):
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
    # configulation(model, scenario, varname, ybgn, yend)    
    if np.size(esms) == 0:
        esms = cd.EnsembleMember(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True)    
        if nesm == -1:
            nesm = np.size(esms)                    
        nesm = np.minimum(nesm, np.size(esms[nbgn-1:]))
    else:
        nesm = np.size(esms)   

    nend = nbgn + nesm - 1
    for n in range(nbgn-1, nend):
        esm = esms[n]
        print(n, esm, nesm)
        fnameins = cd.datafile(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esm, spf = True)
        # lon, lat, depth, time, var = ifc.var_func(fnameins, varname, ybgn, yend, levname = 'depth')    
        lon, lat, time, var = cd.ReadData2d(fnameins, varname, ybgn, yend)

        if n == nbgn-1:
            varM = var/nesm
        else:
            varM = varM + var/nesm
            
    esmout = cd.EsmEMout(esms)

    esm0 = esm
    
    if fnameins[-1][fnameins[-1].find(esm)+len(esm)] != '_':        
        esm0 = fnameins[-1][fnameins[-1].find(esm):]
        esm0 = esm0[:esm0.find('/')]

    outputfile = fnameins[-1][:-16].replace(esm0, esmout+'_'+str(nesm).zfill(3)+'EM') + str(ybgn)+'01-'+str(yend)+'12.nc'
    outputdir = os.path.dirname(outputfile)
    if os.path.isdir(outputdir) == False:
        os.makedirs(outputdir)
    print(outputfile)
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
                main(model, scenario, varname, esms = esms)

            

        



