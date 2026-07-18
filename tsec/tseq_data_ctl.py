import os
import sys
import numpy as np
import glob
import subprocess
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(tsdir+"../machine")
import varsrv
sys.path.append(tsdir+".")
import ProjDFORA_jpnsea_clim_bias_out as p2fb
import tsec.obsg2mrig as o2m
sys.path.append(tsdir+"../obs")
import obs.dirbaseobs as dbo
import obs.download_datas as dd    
import obs.grb2nc as g2n
import obs.ProjT2Pot as l2p
import obs.read_ts_module as rts
import obs.sst2sstglb as os2g
sys.path.append(tsdir+"../cmip")
import cmip.cmip_data as cd
import cmip.configulations as cc
import esms_user as em    
import cmip1x1_em_em as cem
import tos2tosga as to2g
import tas2tasga as ta2g
import var2d_eof_em_em_out as vout
import tos_eof_em_em_mm as tem
import tostrnd2thetaosotrnd as tos23d
# sys.path.append(tsdir+".")
# import tsec.obsg2mrig as o2m
import trndeof2trndclm_hist as e2ch
import trndeof2trndclm_ssp as e2cs
import trndobs2inv_hist as to2i
import sic_retreats as sr
import siclm_ssp as sics
import inputtssi_spnnwms as ispn
import inputtssi_hist as ihst
import inputtssi_ssp as issp
import inputtssi_wml as iwml

ctd = False; tdt = 'linear'
clp = True
lpt = 'butter'; order = 1; coy = 10.
cann = False

# # Set the configulation for data directory


def CreateData():
    # # hstdir = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_test'; ybgn = 1962; yend = 2020; clnk = False
    # hstdir = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_test'; ybgn = 1962; yend = 2020; clnk = True
    hstdir = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_mod_20240123'; ybgn = 1962; yend = 2020
    renew = False; ccp0 = False; clnk = True
    # renew = False; ccp0 = False; clnk = False    
    CreateDataObs(hstdir, ybgn, yend, renew = renew, ccp0 = ccp0, clnk = clnk)
    # # nwsdir = 'NWMSPN_BIAS/FORA-Proj_6120_5525_dy1_test'; nwmdir = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_test'; spndir = 'SPN_BIAS/FORA-Proj_6120_5525_dy1_test'
    nwsdir = 'NWMSPN_BIAS/FORA-Proj_6120_5525_dy1'; nwmdir = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_nwm'; spndir = 'SPN_BIAS/FORA-Proj_6120_5525_dy1'    
    CreateDataHst(nwsdir = nwsdir, nwmdir = nwmdir, spndir = spndir, hstdir = hstdir, renew = renew, ccp0 = ccp0, clnk = clnk)
    CreateDataSSP(renew = renew, ccp0 = ccp0, clnk = clnk)
    CreateDataWL(renew = renew, ccp0 = ccp0, clnk = clnk)                


    # # # renew = False; ccp0 = False; clnk = True
    # # # renew = False; ccp0 = True; clnk = False
    # renew = False; ccp0 = False; clnk = False        
    # hstdir = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_mod_20240123'; ybgn = 1962; yend = 2020
    # CreateDataObs(hstdir, ybgn, yend, renew = renew, ccp0 = ccp0, clnk = clnk)
    # nwsdir = 'NWMSPN_BIAS/FORA-Proj_6120_5525_dy1'; nwmdir = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_nwm'; spndir = 'SPN_BIAS/FORA-Proj_6120_5525_dy1'
    # CreateDataHst(nwsdir = nwsdir, nwmdir = nwmdir, spndir = spndir, hstdir = hstdir, renew = renew, ccp0 = ccp0, clnk = clnk)
    # CreateDataSSP(renew = renew, ccp0 = ccp0, clnk = clnk)        
    # # pass
    

