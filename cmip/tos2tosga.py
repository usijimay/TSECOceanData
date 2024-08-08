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

models = ['ACCESS-CM2', 'CanESM5', 'CNRM-CM6-1', 
          'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
          'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
scenarios = ['historical', 'ssp126', 'ssp245', 'ssp585']
varnames = ['tos']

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
    if np.size(esms) == 0:
        esms = em.esms_user(scenario, model, ybgn0, yend0)

    # configulation()            
    fnamearea = cd.datafile_fx('areacello', model, 'piControl')[0]        
    nc = netCDF4.Dataset(fnamearea, 'r')
    area = nc.variables['areacello'][:]
    area0 = area.copy()
    nesm = np.size(esms)
    
    for n in range(nesm):
        esm = esms[n]
        fnameins = cd.datafile(varname, model, scenario, ybgn = ybgn0, yend = yend0, regrid = False, pforcingdir = esm, spf = True, dirbase = ifdir)        
        ybgn = int(fnameins[0][-16:-12])
        yend = int(fnameins[-1][-9:-5])

        outputfile = fnameins[-1][:-16].replace('/Public/CMIPs/CMIP6/', varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/').replace('tos', 'tosga')+ str(ybgn)+'01-'+str(yend)+'12.dat'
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
            fnameins = cd.datafile(varname, model, scenario, ybgn = ybgn0, yend = yend0, regrid = False, pforcingdir = esm, spf = True, dirbase = ifdir)        
            ybgn = int(fnameins[0][-16:-12])
            yend = int(fnameins[-1][-9:-5])
            
            outputfile = fnameins[-1][:-16].replace('/Public/CMIPs/CMIP6/', varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/').replace('tos', 'tosga')+ str(ybgn)+'01-'+str(yend)+'12.dat'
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
                    lon, lat, time, tos = cd.ReadData2d(fnameins, varname, ybgn, yend)
        
                    if 'UKESM1' in model:
                        if np.shape(tos)[1:] == (332, 362):
                            tos = tos[:,1:-1,1:-1]
                    if 'CESM2' in model:
                        area = area0.copy()
                        area[tos[0].mask] = 0.            

                    tosga = np.sum((tos * area), axis=(-2,-1))/np.sum(area)
                    tosga.data.astype('<f').tofile(outputfile)

                    # if n == 0:
                    #     tosgaM = tosga/nesm
                    # else:
                    #     tosgaM = tosgaM + tosga/nesm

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
        #         tosgaM.data.astype('<f').tofile(outputfile)


def MultiModel(models, scenarios, varnames, esmsem, ifdir = '', renew = True, ccp0 = False, clnk = False, user0 = 'usijimay'):
    for model in models:
        esms = esmsem[model]
        for scenario in scenarios:
            for varname in varnames:
                main(model, scenario, varname, esms = esms, ifdir = ifdir, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)
                
                
# def configulation():
#     global ifdir, esms, ofbase, ofbasew

#     # ifdir = varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/'
#     ifdir = '/Public/CMIPs/CMIP6/'
#     scdir = ifc.scnr2scnrdir(scenario)
#     TID = ifc.TableID(varname)
#     esms = np.sort(os.listdir(ifdir+scdir+scenario+'/'+TID+'/'+varname+'/'+model)).astype(object)
#     mdir = ifdir+scdir+scenario+'/'+TID+'/'+varname+'/'+model
#     if os.path.isdir(mdir):
#         esms = np.sort(os.listdir(mdir)).astype(object)
#         esma = np.array([], 'object')
#         esmb = np.array([], 'object')
#         esmc = np.array([], 'object')
#         for esm in esms:
#             fnameins = ifc.input_file_cmip(varname, model, scenario, ybgn = ybgn0, yend = yend0, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = True, showcomment=False)
#             if int(np.sort(fnameins)[-1][-9:-5]) < yend0:
#                 continue
#             if int(np.sort(fnameins)[0][-16:-12]) > ybgn0:
#                 continue
#             if ('CanESM5' in model)*('p1f' in esm):
#                 continue
#             if ('CNRM-ESM2-1' in model)*('126' in scenario)*('r4' in esm):
#                 continue
#             if esm[2] == 'i':
#                 if (esm[3:5] == '1p'):
#                     esma = np.append(esma, esm)        
#                 # esma = np.append(esma, esm)        
#             if esm[3] == 'i':
#                 esmb = np.append(esmb, esm)
#             if esm[4] == 'i':
#                 esmc = np.append(esmc, esm)

#     esms = np.r_[esma, esmb, esmc]
    


if __name__ == '__main__':
    # main()
    for model in models:        
        for scenario in scenarios:
            for varname in varnames:            
                # main()
                # main(model, scenario, varname)
                pass

