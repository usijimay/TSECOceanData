import os
import sys
import subprocess
import numpy as np
import netCDF4 
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/'
import tsec.vfillf90 as vf
import tsec.read_msks as rm
import tsec.clmboostf90 as cb
import tsec.grboutf90 as go
import sic_retreats as sr
import trndeof2trndclm_ssp as e2cs
sys.path.append(tsdir+"../obs")
import obs.read_sst_module as rs
import obs.read_ts_module as rts
sys.path.append(tsdir+"../cmip")
import cmip.cmip_data as cd
import cmip.configulations as cc
# import var2d_eof_em_em_out as vout
import siareascl as sias
import esms_user as em    
sys.path.append(tsdir+"../machine")
import varsrv
sys.path.append(tsdir + "../ANL/filter")
import lowpass as lp
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw

# scenario = 'ssp126'
# scenario = 'ssp245'
scenario = 'ssp585'

if '585' in scenario:
    models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    # models = []
    modelscls = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
                 'IPSL-CM6A-LR', 'MIROC6', 
                 'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']     
    cscl = True
    cem = True
    nesmem0 = 101
else:
    models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
              'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
    modelscls = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
                 'MPI-ESM1-2-LR', 'MRI-ESM2-0']        
    # models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
    #           'MPI-ESM1-2-LR', 'MRI-ESM2-0']
    # modelscls = []        
    # models = ['MIROC6']
    # modelscls = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
    #              'MPI-ESM1-2-LR', 'MRI-ESM2-0']    
    cscl = False
    cem = False
    nesmem0 = 0
    

esmsem = em.EsmsUserMultiModel()  # Ensemble member lists of each model
clp = True; lpt = 'butter'; order=1; coy = 10.
fbias0 = '/data16/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016'
# fbias0 = '/data38/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016'