# hstdir = 'PAST_BIAS/FORA-Proj_6120'; ybgn = 1958; yend = 2020; ybgnts = 1955; yendts = 2021; ybgns = 1850; yends = 2021; ybgnc = 1961; yendc = 2020; clnk = True
# hstdir = 'PAST_BIAS/FORA-Proj_6120_5525_dy1'; ybgn = 1962; yend = 2020; ybgnts = 1955; yendts = 2021; ybgns = 1850; yends = 2021; ybgnc = 1961; yendc = 2020; clnk = True
# cbias = True; fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016'
# spndir = 'SPN_BIAS/FORA-Proj_6120_5525'
def CreateDataObs(dirname, ybgn, yend, ybgnts = 1955, yendts = 2021, ybgns = 1850, yends = 2021, ybgnptb = 1949, yendptb = 2021, ybgnc = 1961, yendc = 2020, clnk = True, ccobe = True, cbias = True, fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', ptbfile = '', mskfile = '', renew = False, ccp0 = False, user0 = 'usijimay'):


    # Data download or link from /data38/theme-c/usijimay/obs/ directory
    print('Data download or link from /data38/theme-c/usijimay/obs/ directory')
    dd.COBESST2(ybgns, yends, clnk = clnk, renew = renew, ccp0 = ccp0, user0 = user0)
    dd.ProjD73(ybgnts, yendts, clnk = clnk, renew = renew, ccp0 = ccp0, user0 = user0)
    # link or copy the purtabation data (original file is existed at artemis:/data38/)
    if ptbfile == '':
        ptbfile = dbo.DirbaseDefault() + '/perturb/d4pdf/grib2/sst-glb-perturb.YYYY.dat'
        
    if ccp0:
        dd.CpDataYear(ptbfile.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0)), ptbfile, ybgnptb, yendptb, renew = renew)
    if clnk:
        dd.LinkDataYear(ptbfile.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0)), ptbfile, ybgnptb, yendptb, renew = renew)        
    else:
        dd.CpDataYear(ptbfile.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = 'usijimay')), ptbfile, ybgnptb, yendptb, renew = renew)
        
            
    # link or copy the maskfile for EnKF (original file is existed at artemis:/data16/)
    if mskfile == '':
        mskfile = dbo.DirbaseDefault() + '/../TSE-C/cnst/grids4enkf-1x1.dat'
    if ccp0:        
        dd.CpData(mskfile.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0)), mskfile, renew = renew)
    elif clnk:        
        dd.LinkData(mskfile.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0)), mskfile, renew = renew)
    else:
        dd.CpData(mskfile.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = 'usijimay')), mskfile, renew = renew)
    print('convert data from grib to netCDF or link from /data38/theme-c/usijimay/obs directory')
    # convert data from grib to netCDF or link from /data38/theme-c/usijimay/obs directory
    g2n.COBESST2(ybgns, yends, clnk = clnk, renew = renew, ccp0 = ccp0, user0 = user0)
    g2n.ProjD73(ybgnts, yendts, clnk = clnk, renew = renew, ccp0 = ccp0, user0 = user0)
    print('convert data ptb grib to netCDF')
    # convert data from grib to netCDF or link from /data38/theme-c/usijimay/TSE-C/perturb/ directory
    g2n.d4pdfptb(ybgnptb, yendptb, fnamei = ptbfile, clnk = clnk, renew = renew, ccp0 = ccp0, user0 = user0)    


    # convert temperature to potential temperature
    print('convert temperature to potential temperature')
    l2p.main(ybgnts, np.minimum(yends, yendts), prjdir = 'ProjDv7.3.1_CLIMSRV', ccobe = ccobe, renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)


    print('Obs grid to MRI grid')
    # convert the data from observed vertical grid to MRI.COM vertical one and fill data for EnKF
    o2m.ProjD73(ybgnts, np.minimum(yends, yendts), renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)
    # fill SST & sea ice concerntration data for EnKF 
    o2m.COBESST2(ybgns, yends, renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)
    # fill perturbation data for EnKF 
    o2m.d4pdfptb(ybgnptb, yendptb, renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)

    print('Global mean of SST data')
    os2g.main(ybgns, yends, renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)


    print('Create TS Climatological Data')    
    # Create climatological data 
    for varname in ['thetao', 'so']:
        lon, lat, depth, var = rts.ReadProjClim(ybgnc, yendc, varname = varname, cptn = True, cmg = True, version=73, cout = True, renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)   

    print('Create Japan sea bias correction data')            
    # create the bias-correction data
    p2fb.main(renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)
    

    # # ihst.hst_ts_cbst(dirname, ybgn, yend, ybgnc, yendc, cbias = cbias, fbias0 = fbias0)
    # # ihst.hst_sss_cbst(dirname, ybgn, yend, ybgnc, yendc, cbias = cbias, fbias0 = fbias0)
    # # ihst.hst_si(dirname, ybgn, yend)
    # # ihst.hst_ptb(dirname, ybgn, yend)
    
    print('Create input data for 1961-2020')                
    ihst.hst_tssiptb_cbst(dirname, ybgn, yend, ybgnc, yendc, cbias = cbias, fbias0 = fbias0, renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)
    print('Create input data for 1961-2020 (SSS)')                    
    ihst.hst_sss_cbst(dirname, ybgn, yend, ybgnc, yendc, cbias = cbias, fbias0 = fbias0, renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)
    # LnkSpn(spndir, dirname, 1850, 1957, crm = False)


    

