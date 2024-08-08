import os
import sys
import subprocess
import numpy as np
cmdir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(cmdir + "../ANL/filter")
import lowpass as lp
sys.path.append(cmdir + "../eof")
import eof.eofs as eof
import cmip.cmip_data as cd
sys.path.append(cmdir + "../io_interface")
import io_interface.nc_write as ncw
import cmip1x1_em_em as cem


tgt = 'hist'
# tgt = 'ssps'
# tgt = 'ssp585'


if 'hist' in tgt:
    ybgn = 1855; yend = 2025; ycedg = 5
    scenarios = ['ssp245']
    models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
else:
    ybgn = 1995; yend = 2095; ycedg = 5
    if '585' in tgt:
        scenarios = ['ssp585']
        models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
                  'IPSL-CM6A-LR', 'MIROC6', 
                  'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    else:
        scenarios = ['ssp126', 'ssp245']        
        models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
                  'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']

varnames = 'tos'
ctd = False; tdt = 'linear'; ctda = False
clp = True; lpt = 'butter'; order = 1; coy = 10.
cann = False
cout = True


def main(model, varname, scenario, ybgn, yend, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10., cann = False, cout = False, ycedg = 0, esms = [], renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


    ofegv, ofscr, ofptn, ofclm = outputfiles(model, varname, scenario, esms, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, ycedg = ycedg)
    ifegv, ifscr, ifptn, ifclm = outputfiles(model, varname, scenario, esms, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, ycedg = ycedg, user = user0)


    if (os.path.isfile(ofegv)*os.path.isfile(ofscr)*os.path.isfile(ofptn)*os.path.isfile(ofclm)) == False:
        renew = True
        
    if (os.path.isfile(ifegv)*os.path.isfile(ifscr)*os.path.isfile(ifptn)*os.path.isfile(ifclm)) == False:
        ccp0 = False
        clnk = False        
 
    if renew:
        ofiles = [ofegv, ofscr, ofptn, ofclm]
        ifiles  = [ifegv, ifscr, ifptn, ifclm]
        if cout:                    
            for n in range(np.size(ofiles)):
                outputfile = ofiles[n]
                if os.path.isfile(outputfile):
                    subprocess.run('rm '+outputfile, shell=True)

        if ccp0:                    
            if cout:                    
                for n in range(np.size(ofiles)):
                    inputfile  = ifiles[n]
                    outputfile = ofiles[n]                                     
                    subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
            else:
                lon, lat, egvm, pcnm, cvnm, tosMM = ReadFile(ifegv, ifscr, ifptn, ifclm, varname)
                return lon, lat, egvm, pcnm, cvnm, tosMM   
        else:
            if clnk:
                if cout:                
                    for n in range(np.size(ofiles)):
                        inputfile  = ifiles[n]
                        outputfile = ofiles[n]
                        subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
                else:
                    lon, lat, egvm, pcnm, cvnm, tosMM = ReadFile(ifegv, ifscr, ifptn, ifclm, varname)
                    return lon, lat, egvm, pcnm, cvnm, tosMM                               
            else:                                
                ybgnr = np.maximum(ybgn-ycedg, 1850)
                if 'ssp' in scenario:
                    yendr = np.minimum(yend+ycedg, 2100)
                else:
                    yendr = np.minimum(yend+ycedg, 2014)
                esms, lon, lat, tosM = ReadData(varname, model, scenario, ybgnr, yendr, esms = esms)    
                if clp:
                    tosM = lp.lowpass(tosM, coy, filttyp = lpt)

                if ycedg > 0:
                    if ybgn >= 1850 + ycedg:
                        tosM = tosM[ycedg:]
                    if yend <= 2100 - ycedg:
                        tosM = tosM[:-ycedg]      

                egvm, pcnm, cvnm, tosMM = eof.CalcEofMon2D(lon, lat, tosM, cann = cann)

                if cann:
                    time = 1+np.arange(yend-ybgn+1)
                    time0 = np.arange(1)
                else:
                    time = 1+np.arange(12*(yend-ybgn+1))
                    time0 = 1+np.arange(12)

                if cout:        
                    egvm.reshape(-1).astype('<f').tofile(ofegv)
                    pcnm.reshape(-1).astype('<f').tofile(ofscr)
                    ncw.write_woa1x1_3d(ofptn, time, lon, lat,  cvnm.reshape(-1,180,360), varname)       
                    ncw.write_woa1x1_3d(ofclm, time0, lon, lat, tosMM.reshape(-1,180,360), varname)       
                    print(ofegv)
                    print(ofscr)
                    print(ofptn)
                    print(ofclm)
                else:
                    if cann:
                        return lon, lat, egvm[:,0], pcnm[:,0], cvnm[:,0], tosMM[0]
                    else:
                        return lon, lat, egvm, pcnm, cvnm, tosMM
    else:
        if cout == False:
            lon, lat, egvm, pcnm, cvnm, tosMM = ReadFile(ofegv, ofscr, ofptn, ofclm, varname)
            return lon, lat, egvm, pcnm, cvnm, tosMM               


def outputfiles(model, varname, scenario, esms, ybgn, yend, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10., cann = False, ycedg = 0, user = ''):

    sys.path.append(os.path.dirname(os.path.abspath(__file__))+"/../machine")
    import varsrv

    nesm = np.size(esms)
    yearc = str(ybgn) +'-'+ str(yend)

    fnadd = ''
    if ctd:
        fnadd = fnadd+'_'+tdt+'_trend'

    if clp:
        if order == 1:
            oth = 'st_'
        elif order == 2:
            oth = 'nd_'
        elif order == 3:
            oth = 'rd_'
        else:
            oth = 'th_'
        fnadd = fnadd+'_'+str(int(coy))+'ycutoff_'+str(order)+oth+lpt+'_LP'     
        if ycedg > 0.:
            fnadd = fnadd + '_' + str(ycedg) + 'edge'

    if user == '':
        ofdir = varsrv.datadirname()+'/TSE-C/CMIP_trend/'+model+'/'+scenario+'/'
    else:
        ofdir = varsrv.datadirname(user = user)+'/TSE-C/CMIP_trend/'+model+'/'+scenario+'/'
        
        
    if os.path.isdir(ofdir) == False:
        os.makedirs(ofdir)
        
    if cann:
        intname = '_Oann_'
    else:
        intname = '_Omon_'

    nesm = np.size(esms)
    esmout = cd.EsmEMout(esms)

    # ofbase = ofdir + varname + '_eofXX' + fnadd
    ofbase = ofdir + varname + '_eofs' + fnadd
    ofsuff = intname + model + '_' + scenario + '_' + esmout + '_' + str(nesm).zfill(3)+'EM_1x1_'+yearc

    ofegv = ofbase + '_egv' + ofsuff + '.dat'
    ofscr = ofbase + '_scr' + ofsuff + '.dat'
    ofptn = ofbase + '_ptn' + ofsuff + '.nc'
    ofclm = ofdir + varname + fnadd + ofsuff + '_clm.nc'

    return ofegv, ofscr, ofptn, ofclm


def ReadData(varname, model, scenario, ybgn, yend, esms = []):
    
    mdir = cd.modeldir(varname, model, scenario, regrid = True)
    if np.size(esms) == 0:    
        esms = cd.EnsembleMember(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True)    
        # print(esms)
    nesm = np.size(esms)
    esmout = cd.EsmEMout(esms)

    # print(os.path.isdir(mdir+'/001-'+str(nesm).zfill(3)+'EM'), mdir+'/001-'+str(nesm).zfill(3)+'EM')
    # if os.path.isdir(mdir+'/001-'+str(nesm).zfill(3)+'EM') == False:
    if os.path.isdir(mdir+'/'+esmout+'_'+str(nesm).zfill(3)+'EM') == False:
        cem.main(model, scenario, varname, esms = esms)

    if ('ssp' in scenario)*(ybgn < 2015):
        mdir = cd.modeldir(varname, model, 'historical', regrid = True)

        # print(os.path.isdir(mdir+'/001-'+str(nesm).zfill(3)+'EM'), mdir+'/001-'+str(nesm).zfill(3)+'EM')

        # if os.path.isdir(mdir+'/001-'+str(nesm).zfill(3)+'EM') == False:
        if os.path.isdir(mdir+'/'+esmout+'_'+str(nesm).zfill(3)+'EM') == False:
            cem.main(model, 'historical', varname, esms = esms)            
        
    fnameins = cd.datafiles(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM')
    lon, lat, time, tosM = cd.ReadData2d(fnameins, varname, ybgn, yend)
    tosM = tosM.reshape(-1,12,180,360)

    return esms, lon, lat, tosM


def ReadFile(ofegv, ofscr, ofptn, ofclm, varname):    
    import netCDF4
    ncclm = netCDF4.Dataset(ofclm, 'r')
    ncptn = netCDF4.Dataset(ofptn, 'r')
    rlon = ncclm.variables['lon'][:]
    rlat = ncclm.variables['lat'][:]
    
    
    if '_Omon_' in ofptn:
        rclmm = ncclm.variables[varname][:].reshape(12,180,360)
        rcvnm = ncptn.variables[varname][:].reshape(-1,12,180,360)
        nyear = np.shape(rcvnm)[0]
        regvm = np.fromfile(ofegv, '<f').reshape(nyear, 12)
        rpcnm = np.fromfile(ofscr, '<f').reshape(nyear, 12, nyear)
        # rpcnm = np.fromfile(ofscr, '<f').reshape(nyear, 12, -1)        
    else:
        rclmm = ncclm.variables[varname][0]
        rcvnm = ncptn.variables[varname][:]
        nyear = np.shape(rcvnm)[0]
        regvm = np.fromfile(ofegv, '<f').reshape(nyear)
        rpcnm = np.fromfile(ofscr, '<f').reshape(nyear, nyear)
        # rpcnm = np.fromfile(ofscr, '<f').reshape(nyear, -1)        
        
    return rlon, rlat, regvm, rpcnm, rcvnm, rclmm


def MultiModel(models, scenarios, varnames, ybgn, yend, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10., cann = False, cout = False, ycedg = 0, esmsem = [], renew = False, ccp0 = False, clnk = True, user0 = 'usijimay'):
    for model in models:
        esms = esmsem[model]
        for scenario in scenarios:
            for varname in varnames:
                main(model, varname, scenario, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, cout = cout, ycedg = ycedg, esms = esms, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)        
    
    

                

if __name__ == '__main__':
    import esms_user as em    
    for scenario in scenarios:
        for model in models:                    
            print(scenario, varname, model)            
            esms = em.esms_user(scenario, model, 1850, 2100)    
            main(model, varname, scenario, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, cout = cout, ycedg = ycedg, esms = esms)
            