# ybgn = 2021; yend = 2100; ybgnp = 1995; yendp = 2095; ycedgp = 5; ybgnr = 1961; yendr = 2020; ybgnr2 = 1995; yendr2 = 2014
ybgn = 2021; yend = 2100; ybgnp = 1995; yendp = 2095; ycedgp = 5; ybgnr = 1961; yendr = 2020; ybgnr2 = 2005; yendr2 = 2014
fnameice = ''; fnameirs = ''
def MultiModel(models, scenario, esmsem, ybgn, yend, ybgnp, yendp, ybgnr, yendr, ycedgp = 5, ybgnr2 = 1995, yendr2 = 2014, cbias = True, fbias0 = '/data16/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fnameice = '', fnameirs = '', sstmin = -1.85, clp = True, lpt = 'butter', order=1, coy = 10., cscl = False, modelscls = [], mrcmod = True, nesmem0 = 0, cem = True, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):

    if cscl:
        MultiModelScl(models, scenario, esmsem, ybgn, yend, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, ybgnr2 = ybgnr2, yendr2 = yendr2, cbias = cbias, fbias0 = fbias0, fnameice = fnameice, fnameirs = fnameirs, sstmin = sstmin, clp = clp, lpt = lpt, order=order, coy = coy, cscl = cscl, modelscls = modelscls, nesmem0 = nesmem0, cem = cem, mrcmod = mrcmod, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)    
    else:            
        for model in models:
            fbtrn0 = e2cs.outputbase(model, scenario, esmsem[model], 'thetao', ybgnp, yendp, ybgnr2, yendr2, ycedgp = ycedgp, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy).replace('thetao', 'varname')
            ssp_tssi_clm_cbst(model, scenario, esmsem[model], ybgn, yend, ybgnr, yendr, ybgnr2 = ybgnr2, yendr2 = yendr2, cbias = cbias, fbias0 = fbias0, fbtrn0 = fbtrn0, fnameice = fnameice, fnameirs = fnameirs, clp = clp, lpt = lpt, order=order, coy = coy, esmsem = esmsem, mrcmod = mrcmod, modelscls = modelscls, cscl = cscl, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)


def MultiModelScl(models, scenario, esmsem, ybgn, yend, ybgnp, yendp, ybgnr, yendr, ycedgp = 5, ybgnr2 = 1995, yendr2 = 2014, cbias = True, fbias0 = '/data16/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fnameice = '', fnameirs = '', sstmin = -1.85, clp = True, lpt = 'butter', order=1, coy = 10., cscl = True, mrcmod = True, modelscls = [], nesmem0 = 0, cem = True, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


    renew0 = renew
    ccp00 = ccp0
    clnk0 = clnk

    nms = np.size(models)
    if cem:
        nms = nms + 1
        # nesmem = 0
        nesmem = nesmem0

        
    for nm in range(nms):
        for year in range(ybgn, yend+1):
            if nm == np.size(models):
                if np.size(modelscls) == 0:
                    modelscls = models.copy()
                if nesmem0 != 0:
                    nesmem = nesmem0
                ofclm = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
            else:
                model = models[nm]
                esms = esmsem[model]                        
                ofclm = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                ifclm = ofclm.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
                if nesmem0 == 0:
                    nesmem += np.size(esms)

                
            if os.path.isfile(ofclm) == False:
                renew0 = True
            if os.path.isfile(ifclm) == False:
                ccp00 = False
                clnk0 = False                            
                
            ofcef = ofclm.replace('siconc', 'siconcn_cef')
            ifcef = ifclm.replace('siconc', 'siconcn_cef')            
            
            if os.path.isfile(ofcef) == False:
                renew0 = True
            if os.path.isfile(ifcef) == False:
                ccp00 = False
                clnk0 = False                            

    if renew0:
        if ccp00 or clnk0:
            for nm in range(nms):
                for year in range(ybgn, yend+1):
                    if nm == np.size(models):
                        if np.size(modelscls) == 0:
                            modelscls = models.copy()                
                        ofclm = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                    else:
                        model = models[nm]
                        esms = esmsem[model]                        
                        ofclm = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                    ifclm = ofclm.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
                
                    ofcef = ofclm.replace('siconc', 'siconcn_cef')
                    ifcef = ifclm.replace('siconc', 'siconcn_cef')                
                    if os.path.isfile(ofclm):
                        subprocess.run('rm '+ofclm, shell=True)
                    if os.path.isfile(ofcef):
                        subprocess.run('rm '+ofcef, shell=True)
                    if ccp00:
                        subprocess.run('cp '+ifclm+' '+ofclm, shell=True)
                        subprocess.run('cp '+ifcef+' '+ofcef, shell=True)
                    else:
                        subprocess.run('ln -sfn '+ifclm+' '+ofclm, shell=True)
                        subprocess.run('ln -sfn '+ifcef+' '+ofcef, shell=True)
        else:                
            lon, lat, depth, tc = rts.ReadProjClim(ybgnr, yendr, varname = 'thetao', version=73, cptn = True, cmg = True, cout = True)
            lon, lat, depth, sc = rts.ReadProjClim(ybgnr, yendr, varname = 'so', version=73, cptn = True, cmg = True, cout = True)
            sstc = tc[:,0]
            sssc = sc[:,0]
            if cbias:
                msk = rm.read_mskB()[0] 
                ftbias = fbias0.replace('@v@', 't')
                nc = netCDF4.Dataset(ftbias, 'r')
                tb = nc.variables['thetao'][:]
                sstb = tb[:,0]
                sstb = vf.vfill(sstb, lon, lat, msk)  
                fsbias = fbias0.replace('@v@', 's')    
                nc = netCDF4.Dataset(fsbias, 'r')
                sb = nc.variables['so'][:]
                sssb = sb[:,0]
                sssb = vf.vfill(sssb, lon, lat, msk)  
                
                sstcbst = cb.clmbst3d(sstc+sstb) 
                ssscbst = cb.clmbst3d(sssc+sssb) 
            else:
                sstcbst = cb.clmbst3d(sstc) 
                ssscbst = cb.clmbst3d(sssc) 
                
            dtc = sstcbst-sstc
            dsc = ssscbst-sssc

            msk = rm.read_mskB()[0]
            if cscl or mrcmod:
                if np.size(modelscls) == 0:
                    modelscls = models.copy()
                sisclsmm, sisclnmm = sias.MultiModelMean(modelscls, scenario, esmsem, ybgn, yend, ybgnr2, yendr2, varname = 'siconc', clp = clp, lpt = lpt, order=order, coy = coy)        
                if mrcmod*('MIROC6' in modelscls):
                    modelsclmrcmods = modelscls.copy()
                    modelsclmrcmods.remove('MIROC6')                  
                    sisclsmm, dummy = sias.MultiModelMean(modelscls, scenario, esmsem, ybgn, yend, ybgnr2, yendr2, varname = 'siconc', clp = clp, lpt = lpt, order=order, coy = coy)       

            lon, lat, sstr = rs.read_COBESST2_clim(ybgnr2, yendr2, cmg = True)
            # sstr = vf.vfill(sstr, lon, lat, msk)  
            lon, lat, sicr = rs.read_COBESST2_clim(ybgnr2, yendr2, filename = fnameice, varname = 'siconc', cmg = True)    
            # sicr = vf.vfill(sicr, lon, lat, msk)  
            area = msk * np.cos(np.deg2rad(np.array(lat)))[:,np.newaxis]
            siarsr = np.sum(sicr.T[:,:90].data.T * area[:90], axis=(-2,-1))
            siarnr = np.sum(sicr.T[:,90:].data.T * area[90:], axis=(-2,-1))
            
            for nm in range(nms):
                if nm == np.size(models):            
                    fbtrn0 = e2cs.outputbaseEM(modelscls, scenario, nesmem, 'thetao', ybgnp, yendp, ybgnr2, yendr2, ycedgp = ycedgp, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy).replace('thetao', 'varname')
                    sisclsm = sisclsmm.copy()
                    sisclnm = sisclnmm.copy()            
                else:
                    model = models[nm]            
                    esms = esmsem[model]        
                    fbtrn0 = e2cs.outputbase(model, scenario, esms, 'thetao', ybgnp, yendp, ybgnr2, yendr2, ycedgp = ycedgp, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy).replace('thetao', 'varname')
            
                    if cscl:
                        sisclsm = sisclsmm.copy()
                        sisclnm = sisclnmm.copy()
                    else:
                        sisclsm, sisclnm = sias.siscales(model, scenario, ybgn, yend, ybgnr2, yendr2, varname = 'siconc', esms = esms, clp = clp, lpt = lpt, order=order, coy = coy)       
                        if mrcmod*(model == 'MIROC6'):
                            sisclsm = sisclsmm.copy()                


    
                a1 = -0.5*np.ones(12); a0 = -2.0*np.ones(12)
                c1 = -1.85-a1; c0 = -0.5*np.ones(12)            
                for m in range(12):
                    a00, c00 = np.polyfit(sicr[m,90:][0.<sicr[m,90:]]**2, sstr[m,90:][0<sicr[m,90:]], 1)
                    a1[m] = a00
                    a0[m] = a00
                    c1[m] = c00
                    c0[m] = c00
                    
                # a1, a0, c1, c0 = opt_ac(sstr[:,90:], area[90:], siarnr, a10 = a1, a00 = a0, c10 = c1, c00 = c0)
                # sic = sst2sic(sstr[:,90:], a1, a0, c1, c0, a1+c1)                
            
                # a1 = -0.5*np.ones(12); a0 = -2.0*np.ones(12)
                # c1 = -1.85-a1; c0 = -0.5*np.ones(12)
                for year in range(ybgn, yend+1):
                    if nm == np.size(models):                        
                        ofclm = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                    else:
                        ofclm = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)

                    ifclm = ofclm.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))                        
                    ofcef = ofclm.replace('siconc', 'siconcn_cef')
                    ifcef = ifclm.replace('siconc', 'siconcn_cef')

                    if renew or (os.path.isfile(ofclm) == False) or (os.path.isfile(ofcef) == False):
                        if os.path.isfile(ofclm):
                            subprocess.run('rm '+ofclm, shell=True)
                        if os.path.isfile(ofcef):
                            subprocess.run('rm '+ofcef, shell=True)
                        if os.path.isfile(ifclm) * os.path.isfile(ifcef) * ccp0:
                            subprocess.run('cp '+ifclm+' '+ofclm, shell=True)
                            subprocess.run('cp '+ifcef+' '+ofcef, shell=True)
                        else:
                            if os.path.isfile(ifclm) * os.path.isfile(ifcef) * clnk:
                                subprocess.run('ln -sfn '+ifclm+' '+ofclm, shell=True)
                                subprocess.run('ln -sfn '+ifcef+' '+ofcef, shell=True)          
                            else:                                                
                                tt = ReadDataHst(fbtrn0.replace('varname', 'thetao'), 'thetao', year)
                                st = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', year)
                                sst = tt[:,0] + dtc
                                sss = st[:,0] + dsc
                                # if nm == np.size(models):                                    
                                #     print(scenario, 'MMM', year)
                                # else:
                                #     print(scenario, model, year)
                                    
                                a1, a0, c1, c0 = opt_ac(sst[:,90:], area[90:], siarnr*np.minimum(sisclnm[year-ybgn], 1), a10 = a1, a00 = a0, c10 = c1, c00 = c0, csss = True, sss = sss[:,90:])
                                sicn = sst2sic(sst[:,90:], a1, a0, c1, c0, a1+c1)
                                for m in range(12):            
                                    if sisclsm[year-ybgn,m] > 1.e-2:
                                        lon, lat, sics = sr.read_retreat_1000(int(1.e3*np.minimum(sisclsm[year-ybgn,m],1)), ybgn = ybgnr2, yend = yendr2, cmg = True)
                                    else:
                                        lon, lat, sics = sr.read_retreat_1000(10, ybgn = ybgnr2, yend = yendr2, cmg = True)
                                        sics = sisclsm[year-ybgn,m]/1.e-2*sics                    
                            
                                    if m == 0:
                                        sic = sics[m:m+1]
                                    else:
                                        sic = np.ma.vstack((sic, sics[m:m+1]))
        
                                sic[:,90:] = sicn                    
                                print(ofclm)
                                ncw.write_woa1x1_3d(ofclm, 1.+np.arange(12), lon, lat, sic, 'siconc')
                                print(ofcef)
                                np.array([a1, a0, c1, c0]).reshape(-1).astype('<f').tofile(ofcef)