# ybgnt = 1961; yendt = 2020; ybgnr = 1961; yendr = 2020; ybgno = 1950; yendo = 2022
# ybgnt = 1961; yendt = 2020; ybgnr = 1961; yendr = 2020; ybgno = 1955; yendo = 2021
# ybgnt = 1961; yendt = 2020; ybgnr = 1961; yendr = 2020; ybgno = 1961; yendo = 2021
# ytrna = 1958; ytrnb = 2018; dytrn = 2; cbias = True; fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016'
# nwsdir = 'NWMSPN_BIAS/FORA-Proj_6120_5525'; nwmdir = 'NWM_BIAS/FORA-Proj_6120_5525'; spndir = 'SPN_BIAS/FORA-Proj_6120_5525'
# ybgnt = 1955; yendt = 2014; ybgnr = 1955; yendr = 2014; ybgno = 1955; yendo = 2021; ytrna = 1955, ytrnb = 2015
# ytrna = 1955; ytrnb = 2015; cbias = True; fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016'
# nwsdir = 'NWMSPN_BIAS/FORA-Proj_5514'; nwmdir = 'NWM_BIAS/FORA-Proj_5514'; spndir = 'SPN_BIAS/FORA-Proj_5514'

# ybgnt = 1961; yendt = 2020; ybgnr = 1961; yendr = 2020; ybgno = 1961; yendo = 2021; ytrna = 1961; ytrnb = 2021; dytrn = 1; mtrns = 1
# cbias = True; fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016'
# nwsdir = 'NWMSPN_BIAS/FORA-Proj_6120_5525_dy1'; nwmdir = 'NWM_BIAS/FORA-Proj_6120_5525_dy1'; spndir = 'SPN_BIAS/FORA-Proj_6120_5525_dy1'