def MultiModelWL(models, scenario, esmsem, ybgn, yend, ybgnp, yendp, ybgnr, yendr, ycedgp = 5, ybgnr2 = 1995, yendr2 = 2014, cbias = True, fbias0 = '/data16/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fnameice = '', fnameirs = '', sstmin = -1.85, clp = True, lpt = 'butter', order=1, coy = 10., cscl = True, mrcmod = True, modelscls = [], nesmem0 = 0, cem = True, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


    renew0 = renew
    ccp00 = ccp0
    clnk0 = clnk

    nms = np.size(models)
    if cem:
        nms = nms + 1
        # nesmem = 0
        nesmem = nesmem0

        
    for nm in range(nms):
        if nm == np.size(models):
            if np.size(modelscls) == 0:
                modelscls = models.copy()
            if nesmem0 != 0:
                nesmem = nesmem0
            ofclm = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = False) + str(ybgn) + '-' + str(yend) 
        else:
            model = models[nm]
            esms = esmsem[model]                        
            ofclm = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = False) + str(ybgn) + '-' + str(yend) 
            ifclm = ofclm.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
            if nesmem0 == 0:
                nesmem += np.size(esms)

                
        if os.path.isfile(ofclm) == False:
            renew0 = True
        if os.path.isfile(ifclm) == False:
            ccp00 = False
            clnk0 = False                            
                
        ofcef = ofclm.replace('siconc', 'siconcn_cef')
        ifcef = ifclm.replace('siconc', 'siconcn_cef')            
        
        if os.path.isfile(ofcef) == False:
            renew0 = True
        if os.path.isfile(ifcef) == False:
            ccp00 = False
            clnk0 = False                            

    if renew0:
        if ccp00 or clnk0:
            for nm in range(nms):
                # for year in range(ybgn, yend+1):
                if nm == np.size(models):
                    if np.size(modelscls) == 0:
                        modelscls = models.copy()
                    ofclm = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = False) + str(ybgn) + '-' + str(yend)                             
                else:
                    model = models[nm]
                    esms = esmsem[model]                        
                    ofclm = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = False) + str(ybgn) + '-' + str(yend)                         
                ifclm = ofclm.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))
                
                ofcef = ofclm.replace('siconc', 'siconcn_cef')
                ifcef = ifclm.replace('siconc', 'siconcn_cef')                
                if os.path.isfile(ofclm):
                    subprocess.run('rm '+ofclm, shell=True)
                if os.path.isfile(ofcef):
                    subprocess.run('rm '+ofcef, shell=True)
                if ccp00:
                    subprocess.run('cp '+ifclm+' '+ofclm, shell=True)
                    subprocess.run('cp '+ifcef+' '+ofcef, shell=True)
                else:
                    subprocess.run('ln -sfn '+ifclm+' '+ofclm, shell=True)
                    subprocess.run('ln -sfn '+ifcef+' '+ofcef, shell=True)
        else:                
            lon, lat, depth, tc = rts.ReadProjClim(ybgnr, yendr, varname = 'thetao', version=73, cptn = True, cmg = True, cout = True)
            lon, lat, depth, sc = rts.ReadProjClim(ybgnr, yendr, varname = 'so', version=73, cptn = True, cmg = True, cout = True)
            sstc = tc[:,0]
            sssc = sc[:,0]
            if cbias:
                msk = rm.read_mskB()[0] 
                ftbias = fbias0.replace('@v@', 't')
                nc = netCDF4.Dataset(ftbias, 'r')
                tb = nc.variables['thetao'][:]
                sstb = tb[:,0]
                sstb = vf.vfill(sstb, lon, lat, msk)  
                fsbias = fbias0.replace('@v@', 's')    
                nc = netCDF4.Dataset(fsbias, 'r')
                sb = nc.variables['so'][:]
                sssb = sb[:,0]
                sssb = vf.vfill(sssb, lon, lat, msk)  
                
                sstcbst = cb.clmbst3d(sstc+sstb) 
                ssscbst = cb.clmbst3d(sssc+sssb) 
            else:
                sstcbst = cb.clmbst3d(sstc) 
                ssscbst = cb.clmbst3d(sssc) 
                
            dtc = sstcbst-sstc
            dsc = ssscbst-sssc

            msk = rm.read_mskB()[0]
            if cscl or mrcmod:
                if np.size(modelscls) == 0:
                    modelscls = models.copy()
                sisclsmm, sisclnmm = sias.MultiModelMean(modelscls, scenario, esmsem, ybgn, yend, ybgnr2, yendr2, varname = 'siconc', clp = False)
                if mrcmod*('MIROC6' in modelscls):
                    modelsclmrcmods = modelscls.copy()
                    modelsclmrcmods.remove('MIROC6')                  
                    sisclsmm, dummy = sias.MultiModelMean(modelscls, scenario, esmsem, ybgn, yend, ybgnr2, yendr2, varname = 'siconc', clp = False)

            lon, lat, sstr = rs.read_COBESST2_clim(ybgnr2, yendr2, cmg = True)
            # sstr = vf.vfill(sstr, lon, lat, msk)  
            lon, lat, sicr = rs.read_COBESST2_clim(ybgnr2, yendr2, filename = fnameice, varname = 'siconc', cmg = True)    
            # sicr = vf.vfill(sicr, lon, lat, msk)  
            area = msk * np.cos(np.deg2rad(np.array(lat)))[:,np.newaxis]
            siarsr = np.sum(sicr.T[:,:90].data.T * area[:90], axis=(-2,-1))
            siarnr = np.sum(sicr.T[:,90:].data.T * area[90:], axis=(-2,-1))
            
            for nm in range(nms):
                if nm == np.size(models):            
                    fbtrn0 = e2cs.outputbaseEM(modelscls, scenario, nesmem, 'thetao', ybgnp, yendp, ybgnr2, yendr2, ycedgp = ycedgp, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy).replace('thetao', 'varname')
                    sisclsm = sisclsmm.copy()
                    sisclnm = sisclnmm.copy()            
                else:
                    model = models[nm]            
                    esms = esmsem[model]        
                    fbtrn0 = e2cs.outputbase(model, scenario, esms, 'thetao', ybgnp, yendp, ybgnr2, yendr2, ycedgp = ycedgp, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy).replace('thetao', 'varname')
            
                    if cscl:
                        sisclsm = sisclsmm.copy()
                        sisclnm = sisclnmm.copy()
                    else:
                        sisclsm, sisclnm = sias.siscales(model, scenario, ybgn, yend, ybgnr2, yendr2, varname = 'siconc', esms = esms, clp = False)       
                        if mrcmod*(model == 'MIROC6'):
                            sisclsm = sisclsmm.copy()                
    
                a1 = -0.5*np.ones(12); a0 = -2.0*np.ones(12)
                c1 = -1.85-a1; c0 = -0.5*np.ones(12)            
                for m in range(12):
                    a00, c00 = np.polyfit(sicr[m,90:][0.<sicr[m,90:]]**2, sstr[m,90:][0<sicr[m,90:]], 1)
                    a1[m] = a00
                    a0[m] = a00
                    c1[m] = c00
                    c0[m] = c00
                    
                # a1, a0, c1, c0 = opt_ac(sstr[:,90:], area[90:], siarnr, a10 = a1, a00 = a0, c10 = c1, c00 = c0)
                # sic = sst2sic(sstr[:,90:], a1, a0, c1, c0, a1+c1)                
            
                # a1 = -0.5*np.ones(12); a0 = -2.0*np.ones(12)
                # c1 = -1.85-a1; c0 = -0.5*np.ones(12)
                if nm == np.size(models):                        
                    ofclm = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = False) + str(ybgn) + '-' + str(yend)
                else:
                    ofclm = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = False) + str(ybgn) + '-' + str(yend)

                ifclm = ofclm.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))                        
                ofcef = ofclm.replace('siconc', 'siconcn_cef')
                ifcef = ifclm.replace('siconc', 'siconcn_cef')
                
                if renew or (os.path.isfile(ofclm) == False) or (os.path.isfile(ofcef) == False):
                    if os.path.isfile(ofclm):
                        subprocess.run('rm '+ofclm, shell=True)
                    if os.path.isfile(ofcef):
                        subprocess.run('rm '+ofcef, shell=True)
                    if os.path.isfile(ifclm) * os.path.isfile(ifcef) * ccp0:
                        subprocess.run('cp '+ifclm+' '+ofclm, shell=True)
                        subprocess.run('cp '+ifcef+' '+ofcef, shell=True)
                    else:
                        if os.path.isfile(ifclm) * os.path.isfile(ifcef) * clnk:
                            subprocess.run('ln -sfn '+ifclm+' '+ofclm, shell=True)
                            subprocess.run('ln -sfn '+ifcef+' '+ofcef, shell=True)          
                        else:
                            for year in range(ybgn, yend+1):                            
                                tt0 = ReadDataHst(fbtrn0.replace('varname', 'thetao'), 'thetao', year)
                                st0 = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', year)
                                if year == ybgn:
                                    tt  = tt0/(yend-ybgn+1)
                                    st  = st0/(yend-ybgn+1)
                                else:
                                    tt += tt0/(yend-ybgn+1)
                                    st += st0/(yend-ybgn+1)                                    
                                    
                            sst = tt[:,0] + dtc
                            sss = st[:,0] + dsc
                    
                            a1, a0, c1, c0 = opt_ac(sst[:,90:], area[90:], siarnr*np.minimum(np.mean(sisclnm, axis=0), 1), a10 = a1, a00 = a0, c10 = c1, c00 = c0, csss = True, sss = sss[:,90:])
                            sicn = sst2sic(sst[:,90:], a1, a0, c1, c0, a1+c1)
                            for m in range(12):            
                                if sisclsm[year-ybgn,m] > 1.e-2:
                                    lon, lat, sics = sr.read_retreat_1000(int(1.e3*np.minimum(np.mean(sisclsm, axis=0)[m],1)), ybgn = ybgnr2, yend = yendr2, cmg = True)
                                else:
                                    lon, lat, sics = sr.read_retreat_1000(10, ybgn = ybgnr2, yend = yendr2, cmg = True)
                                    sics = np.mean(sisclsm, axis=0)[m]/1.e-2*sics 
                                    
                                if m == 0:
                                    sic = sics[m:m+1]
                                else:
                                    sic = np.ma.vstack((sic, sics[m:m+1]))
        
                            sic[:,90:] = sicn                    
                            print(ofclm)
                            ncw.write_woa1x1_3d(ofclm, 1.+np.arange(12), lon, lat, sic, 'siconc')
                            print(ofcef)
                            np.array([a1, a0, c1, c0]).reshape(-1).astype('<f').tofile(ofcef)
                                