# def CreateDataHst(ctd = False, tdt = 'linear', clp = True, lpt = 'butter', order=1, coy = 10., cann = False, ybgnt = 1961, yendt = 2020, ybgnr = 1961, yendr = 2020, ybgno = 1961, yendo = 2021, ytrna = 1961, ytrnb = 2021, dytrn = 1, mtrns = 1):
def CreateDataHst(ctd = False, tdt = 'linear', clp = True, lpt = 'butter', order=1, coy = 10., cann = False, ybgnt = 1961, yendt = 2020, ybgnr = 1961, yendr = 2020, ybgno = 1961, yendo = 2021, ytrna = 1961, ytrnb = 2021, dytrn = 1, mtrns = 1, nwsdir = 'NWMSPN_BIAS/FORA-Proj_6120_5525_dy1_20240123', nwmdir = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_20240123', spndir = 'NWMSPN_BIAS/FORA-Proj_6120_5525_dy1_20240123', hstdir = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_mod_20240123', cbias = True, fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):

    tgt = 'hist'
    models = ModelsDefaults(tgt)  # Models to create the historical data

    nms = np.size(models)
    ybgnp, yendp, ycedgp = EofYearDefaults(tgt)

    esmsem = em.EsmsUserMultiModel()  # Ensemble member lists of each model

    print('Create ensemble mean SST data of each model for ' + tgt)        
    # # Create ensemble mean SST data of each model    
    cem.MultiModel(models, ['historical', 'ssp245'], ['tos'], esmsem, order = 2, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0) 

    print('Create EOF data of ensemble mean SST each model for ' + tgt)    
    # # Create EOF data of ensemble mean SST each model
    vout.MultiModel(models, ['ssp245'], ['tos'], ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, cout = True, ycedg = ycedgp, esmsem = esmsem, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0) 

    print('Create ensemble mean TS data of each model for ' + tgt)        
    # # Create ensemble mean TS data of each model
    cem.MultiModel(models, ['historical'], ['thetao', 'so'], esmsem, order = 3, ybgn = 1850, yend = 1949, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)
    cem.MultiModel(models, ['historical'], ['thetao', 'so'], esmsem, order = 3, ybgn = 1950, yend = 2014, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)
    cem.MultiModel(models, ['ssp245'], ['thetao', 'so'], esmsem, order = 3, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

    print('Create global mean SST data of each model for ' + tgt)   
    # # Create global mean SST data of each model
    to2g.MultiModel(models, ['historical', 'ssp245'], ['tos'], esmsem, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

    print('Create ensemble mean TS data projected by PCs of ensemble mean SST of each model for ' + tgt)       
    # # Create ensemble mean TS data projected by PCs of ensemble mean SST of each model
    tos23d.main(tgt, models, 'ssp245', ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, ybgnt = ybgnt, yendt = yendt, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, nes0 = 2, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

    
    ftrddir = cc.TSECCMIPTrndDir()
    nesmem = np.sum(list(map(lambda x: np.size(esmsem[x]), models)))
    # fodir = ftrddir + '/../IntVrb/EMS'+str(nms).zfill(2)+'_'+str(ybgnp)+'-'+str(yendp)+'/'
    fodir = ftrddir + '/../IntVrb/EMS'+str(nms).zfill(2)+'_'+str(ybgnp)+'-'+str(yendp)+'_r'+str(ybgnr)+'-'+str(yendr)+'/'
    for varname in ['thetao', 'so']:
        print('Create historical external forced (trend) data of ' + varname)
        # # Create historical external forced (trend) data        
        e2ch.main(models, 'ssp245', varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, ybgn = 1850, yend = 2100, ybgnt = ybgnt, yendt = yendt, clp = clp, lpt = lpt, order=order, coy = coy, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)
        
        fbase0 = e2ch.outputbaseEM(models, 'ssp245', nesmem, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy)
        print('Create natural variability data of ' + varname)
        # # Create natural variability data
        to2i.main(varname, ybgno, yendo, fbase0 = fbase0, fodir = fodir, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

    fbtrn0 = fbase0.replace(varname, 'varname')
    fdanm0 = fodir
    print('Create spin-up data for pre-industrical condition')    
    ispn.nwmspn_tssiptb_cbst(nwsdir, ybgnr-5, yendr, ybgnr, yendr, ybgnt = ybgnr, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, dytrn = dytrn, mtrns= mtrns, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)    
    ispn.nwmspn_sss_cbst(nwsdir, ybgnr-5, yendr, ybgnr, yendr, ybgnt = ybgnr, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, dytrn = dytrn, mtrns= mtrns, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)
    CpCnst(['ocnsgm_2004-2018.grb2', 'ocnsgm_2004-2018.ctl'], nwsdir)    
    

    print('Create data for pre-industrical condition')
    ispn.nwmspn_tssiptb_cbst(nwmdir, ybgnr-1, yendr, ybgnr, yendr, ybgnt = ybgnr, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, dytrn = dytrn, mtrns= mtrns, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0, sityp = 'nwm')    
    ispn.nwmspn_sss_cbst(nwmdir, ybgnr-1, yendr, ybgnr, yendr, ybgnt = ybgnr, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, dytrn = dytrn, mtrns= mtrns, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

    # ispn.nwmspn_tssiptb_cbst(nwmdir, ybgnr-1, ybgnr, ybgnr, yendr, ybgnt = ybgnr, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, dytrn = dytrn, mtrns= mtrns, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0, sityp = 'nwm')    
    # ispn.nwmspn_sss_cbst(nwmdir, ybgnr-1, ybgnr, ybgnr, yendr, ybgnt = ybgnr, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, dytrn = dytrn, mtrns= mtrns, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)    

        
    # if yendo-1 >= ytrnb:
    #     ispn.nwmspn_tssiptb_cbst(nwmdir, ytrnb, yendo-1, ybgnr, yendr, ybgnt = ybgnr, delty = 0, ytrna = ytrna, ytrnb = 9999, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)
    #     ispn.nwmspn_sss_cbst(nwmdir, ytrnb, yendo-1, ybgnr, yendr, ybgnt = ybgnr, delty = 0, ytrna = ytrna, ytrnb = 9999, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)        

    # # ispn.nwmspn_tssiptb_cbst(nwmdir, yendr+1, yendo-1, ybgnr, yendr, ybgnt = ybgnr, delty = 0, ytrna = ytrna, ytrnb = 9999, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0)
    # LnkSpn(nwsdir, nwmdir, ybgnr, ytrnb-1, crm = False)
    # # LnkSpn(nwsdir, nwmdir, ybgnr, yendr, crm = False)
    

    print('Create spin-up data from 1845-1961')        
    ispn.spn_tssiptb_cbst(spndir, 1845, ybgno+dytrn-1, ybgnr, yendr, ybgnt = ybgnr, ytrna = ytrna, ytrnb = ytrnb, ybgno = ybgno, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, dytrn = dytrn, mtrns= mtrns, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)
    ispn.spn_sss_cbst(spndir, 1845, ybgno+dytrn-1, ybgnr, yendr, ybgnt = ybgnr, ytrna = ytrna, ytrnb = ytrnb, ybgno = ybgno, fbtrn0 = fbtrn0, fdanm0 = fdanm0, cbias = cbias, fbias0 = fbias0, dytrn = dytrn, mtrns= mtrns, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)    
    CpCnst(['ocnsgm_2004-2018.grb2', 'ocnsgm_2004-2018.ctl'], spndir)    
    LnkSpn(spndir, hstdir, ybgnr, ytrnb-1, crm = False)
    
    # IntlnkDum(fodir+'ptempa.', ybgno, yendo)
    # IntlnkDum(fodir+'sala.', ybgno, yendo)
    # IntlnkDum(varsrv.datadirname()+'/obs/SST/COBESST2_CLIMSRV/grib2/cobe-sst2.', ybgno, yendo, suff = '.grb2')
    # IntlnkDum(varsrv.datadirname()+'/TSE-C/perturb/sst-glb-perturb.', ybgno, yendo, suff = '.dat')
    # dinclib = varsrv.dinclibname()
    # subprocess.run('ifort -assume byterecl -DOPT_GRIB_OUTPUT '+tsdir+'fsrc/ocnobs_tsq_past_bias.F90 '+dinclib+' -o past.exe', shell=True)
    # subprocess.run('./past.exe', shell=True)



# ybgnt = 2020; yendt = 2030; mont = 4; ybgnr = 1995; yendr = 2014
# ybgnph = 1855; yendph = 2030; ybgnrh = 1961; yendrh = 2020; ycedgph = 5
# ybgnt = 2018; yendt = 2025; mont = 5; ybgnr = 1995; yendr = 2014
# ybgnph = 1855; yendph = 2025; ybgnrh = 1961; yendrh = 2020; ycedgph = 5
# ybgnt = 2021; yendt = 2025; mont = 1; ybgnr = 1995; yendr = 2014
def CreateDataSSP(ctd = False, tdt = 'linear', clp = True, lpt = 'butter', order=1, coy = 10., cann = False, ybgnt = 2021, yendt = 2025, mont = 1, ybgnr = 1995, yendr = 2014, ybgnrh = 1961, yendrh = 2020, sityp = 'default', cbias = True, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):
    
    tgts = ['ssps', 'ssp585']
    # tgts = ['ssps']
    # tgts = ['ssp585']        
    for tgt in tgts:
        models = ModelsDefaults(tgt)  # Models to create the future data
        if '585' in tgt:
            scenarios = ['ssp585']
            cscl = True
            ybgnts = [1961]
        else:
            scenarios = ['ssp126', 'ssp245']
            cscl = False
            ybgnts = [1961, 1971, 1981, 1991, 2001, 2011]
        ybgnp, yendp, ycedgp = EofYearDefaults(tgt)        

        esmsem = em.EsmsUserMultiModel()  # Ensemble member lists of each model

        if cscl:
            ta2g.MultiModel(models, np.r_[['historical'], scenarios], ['tas'], esmsem)
        
        print('Create ensemble mean SST data of each model for ' + tgt) 
        # # Create ensemble mean SST data of each model
        cem.MultiModel(models, scenarios, ['tos'], esmsem, order = 2, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)        

        print('Create EOF data of ensemble mean SST each model for ' + tgt)        
        # # Create EOF data of ensemble mean SST each model
        vout.MultiModel(models, scenarios, ['tos'], ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, cout = True, ycedg = ycedgp, esmsem = esmsem, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0) 

        print('Create ensemble mean TS data of each model for ' + tgt)         
        # # Create ensemble mean TS data of each model
        cem.MultiModel(models, scenarios, ['thetao', 'so'], esmsem, order = 3, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

        print('Create ensemble mean siconc data of each model for ' + tgt)         
        # # Create ensemble mean siconc data of each model
        cem.MultiModel(models, ['historical'], ['siconc'], esmsem, order = 2, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)
        cem.MultiModel(models, scenarios, ['siconc'], esmsem, order = 2, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

        print('Create siconc retreat data')            
        # # create the bias-correction data
        sr.retreat_1000(ybgnr, yendr, renew = renew, clnk = clnk, ccp0 = ccp0, user0 = user0)    
        
        if cbias:
            biasn = '_BIAS_FORA-Proj'
        else:
            biasn = ''
        if sityp == 'default':
            siname = '_defsi'
        elif sityp == 'cobe':
            siname = '_cobesi'
        elif sityp == 'cobem':
            siname = '_cobesim'
        else:
            siname = ''
        
        modelsh = ModelsDefaults('hist')
        nesmemh = np.sum(list(map(lambda x: np.size(esmsem[x]), modelsh)))     
        ybgnph, yendph, ycedgph = EofYearDefaults('hist')   
        for scenario in scenarios:
            # Create ensemble mean TS data projected by PCs of ensemble mean SST of each model
            print('Create ensemble mean TS data projected by PCs of ensemble mean SST of each model for ' + scenario)     
            tos23d.main(tgt, models, scenario, ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, esmsem = esmsem, nes0 = 2, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

            for varname in ['thetao', 'so']:                
                fbase0 = e2ch.outputbaseEM(modelsh, 'ssp245', nesmemh, varname, ybgnph, yendph, ybgnrh, yendrh, ycedgp = ycedgph, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy)
                print('Create ' + scenario + ' external forced (trend) data of ' + varname)
                
                e2cs.main(tgt, models, scenario, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, ybgn = 1850, yend = 2100, ybgnt = ybgnt, yendt = yendt, mont = mont, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy, fbase0 = fbase0, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

            print('Create ' + scenario + ' climatological siconc data')
            sics.MultiModel(models, scenario, esmsem, 2021, 2100, ybgnp, yendp, ybgnrh, yendrh, ybgnr2 = ybgnr, yendr2 = yendr, ycedgp = ycedgp, cbias = True, clp = clp, lpt = lpt, order=order, coy = coy, cscl = cscl, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

            print('Create input data for 2021-2100')
            if cscl:
                models = np.r_[models, ['EMS'+str(np.size(models)).zfill(2)]]
                issp.MultiModel(models, scenario, esmsem, 2021, 2100, ybgnrh, yendrh, ybgnr2 = ybgnr, yendr2 = yendr, ycedgp = ycedgp, ybgnts = ybgnts, cbias = True, clp = clp, lpt = lpt, order=order, coy = coy, cscl = cscl, sityp = sityp, modelscls = models[:-1])
            else: 
                issp.MultiModel(models, scenario, esmsem, 2021, 2100, ybgnrh, yendrh, ybgnr2 = ybgnr, yendr2 = yendr, ycedgp = ycedgp, ybgnts = ybgnts, cbias = True, clp = clp, lpt = lpt, order=order, coy = coy, cscl = cscl, sityp = sityp)               
            for model in models:
                for ybgnt in ybgnts:                
                    dirname = scenario.upper()+biasn+siname+'/'+model+'_v'+str(int((ybgnt-ybgnrh))).zfill(2)      
                    CpCnst(['ocnsgm_2004-2018.grb2', 'ocnsgm_2004-2018.ctl'], dirname)


def CreateDataWL(ctd = False, tdt = 'linear', clp = True, lpt = 'butter', order=1, coy = 10., cann = False, ybgnt = 2021, yendt = 2025, mont = 1, ybgnr = 1995, yendr = 2014, ybgnrh = 1961, yendrh = 2020, sityp = 'default', cbias = True, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):
    
    tgt = 'ssp585'
    models = ModelsDefaults(tgt)  # Models to create the future data
    scenario = 'ssp585'
    cscl = True
    
    ybgnp, yendp, ycedgp = EofYearDefaults(tgt)    
    esmsem = em.EsmsUserMultiModel()  # Ensemble member lists of each model
    
    if cbias:
        biasn = '_BIAS_FORA-Proj'
    else:
        biasn = ''
    if sityp == 'default':
        siname = '_defsi'
    elif sityp == 'cobe':
        siname = '_cobesi'
    elif sityp == 'cobem':
        siname = '_cobesim'
    else:
        siname = ''
        
    modelsh = ModelsDefaults('hist')
    nesmemh = np.sum(list(map(lambda x: np.size(esmsem[x]), modelsh)))     
    ybgnph, yendph, ycedgph = EofYearDefaults('hist')   
        
    print('Create input data for WL')
    for nwl in range(3):
        if nwl == 0:
            WL = 'WL2K'; ybgn = 2036; yend = 2055
        elif nwl == 1:
            WL = 'WL3K'; ybgn = 2058; yend = 2077
        elif nwl == 2:
            WL = 'WL4K'; ybgn = 2078; yend = 2097


        print('Create ' + scenario + ' climatological siconc data')
        sics.MultiModelWL(models, scenario, esmsem, ybgn, yend, ybgnp, yendp, ybgnrh, yendrh, ybgnr2 = ybgnr, yendr2 = yendr, ycedgp = ycedgp, cbias = True, clp = clp, lpt = lpt, order=order, coy = coy, cscl = cscl, renew = renew, ccp0 = ccp0, clnk = clnk, user0 = user0)

        modelmms = np.r_[models, ['EMS'+str(np.size(models)).zfill(2)]]        
        iwml.MultiModel(WL, modelmms, scenario, esmsem, ybgn, yend, ybgnrh, yendrh, ybgnr2 = ybgnr, yendr2 = yendr, ycedgp = ycedgp, cbias = True, clp = clp, lpt = lpt, order=order, coy = coy, cscl = cscl, sityp = sityp, modelscls = modelmms[:-1])    
        
        for model in modelmms:
            dirname = WL+'_'+scenario.upper()+biasn+siname+'/'+model+'_v00'
            CpCnst(['ocnsgm_2004-2018.grb2', 'ocnsgm_2004-2018.ctl'], dirname)
        
            
def CreateDataNW():
    pass

def PlotsHst(ctd = False, tdt = 'linear', clp = True, lpt = 'butter', order=1, coy = 10., cann = False, ybgnt = 1961, yendt = 2020, ybgnr = 1961, yendr = 2020, ybgno = 1950, yendo = 2022, cabbr = False):

    tgt = 'hist'
    models = ModelsDefaults(tgt)
    nms = np.size(models)
    ybgnp, yendp, ycedgp = EofYearDefaults(tgt)
    esmsem = em.EsmsUserMultiModel()        

    # tem.MultiPlot(models, scenario, 3, lon, lat, pcnem, (cvnem.T/nrms.T).T, nesms, ybgn, yend, mbgn, mend, nrms = nrms, cnrm = '_normeig', fnadd = fnadd)
    

    tos23d.ProjMultiPlot(tgt, models, 'ssp245', 'tos', ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, ybgnt = ybgnt, yendt = yendt, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, nes0 = 2, cfss = True, cf3d= False, ctime = True)
    
    nesmem = np.sum(list(map(lambda x: np.size(esmsem[x]), models)))
    for varname in ['thetao', 'so']:
        # tos23d.ProjMultiPlot(tgt, models, 'ssp245', varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, ybgnt = ybgnt, yendt = yendt, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy, cann = True)    
        # tos23d.ProjMultiPlot(tgt, models, 'ssp245', varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, ybgnt = ybgnt, yendt = yendt, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, nes0 = 2, cf3d= True, ctime = True)
        tos23d.ProjMultiPlot(tgt, models, 'ssp245', varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, nes0 = 2, cf3d= True, ctime = False, ncols = 3, fsizex0 = 4.13386, fsizey0 = 1.4, fontsize = 9, cabbr = True, cformx = False, cformy = False, cformz = False)            

        fbase0 = e2ch.outputbaseEM(models, 'ssp245', nesmem, varname, ybgnp, yendp, ybgnr, yendr, ycedgp = ycedgp, cscl = True, clp = clp, lpt = lpt, order=order, coy = coy)

        e2ch.Plots(varname, 1850, 2030, fbase0 = fbase0, cann = True)

def PlotsSSP(ctd = False, tdt = 'linear', clp = True, lpt = 'butter', order=1, coy = 10., cann = False, ybgnt = 2020, yendt = 2030, mont = 1, ybgnr = 1995, yendr = 2014, ybgnph = 1855, yendph = 2030, ybgnrh = 1961, yendrh = 2020, ycedgph = 5):
    

    tgts = ['ssps', 'ssp585']
    for tgt in tgts:
        models = ModelsDefaults(tgt)
        if '585' in tgt:
            scenarios = ['ssp585']
            cscl = True
        else:
            scenarios = ['ssp126', 'ssp245']
            cscl = False
        ybgnp, yendp, ycedgp = EofYearDefaults(tgt)
        esmsem = em.EsmsUserMultiModel()        

        tos23d.ProjMultiPlot(tgt, models, scenario, 'tos', ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, nes0 = 2, cfss = True, cf3d= False, cf2d = False, ctime = True)     
        for scenario in scenarios:
            # tem.MultiPlot(models, scenario, 3, lon, lat, pcnem, (cvnem.T/nrms.T).T, nesms, ybgn, yend, mbgn, mend, nrms = nrms, cnrm = '_normeig', fnadd = fnadd)
            for varname in ['thetao', 'so']:
                tos23d.ProjMultiPlot(tgt, models, scenario, varname, ybgnp, yendp, ycedgp = ycedgp, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, nes0 = 2, cf3d= True, ctime = True)
        
                e2cs.Plots(tgt, models, scenario, varname, ybgnp, yendp, ybgn = ybgnr, ybgnr = ybgnr, yendr = yendr, cann = True, cscl = cscl, ctd =ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy)

def IntlnkDum(fbase, ybgn, yend, suff = ''):

    if (os.path.isfile(fbase+str(ybgn-1).zfill(4)+suff) == False)*(os.path.isfile(fbase+str(ybgn).zfill(4)+suff)):
        # subprocess.run('ln -s '+fbase+str(ybgn).zfill(4)+suff+' '+fbase+str(ybgn-1).zfill(4)+suff, shell=True)   
        os.symlink(fbase+str(ybgn).zfill(4)+suff, fbase+str(ybgn-1).zfill(4)+suff)
    if (os.path.isfile(fbase+str(yend).zfill(4)+suff))*(os.path.isfile(fbase+str(yend+1).zfill(4)+suff) == False):
        # subprocess.run('ln -s '+fbase+str(yend).zfill(4)+suff+' '+fbase+str(yend+1).zfill(4)+suff, shell=True)  
        os.symlink(fbase+str(yend).zfill(4)+suff, fbase+str(yend+1).zfill(4)+suff)


def LnkSpn(fidir, fodir, ybgn, yend, crm = False, fdir0 = varsrv.datadirname()+'/TSE-C/input/', crp = True):

    if os.path.isdir(fdir0+fodir) == False:
        os.makedirs(fdir0+fodir)
    
    if crp:
        cwd = os.getcwd()
        os.chdir(fdir0+fodir)  
        ndi = fodir[1:-1].count('/') + 1
        rpath = ndi * '../'

        
    for year in range(ybgn, yend+1):
        for fbase in ['/ProjD-7.5_1x1_', '/cobe-sic2_1x1_', '/cobe-sst2_ptb_1x1_', '/cobe-sic2_ptb_1x1_']:
            if os.path.isfile(fdir0+fidir+fbase+str(year)+'.grb2'):
                if os.path.isfile(fdir0+fodir+fbase+str(year)+'.grb2'):
                    if crm:
                        subprocess.run('rm '+fdir0+fodir+fbase+str(year)+'.grb2', shell=True)   
                        if crp:
                            # subprocess.run('ln -s '+rpath+fidir+fbase+str(year)+'.grb2 .', shell=True) 
                            os.symlink(rpath+fidir+fbase+str(year)+'.grb2', fbase[1:]+str(year)+'.grb2')
                        else:
                            # subprocess.run('ln -s '+fdir0+fidir+fbase+str(year)+'.grb2 '+fdir0+fodir+fbase+str(year)+'.grb2', shell=True) 
                            os.symlink(fdir0+fidir+fbase+str(year)+'.grb2', fdir0+fodir+fbase+str(year)+'.grb2')
                else:
                    if crp:
                        # subprocess.run('ln -s '+rpath+fidir+fbase+str(year)+'.grb2 .', shell=True) 
                        os.symlink(rpath+fidir+fbase+str(year)+'.grb2', fbase[1:]+str(year)+'.grb2')
                    else:
                        # subprocess.run('ln -s '+fdir0+fidir+fbase+str(year)+'.grb2 '+fdir0+fodir+fbase+str(year)+'.grb2', shell=True) 
                        os.symlink(fdir0+fidir+fbase+str(year)+'.grb2', fdir0+fodir+fbase+str(year)+'.grb2')

        for fbase in ['/ProjD-7.5_sss_1x1.']:
            if os.path.isfile(fdir0+fidir+fbase+str(year)):
                if os.path.isfile(fdir0+fodir+fbase+str(year)):
                    if crm:
                        subprocess.run('rm '+fdir0+fodir+fbase+str(year), shell=True)   
                        if crp:
                            # subprocess.run('ln -s '+rpath+fidir+fbase+str(year)+'.grb2 .', shell=True) 
                            os.symlink(rpath+fidir+fbase+str(year), fbase[1:]+str(year))
                        else:
                            # subprocess.run('ln -s '+fdir0+fidir+fbase+str(year)+'.grb2 '+fdir0+fodir+fbase+str(year), shell=True) 
                            os.symlink(fdir0+fidir+fbase+str(year), fdir0+fodir+fbase+str(year))
                else:
                    if crp:
                        # subprocess.run('ln -s '+rpath+fidir+fbase+str(year)+'.grb2 .', shell=True) 
                        os.symlink(rpath+fidir+fbase+str(year), fbase[1:]+str(year))
                    else:
                        # subprocess.run('ln -s '+fdir0+fidir+fbase+str(year)+'.grb2 '+fdir0+fodir+fbase+str(year), shell=True) 
                        os.symlink(fdir0+fidir+fbase+str(year), fdir0+fodir+fbase+str(year))

                        
    if crp:
        os.chdir(cwd)  


def CpCnst(fnameins, fodir, fidir0 = varsrv.datadirname(user = 'usijimay')+'/TSE-C/cnst/', fodir0 = varsrv.datadirname()+'/TSE-C/input/'):

    for fname in fnameins:
        print('cp '+fidir0+fname+' '+fodir0+fodir+'/')
        subprocess.run('cp '+fidir0+fname+' '+fodir0+fodir+'/', shell=True) 


def ModelsDefaults(tgt):
    if ('hist' in tgt) or ('585' in tgt):
        models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
                  'IPSL-CM6A-LR', 'MIROC6', 
                  'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
        # models = ['EMS09']        
    else:
        models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
                  'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']

    return models

def EofYearDefaults(tgt):
    if ('hist' in tgt):
        # ybgnp = 1855; yendp = 2030; ycedgp = 5
        ybgnp = 1855; yendp = 2025; ycedgp = 5
    else:
        ybgnp = 1995; yendp = 2095; ycedgp = 5

    return ybgnp, yendp, ycedgp


if __name__ == '__main__':
    # CreateData()
    pass