# model = 'CESM2'; scenario = 'ssp126'; dirname = 'SSP126_BIAS_FORA-Proj/CESM2_clm'; ybgn = 2021; yend = 2100; ybgnr = 1961; yendr = 2020; ybgnt = 1971; ytrna = 1958; ytrnb = 2018
# esms = em.EsmsUserMultiModel()[model]
# fbtrn0 = '/data38/theme-C/usijimay/TSE-C/CMIP_trend/CESM2/ssp126/varname_tospcsprj_10ycutoff_1st_butter_LP_5edge_Omon_CESM2_ssp126_r001-011i1p1f1_004EM_1x1_1995-2095_r1995-2014.'
# clp = True; lpt = 'butter'; order=1; coy = 10.
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0)
def ssp_tssi_clm_cbst(model, scenario, esms, ybgn, yend, ybgnr, yendr, ybgnr2 = 1995, yendr2 = 2014, cbias = True, fbias0 = '/data16/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fbtrn0 = '/data16/theme-C/usijimay/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2030_r1961-2020.', fnameice = '', fnameirs = '', sstmin = -1.85, clp = True, lpt = 'butter', order=1, coy = 10., mrcmod = True, modelscls = [], esmsem = [], cscl = False, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


    renew0 = renew
    ccp00 = ccp0
    clnk0 = clnk

    for year in range(ybgn, yend+1):
        esms = esmsem[model]
        ofclm = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
        ifclm = ofclm.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))            
        if os.path.isfile(ofclm) == False:
            renew0 = True
        if os.path.isfile(ifclm) == False:
            ccp00 = False
            clnk0 = False                            
            
        ofcef = ofclm.replace('siconc', 'siconcn_cef')
        ifcef = ifclm.replace('siconc', 'siconcn_cef')                        
        if os.path.isfile(ofcef) == False:
            renew0 = True
        if os.path.isfile(ifcef) == False:
            ccp00 = False
            clnk0 = False                            

    if renew0:
        if ccp00 or clnk0:
            for year in range(ybgn, yend+1):
                esms = esmsem[model]
                ofclm = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                ifclm = ofclm.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))            
                        
                ofcef = ofclm.replace('siconc', 'siconcn_cef')
                ifcef = ifclm.replace('siconc', 'siconcn_cef')                
                if os.path.isfile(ofclm):
                    subprocess.run('rm '+ofclm, shell=True)
                if os.path.isfile(ofcef):
                    subprocess.run('rm '+ofcef, shell=True)
                if ccp00:
                    subprocess.run('cp '+ifclm+' '+ofclm, shell=True)
                    subprocess.run('cp '+ifcef+' '+ofcef, shell=True)
                else:
                    subprocess.run('ln -sfn '+ifclm+' '+ofclm, shell=True)
                    subprocess.run('ln -sfn '+ifcef+' '+ofcef, shell=True)
        else:                                
            lon, lat, depth, tc = rts.ReadProjClim(ybgnr, yendr, varname = 'thetao', version=73, cptn = True, cmg = True, cout = True)
            lon, lat, depth, sc = rts.ReadProjClim(ybgnr, yendr, varname = 'so', version=73, cptn = True, cmg = True, cout = True)
            sstc = tc[:,0]
            sssc = sc[:,0]
            if cbias:
                msk = rm.read_mskB()[0] 
                ftbias = fbias0.replace('@v@', 't')
                nc = netCDF4.Dataset(ftbias, 'r')
                tb = nc.variables['thetao'][:]
                sstb = tb[:,0]
                sstb = vf.vfill(sstb, lon, lat, msk)  
                fsbias = fbias0.replace('@v@', 's')    
                nc = netCDF4.Dataset(fsbias, 'r')
                sb = nc.variables['so'][:]
                sssb = sb[:,0]
                sssb = vf.vfill(sssb, lon, lat, msk)  
                
                sstcbst = cb.clmbst3d(sstc+sstb) 
                ssscbst = cb.clmbst3d(sssc+sssb) 
            else:
                sstcbst = cb.clmbst3d(sstc) 
                ssscbst = cb.clmbst3d(sssc) 
                
            dtc = sstcbst-sstc
            dsc = ssscbst-sssc

            msk = rm.read_mskB()[0] 
            sisclsm, sisclnm = sias.siscales(model, scenario, ybgn, yend, ybgnr2, yendr2, varname = 'siconc', esms = esms, clp = clp, lpt = lpt, order=order, coy = coy)
            if mrcmod*(model == 'MIROC6'):    
                if np.size(modelscls) == 0:
                    modelscls = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
                                 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
                sisclsm, dummy = sias.MultiModelMean(modelscls, scenario, esmsem, ybgn, yend, ybgnr2, yendr2, varname = 'siconc', clp = clp, lpt = lpt, order=order, coy = coy)

    
            lon, lat, sstr = rs.read_COBESST2_clim(ybgnr2, yendr2, cmg = True)
            # sstr = vf.vfill(sstr, lon, lat, msk)  
            lon, lat, sicr = rs.read_COBESST2_clim(ybgnr2, yendr2, filename = fnameice, varname = 'siconc', cmg = True)    
            # sicr = vf.vfill(sicr, lon, lat, msk)  
            area = msk * np.cos(np.deg2rad(np.array(lat)))[:,np.newaxis]
            siarsr = np.sum(sicr.T[:,:90].data.T * area[:90], axis=(-2,-1))
            siarnr = np.sum(sicr.T[:,90:].data.T * area[90:], axis=(-2,-1))

            a1 = -0.5*np.ones(12); a0 = -2.0*np.ones(12)
            c1 = -1.85-a1; c0 = -0.5*np.ones(12)            
            for m in range(12):
                a00, c00 = np.polyfit(sicr[m,90:][0.<sicr[m,90:]]**2, sstr[m,90:][0<sicr[m,90:]], 1)
                a1[m] = a00
                a0[m] = a00
                c1[m] = c00
                c0[m] = c00
            
            # a1, a0, c1, c0 = opt_ac(sstr[:,90:], area[90:], siarnr, a10 = a1, a00 = a0, c10 = c1, c00 = c0)
            # sic = sst2sic(sstr[:,90:], a1, a0, c1, c0, a1+c1)                
            
            # a1 = -0.5*np.ones(12); a0 = -2.0*np.ones(12)
            # c1 = -1.85-a1; c0 = -0.5*np.ones(12)
            for year in range(ybgn, yend+1):        

                ofclm = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)
                ifclm = ofclm.replace(cc.TSECCMIPTrndDir(), cc.TSECCMIPTrndDir(user=user0))                        
                ofcef = ofclm.replace('siconc', 'siconcn_cef')
                ifcef = ifclm.replace('siconc', 'siconcn_cef')

                if renew or (os.path.isfile(ofclm) == False) or (os.path.isfile(ofcef) == False):
                    if os.path.isfile(ofclm):
                        subprocess.run('rm '+ofclm, shell=True)
                    if os.path.isfile(ofcef):
                        subprocess.run('rm '+ofcef, shell=True)
                    if os.path.isfile(ifclm) * os.path.isfile(ifcef) * ccp0:
                        subprocess.run('cp '+ifclm+' '+ofclm, shell=True)
                        subprocess.run('cp '+ifcef+' '+ofcef, shell=True)
                    else:
                        if os.path.isfile(ifclm) * os.path.isfile(ifcef) * clnk:
                            subprocess.run('ln -sfn '+ifclm+' '+ofclm, shell=True)
                            subprocess.run('ln -sfn '+ifcef+' '+ofcef, shell=True)          
                        else:                                                
                            tt = ReadDataHst(fbtrn0.replace('varname', 'thetao'), 'thetao', year)
                            st = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', year)
                            sst = tt[:,0] + dtc
                            sss = st[:,0] + dsc
                            
                            # print(scenario, model, year)
                            
                            a1, a0, c1, c0 = opt_ac(sst[:,90:], area[90:], siarnr*np.minimum(sisclnm[year-ybgn], 1), a10 = a1, a00 = a0, c10 = c1, c00 = c0, csss = True, sss = sss[:,90:])
                            sicn = sst2sic(sst[:,90:], a1, a0, c1, c0, a1+c1)
                            for m in range(12):            
                                if sisclsm[year-ybgn,m] > 1.e-2:
                                    lon, lat, sics = sr.read_retreat_1000(int(1.e3*np.minimum(sisclsm[year-ybgn,m],1)), ybgn = ybgnr2, yend = yendr2, cmg = True)
                                else:
                                    sics = np.zeros_like(sics)

                                if m == 0:
                                    sic = sics[m:m+1]
                                else:
                                    sic = np.ma.vstack((sic, sics[m:m+1]))
        
                            sic[:,90:] = sicn
                            print(ofclm)
                            ncw.write_woa1x1_3d(ofclm, 1.+np.arange(12), lon, lat, sic, 'siconc')
                            print(ofcef)
                            np.array([a1, a0, c1, c0]).reshape(-1).astype('<f').tofile(ofcef)


def read_clm(model, scenario, esms, year, ybgnr2 = 1995, yendr2 = 2014, clp = True, lpt = 'butter', order=1, coy = 10., cscl = False, nesmem = 0, modelscls = []):

    if model[:3] == 'EMS':
        fnamei = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order = order, coy = coy) + str(year)        
    else:
        fnamei = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(year)

    print(fnamei)        
    nc = netCDF4.Dataset(fnamei, 'r')
    lon = nc.variables['lon'][:]
    lat = nc.variables['lat'][:]
    sic = nc.variables['siconc'][:]

    return lon, lat, sic

def read_cef(model, scenario, esms, year, ybgnr2 = 1995, yendr2 = 2014, clp = True, lpt = 'butter', order=1, coy = 10., cscl = False, nesmem = 0, modelscls = []):

    if model[:3] == 'EMS':    
        fnamei = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order = order, coy = coy).replace('siconc', 'siconcn_cef') + str(year)
    else:
        fnamei = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy).replace('siconc', 'siconcn_cef') + str(year)
    print(fnamei)
    a1, a0, c1, c0 = np.fromfile(fnamei, '<f').reshape(4,12)

    return a1, a0, c1, c0


def read_clm_WL(model, scenario, esms, ybgn, yend, ybgnr2 = 1995, yendr2 = 2014, clp = True, lpt = 'butter', order=1, coy = 10., cscl = False, nesmem = 0, modelscls = []):

    if model[:3] == 'EMS':
        fnamei = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order = order, coy = coy) + str(ybgn)+'-'+str(yend)
    else:
        fnamei = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy) + str(ybgn)+'-'+str(yend)

    print(fnamei)        
    nc = netCDF4.Dataset(fnamei, 'r')
    lon = nc.variables['lon'][:]
    lat = nc.variables['lat'][:]
    sic = nc.variables['siconc'][:]

    return lon, lat, sic


def read_cef_WL(model, scenario, esms, ybgn, yend, ybgnr2 = 1995, yendr2 = 2014, clp = False, lpt = 'butter', order=1, coy = 10., cscl = False, nesmem = 0, modelscls = []):

    if model[:3] == 'EMS':    
        fnamei = outputbaseEM(modelscls, scenario, nesmem, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order = order, coy = coy).replace('siconc', 'siconcn_cef')+str(ybgn)+'-'+str(yend)
    else:
        fnamei = outputbase(model, scenario, esms, 'siconc', ybgnr2, yendr2, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy).replace('siconc', 'siconcn_cef')+str(ybgn)+'-'+str(yend)
    print(fnamei)
    a1, a0, c1, c0 = np.fromfile(fnamei, '<f').reshape(4,12)

    return a1, a0, c1, c0



def si_clm_fac():
    pass

# a10 = [-0.5, -0.5]; a00 = [-2.0, -2.0]; c10 = [-1.0, -1.0]; c00 = [-0.5, -0.1]; tice0 = -1.85; tice1 = -1.85; cmxmin0=-0.5; cmxmax0 = 0.5; itermx = 25; nrstmx = 75; hms = 'N'; eps = 1.e-3
def opt_ac(sst, area, siar, a10 = -0.5*np.arange(12), a00 = -2.0*np.arange(12), c10 = -1.0 * np.arange(12), c00 = -0.5*np.arange(12), cmxmin0=-2., cmxmax0 = 2., itermx = 25, nrstmx = 75, eps = 1.e-3, tice0 = -1.85, tice1 = -1.85, csss = False, sss = [], hms = 'N', mf = -0.0543, sicmin0 = 0.85, sicmin1 = 0.15):

    if  'N' in hms:
        nn = 1
    elif  'S' in hms:
        nn = 0

    lat = np.arange(-89.5, 90.5)
    a1 = a10.copy(); a0 = a00.copy()
    c1 = c10.copy()# ; c0 = c00.copy()

    cmxmin = cmxmin0
    cmxmax = cmxmax0 * np.cos(np.pi*(np.arange(12)-8*nn-2*(1-nn))/12)**2
    if csss:
        tice = a1 + c1
    else:
        tice = (tice1-tice0) * np.cos(np.pi*(np.arange(12)-8*nn-2*(1-nn))/12)**2 + tice0

    for n in range(nrstmx):
        fac = np.ones(12)
        inc = np.ones(12)
        stp = 1.
        kflg = 0        
        for itr in range(itermx):
            cshift = cmxmin + fac * (cmxmax-cmxmin)
            c0 = c00 + cshift
            sic = sst2sic(sst, a1, a0, c1, c0, tice)                
            siarea = np.sum(sic.data * area, axis=(-2,-1))
            if np.all(np.abs(siarea-siar)/siar < eps):
                kflg = 1
                break
            stp = 0.5 * stp
            fac[(siarea-siar)/siar > eps] = fac[(siarea-siar)/siar > eps] - stp
            fac[(siarea-siar)/siar <-eps] = np.minimum(fac+stp, 1.)[(siarea-siar)/siar < -eps]
            inc[(siarea-siar)/siar > eps] = -1.
            inc[(siarea-siar)/siar <-eps] = 1.
            inc[np.abs((siarea-siar)/siar) <= eps] = 0.

        if kflg == 0:
            if np.mod(n,2) == 0:
                a1[inc == 1.]  = 1.05 * a1[inc == 1.]
                a1[inc == -1.] = 0.95 * a1[inc == -1.]
            else:
                a0[inc == 1.]  = 0.95 * a0[inc == 1.]
                a0[inc == -1.] = 1.05 * a0[inc == -1.]  
            if csss:
                for m in range(12):
                    cnd0 = (sicmin0<sic.data[m])*(sic.data[m]<1.)
                    cnd1 = (sicmin1<sic.data[m])*(sic.data[m]<1.)
                    cnd2 = (0.<sic.data[m])*(sic.data[m]<1.)
                    cnd3 = (0.<sic.data[m])
                    if np.any(cnd0):                        
                        tice[m] = mf*np.sum(sss[m][cnd0]*area[cnd0])/np.sum(area[cnd0])
                    elif np.any(cnd1):
                        tice[m] = mf*np.sum(sss[m][cnd1]*area[cnd1])/np.sum(area[cnd1])
                    elif np.any(cnd2):
                        tice[m] = mf*np.sum(sss[m][cnd2]*area[cnd2])/np.sum(area[cnd2])
                    elif np.any(cnd3):
                        tice[m] = mf*np.sum(sss[m][cnd3]*area[cnd3])/np.sum(area[cnd3])
                    else:
                        tice[m] = (tice1-tice0) * np.cos(np.pi*(m-8*nn-2*(1-nn))/12)**2 + tice0
            c1 = tice - a1
        else:
            break

    # sicmaxtmp = 1.0
    # for m in range(12):
    # #     cnd0 = (sicmin0<sic.data[m])*(sic.data[m]<1.)
    # #     cnd1 = (sicmin1<sic.data[m])*(sic.data[m]<1.)
    # #     cnd2 = (0.<sic.data[m])*(sic.data[m]<1.)
    # #     cnd3 = (0.<sic.data[m])
    #     sicmaxtmp = np.minimum(sicmaxtmp)
    #     # print(m+1, np.any(cnd0), np.max(sic[m][sic[m]<1.0]), n/(nrstmx), (np.abs(siarea-siar)/siar)[m], eps)
    # print(np.any(cnd0), np.max(sic[sic<1.0]), n/(nrstmx), np.min(np.abs(siarea-siar)/siar), eps)        

    
    return a1, a0, c1, c0

def sst2sic(sst, a1, a0, c1, c0, tice, sicmax = 1.):

    aa = a1-a0
    bb = a0+c1-c0
    cc = c0 - np.maximum(sst.T, tice)
    
    D = np.maximum(bb*bb - 4. * aa * cc, 0.)
    
    yy = 0.5*(-bb-np.sqrt(D))/aa
    yy = np.minimum(np.maximum(yy, 0.), 1.)
    sic = np.minimum(np.sqrt(yy), sicmax)
    sic[(sst.T.data > c0)*(sst.T.mask==False)] = 0.
    sic[(sst.T.data <= tice)*(sst.T.mask==False)] = sicmax

    return sic.T

def ya(year, ybgnr = 1961, yendr = 2020, ybgnt = -9999, yendt = -9999):
    
    if (ybgnt == -9999)*(yendt == -9999):
        sys.exit('set ybgnt or yendt')
    elif (ybgnt != -9999)*(yendt != -9999):
        sys.exit('choose ybgnt or yendt')
    elif yendt != -9999:
        # ybgnt = yendt - (yendr-ybgnr+1)
        ybgnt = yendt - (yendr-ybgnr)

    yeara = ybgnr + np.mod(year-ybgnt, yendr-ybgnr+1)

    return yeara





def read_ptb_dev(filename, npin = 101, npout = 50, cdev = True):
    import pygrib
    grbf = pygrib.open(filename)
    nadd = 0
    if cdev:
        nadd += 1
    for m in range(12):        
        if cdev:
            tp0 = grbf.message(2*m*npin+1).data()[0]
            ip0 = grbf.message(2*m*npin+2).data()[0]
        for n in range(50):
            tpn = grbf.message(2*m*npin+2*(n+nadd)+1).data()[0]
            ipn = grbf.message(2*m*npin+2*(n+nadd)+2).data()[0]
            if n == 0:
                tpm = tpn[np.newaxis].copy()
                ipm = ipn[np.newaxis].copy()
            else:
                tpm = np.ma.vstack((tpm, tpn[np.newaxis]))
                ipm = np.ma.vstack((ipm, ipn[np.newaxis]))
        
        if cdev:
            tpm = tpm - tp0
            ipm = ipm - ip0
        if m == 0:
            tp = tpm[np.newaxis]
            ip = ipm[np.newaxis]
        else:
            tp = np.ma.vstack((tp, tpm[np.newaxis]))
            ip = np.ma.vstack((ip, ipm[np.newaxis]))

    return tp, ip


def ReadDataHst(fbase0, varname, year):

    nc = netCDF4.Dataset(fbase0+str(year), 'r')
    var0 = nc.variables[varname][:]
    nc.close()

    return var0


def ReadDataSpn(fbase0, varname, year, ytrna, ytrnb, dytrn, mtrns):

    # if ((ytrna<=year)*(year<=ytrna+dytrn) | (ytrnb<=year)*(year<=ytrnb+dytrn)):
    if ((ytrna<=year)*(year<=ytrna+dytrn+(mtrns-1.5)/12) | (ytrnb<=year)*(year<=ytrnb+dytrn+(mtrns-1.5)/12)):
        if (ytrna<=year)*(year<=ytrna+dytrn):                        
            dy = year-ytrna
        else:
            dy = year-ytrnb

        yeara = ytrna+dy
        yearb = ytrnb+dy

        print(yeara, yearb)
        da = (12*dy+1.5+np.arange(12)-mtrns)/(12*dytrn)
        da = np.maximum(np.minimum(da, 1.), 0.)
        db = 1-da    

        vara = ReadDataHst(fbase0, varname, int(yeara))
        varb = ReadDataHst(fbase0, varname, int(yearb))        
        var = (da*vara.T + db*varb.T).T
    else:
        var = ReadDataHst(fbase0, varname, year)

    return var

def ReadDataSpnPtb(fnameptb, year, ytrna, ytrnb, dytrn, mtrns):

    # if ((ytrna<=year)*(year<=ytrna+dytrn) | (ytrnb<=year)*(year<=ytrnb+dytrn)):
    if ((ytrna<=year)*(year<=ytrna+dytrn+(mtrns-1.5)/12) | (ytrnb<=year)*(year<=ytrnb+dytrn+(mtrns-1.5)/12)):
        if (ytrna<=year)*(year<=ytrna+dytrn):                        
            dy = year-ytrna
        else:
            dy = year-ytrnb

        yeara = ytrna+dy
        yearb = ytrnb+dy

        print(yeara, yearb)
        da = (12*dy+1.5+np.arange(12)-mtrns)/(12*dytrn)
        da = np.maximum(np.minimum(da, 1.), 0.)
        db = 1-da    

        tpa, ipa = read_ptb_dev(fnameptb.replace('YYYY', str(yeara)))
        tpb, ipb = read_ptb_dev(fnameptb.replace('YYYY', str(yearb)))
        tp = (da*tpa.T + db*tpb.T).T
        ip = (da*ipa.T + db*ipb.T).T
    else:
        tp, ip = read_ptb_dev(fnameptb.replace('YYYY', str(year)))

    return tp, ip

def icetrn(sic, sic0, year, ybgno, dytrn, mtrns):

    dy = year-ybgno    
    da = (12*dy+1.5+np.arange(12)-mtrns)/(12*dytrn)
    da = np.maximum(np.minimum(da, 1.), 0.)
    db = 1-da        
    ice = (da*sic0.T + db*sic.T).T

    return ice

def outputbase(model, scenario, esms, varname, ybgnr, yendr, cscl = False, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False):

    yearcr = str(ybgnr) +'-'+ str(yendr)

    ofdir = cc.TSECCMIPTrndDir() + '/'+model+'/'+scenario+'/'
    if os.path.isdir(ofdir) == False:
        os.makedirs(ofdir)

    fnadd = cc.fnameadd(clp = clp, tdt = tdt, lpt = lpt, order=order, coy = coy)
    intname = cc.IntvalName(varname, cann = cann)

    nesm = np.size(esms)
    esmout = cd.EsmEMout(esms)

    if cscl:
        varname = varname + '_scl'
        
    ofbase = ofdir+varname+fnadd+intname+model+'_'+scenario+'_'+esmout+'_'+str(nesm).zfill(3)+'EM_1x1_r'+yearcr+'_clm.'

    return ofbase


def outputbaseEM(models, scenario, nesmem, varname, ybgnr, yendr, cscl = False, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False):

    # import cmip.cmip_data as cd
    import cmip.configulations as cc

    model = 'EMS' + str(np.size(models)).zfill(2)    
    yearcr = str(ybgnr) +'-'+ str(yendr)

    ofdir = cc.TSECCMIPTrndDir() + '/'+model+'/'+scenario+'/'
    if os.path.isdir(ofdir) == False:
        os.makedirs(ofdir)

    fnadd = cc.fnameadd(clp = clp, tdt = tdt, lpt = lpt, order=order, coy = coy)
    intname = cc.IntvalName(varname, cann = cann)

    if cscl:
        varname = varname + '_scl'    

    ofbase = ofdir+varname+fnadd+intname+model+'_'+scenario+'_'+str(nesmem).zfill(3)+'EM_1x1_r'+yearcr+'_clm.'

    return ofbase


    
if __name__ == '__main__':    
    # MultiModel(models, scenario, esmsem, ybgn, yend, ybgnp, yendp, ybgnr, yendr, cscl = cscl, modelscls = modelscls, nesmem0 = nesmem0, cem = cem, ybgnr2 = ybgnr2, yendr2 = yendr2)    
    pass
