import os
import sys
import numpy as np
import netCDF4 
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/'
import tsec.vfillf90 as vf
import tsec.read_msks as rm
import tsec.clmboostf90 as cb
import tsec.grboutf90 as go
import siclm_ssp as sics
import esms_user as em    
import trndeof2trndclm_ssp as e2cs
sys.path.append(tsdir+"../obs")
import obs.read_sst_module as rs
import obs.read_ts_module as rts
sys.path.append(tsdir+"../cmip")
# import cmip.cmip_data as cd
import var2d_eof_em_em_out as vout
sys.path.append(tsdir+"../machine")
import varsrv
sys.path.append(tsdir + "../ANL/filter")
import lowpass as lp


esmsem = em.EsmsUserMultiModel()  # Ensemble member lists of each model
clp = True; lpt = 'butter'; order=1; coy = 10.; cscl = False
cbias = True; fbias0 = '/data38/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016'
fdanm0 = '/data38/theme-C/usijimay/TSE-C/IntVrb/EMS09_1855-2025_r1961-2020/'
fodir = varsrv.datadirname()+'/TSE-C/input/'
fnameice = ''; fnameptb = ''
mf = -0.0543
cip = False

# models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
# models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
models = ['MPI-ESM1-2-LR', 'MRI-ESM2-0']
scenario = 'ssp245'
ybgn = 2021; yend = 2100; ybgnr = 1961; yendr = 2020; ycedgp = 5; ybgnr2 = 1995; yendr2 = 2014; ybgnp = 1995; yendp = 2095; ytrna = 1961; ytrnb = 2021; dytrn = 1; mtrns = 1
ybgnts = 1961+10*np.arange(6, dtype = int) 


def MultiModel(models, scenario, esmsem, ybgn, yend, ybgnr, yendr, ycedgp = 5, ybgnr2 = 1995, yendr2 = 2014, ybgnts = [1961, 1971, 1981, 1991, 2001, 2011], ybgnp = 1995, yendp = 2095, cbias = True, ytrna = 1961, ytrnb = 2021, dytrn = 1, mtrns = 1, fodir = varsrv.datadirname()+'/TSE-C/input/', fbias0 = '/data38/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fdanm0 = '/data38/theme-C/usijimay/TSE-C/IntVrb/EMS09_1855-2025_r1961-2020/',fnameice = '', fnameptb = '', sstmin = -1.85, mf = -0.0543, clp = True, lpt = 'butter', order=1, coy = 10., cscl = False, cip = False):


    for model in models:
        for ybgnt in ybgnts:
            fbtrn0 = e2cs.outputbase(model, scenario, esmsem[model], 'thetao', ybgnp, yendp, ybgnr2, yendr2, ycedgp = ycedgp, cscl = cscl, clp = clp, lpt = lpt, order=order, coy = coy).replace('thetao', 'varname')
            if cbias:
                dirname = scenario.upper()+'_BIAS_FORA-Proj/'+model+'_v'+str(int((ybgnt-ybgnr)/10)+1).zfill(2)
            print(dirname)
            ssp_tssiptb_cbst(model, scenario, esmsem[model], dirname, ybgn, yend, ybgnr, yendr, ybgnr2 = ybgnr2, yendr2 = yendr2, ybgnt = ybgnt, ytrna = ytrna, ytrnb = ytrnb, dytrn = dytrn, mtrns = mtrns, cbias = cbias, fodir = fodir, fbias0 = fbias0, fbtrn0 = fbtrn0, fdanm0 = fdanm0, fnameice = fnameice, fnameptb = fnameptb, mf = mf, clp = clp, lpt = lpt, order=order, coy = coy, cip = cip)




# model = 'CESM2'; scenario = 'ssp126'; dirname = 'SSP126_BIAS_FORA-Proj/CESM2_m02'; ybgn = 2021; yend = 2100; ybgnr = 1961; yendr = 2020; ybgnt = 1971; ytrna = 1961; ytrnb = 2021
# fbtrn0 = '/data38/theme-C/usijimay/TSE-C/CMIP_trend/CESM2/ssp126/varname_tospcsprj_10ycutoff_1st_butter_LP_5edge_Omon_CESM2_ssp126_r001-011i1p1f1_004EM_1x1_1995-2095_r1995-2014.'
# fdanm0 = '/data38/theme-C/usijimay/TSE-C/IntVrb/EMS09_1855-2025_r'+str(ybgnr)+'-'+str(yendr)+'/'
# clp = True; lpt = 'butter'; order=1; coy = 10.
# ssp_tssiptb_cbst(model, scenario, esms, dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, fbtrn0 = fbtrn0)
def ssp_tssiptb_cbst(model, scenario, esms, dirname, ybgn, yend, ybgnr, yendr, ybgnr2 = 1995, yendr2 = 2014, ybgnt = -9999, ybgno = 1955, yendo = 2020, ytrna = 1961, ytrnb = 2021, dytrn = 1, mtrns = 1, cbias = True, fodir = varsrv.datadirname()+'/TSE-C/input/', fbias0 = '/data38/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fbtrn0 = '/data38/theme-C/usijimay/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2030_r1961-2020.', fdanm0 = '/data38/theme-C/usijimay/TSE-C/IntVrb/EMS09_1855-2025_r1961-2020/', fnameice = '', fnameptb = '', sstmin = -1.85, mf = -0.0543, delty = -9999, clp = True, lpt = 'butter', order=1, coy = 10., cip = False):


    if os.path.isdir(fodir+dirname) == False:
        os.makedirs(fodir+dirname)

    if fnameptb == '':
        fnameptb = varsrv.datadirname()+'/TSE-C/perturb/sst-glb-perturb.YYYY.dat'

    lon, lat, depth, tc = rts.ReadProjClim(ybgnr, yendr, varname = 'thetao', version=73, cptn = True, cmg = True, cout = True)
    lon, lat, depth, sc = rts.ReadProjClim(ybgnr, yendr, varname = 'so', version=73, cptn = True, cmg = True, cout = True)
    if cbias:
        msk = rm.read_mskB()[:52] 
        ftbias = fbias0.replace('@v@', 't')
        nc = netCDF4.Dataset(ftbias, 'r')
        tb = nc.variables['thetao'][:]
        tb = vf.vfill(tb, lon, lat, msk)  
        fsbias = fbias0.replace('@v@', 's')    
        nc = netCDF4.Dataset(fsbias, 'r')
        sb = nc.variables['so'][:]
        sb = vf.vfill(sb, lon, lat, msk)  

        tcbst = cb.clmbst4d(tc+tb) 
        scbst = cb.clmbst4d(sc+sb) 
    else:
        tcbst = cb.clmbst4d(tc) 
        scbst = cb.clmbst4d(sc) 

    dtc = np.ma.vstack(((tcbst-tc)[-1:], tcbst-tc, (tcbst-tc)[:1]))
    dsc = np.ma.vstack(((scbst-sc)[-1:], scbst-sc, (scbst-sc)[:1]))

    msk = rm.read_mskB()[0] 
    

    if ytrnb+dytrn+int((mtrns+10)/12) >= ybgn:
        lon, lat, sico = rs.read_COBESST2(ybgn-1, ytrnb+dytrn+int((mtrns+10)/12)-1, filename = fnameice, varname = 'siconc')
        sico = vf.vfill(sico, lon, lat, msk)  


    taa, saa, tpa, ipa = ReadAnomDataSsps(fdanm0, fnameptb, ybgn-1, ytrna, ytrnb, dytrn, mtrns, ybgnr=ybgnr, yendr=yendr, ybgnt=ybgnt, cip = cip)
    tta = ReadDataHst(fbtrn0.replace('varname', 'thetao'), 'thetao', np.maximum(ybgn-1, 1850))
    sta = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', np.maximum(ybgn-1, 1850))
    ica = ReadIceDataSsps(model, scenario, esms, fnameice, ybgn-1, ytrna, ytrnb, dytrn, mtrns, tta[:,0]+taa[:,0]+dtc[1:-1,0], ybgnr = ybgnr2, yendr = yendr2, ybgnt = ybgnt, clp = clp, lpt = lpt, order=order, coy = coy)


    tab, sab, tpb, ipb = ReadAnomDataSsps(fdanm0, fnameptb, ybgn, ytrna, ytrnb, dytrn, mtrns, ybgnr=ybgnr, yendr=yendr, ybgnt=ybgnt, cip = cip)
    ttb = ReadDataHst(fbtrn0.replace('varname', 'thetao'), 'thetao', np.maximum(ybgn, 1850))
    stb = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', np.maximum(ybgn, 1850))
    icb = ReadIceDataSsps(model, scenario, esms, fnameice, ybgn, ytrna, ytrnb, dytrn, mtrns, tta[:,0]+taa[:,0]+dtc[1:-1,0], ybgnr = ybgnr2, yendr = yendr2, ybgnt = ybgnt, clp = clp, lpt = lpt, order=order, coy = coy)

    
    for year in range(ybgn, yend+1):        
        print(year)
        tac, sac, tpc, ipc = ReadAnomDataSsps(fdanm0, fnameptb, year+1, ytrna, ytrnb, dytrn, mtrns, ybgnr=ybgnr, yendr=yendr, ybgnt=ybgnt, cip = cip)            
        ttc = ReadDataHst(fbtrn0.replace('varname', 'thetao'), 'thetao', np.minimum(year+1, 2100))
        stc = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', np.minimum(year+1, 2100))
        icc = ReadIceDataSsps(model, scenario, esms, fnameice, np.minimum(year+1, 2100), ytrna, ytrnb, dytrn, mtrns, tta[:,0]+taa[:,0]+dtc[1:-1,0], ybgnr = ybgnr2, yendr = yendr2, ybgnt = ybgnt, clp = clp, lpt = lpt, order=order, coy = coy)

        t = np.ma.vstack((taa[-1:]+tta[-1:], tab+ttb, tac[:1]+ttc[:1])) + dtc
        s = np.ma.vstack((saa[-1:]+sta[-1:], sab+stb, sac[:1]+stc[:1])) + dsc
        sio = np.ma.vstack((ica[-1:], icb, icc[:1]))   
        tp = np.ma.vstack((tpa[-1:], tpb, tpc[:1])) 
        ip = np.ma.vstack((ipa[-1:], ipb, ipc[:1]))                 

        tp = vf.vfill(tp, lon, lat, msk)  
        ip = vf.vfill(ip, lon, lat, msk)  

        sst = t[:,0]
        sss = s[:,0]
        sstptb = sst[:,np.newaxis] + tp
        sicptb = sio[:,np.newaxis] + ip
        # sst[sst < sstmin] = sstmin
        # sst[(sst.data<sstmin)*(msk==1)] = sstmin
        sstmin = mf * sss.data
        sstptbmin = np.tile(sstmin[:,np.newaxis], (1,50,1,1))
        sst[(sst.data<sstmin)*(msk==1)] = sstmin[(sst.data<sstmin)*(msk==1)]
        sst[(sio.data>0.99)*(msk==1)] = sstmin[(sio.data>0.99)*(msk==1)]

        sstptb[(sstptb.data<sstptbmin)*(msk==1)] = sstptbmin[(sstptb.data<sstptbmin)*(msk==1)]
        sstptb[(sicptb.data>0.99)*(msk==1)] = sstptbmin[(sicptb.data>0.99)*(msk==1)]        

        tp = sstptb - sst[:,np.newaxis]
        tp[(sicptb.data>0.)*(msk==1)] = 0.
        t[:,0] = sst

        # sst = t[:,0]
        # # sst[sst < sstmin] = sstmin
        # sst[(sst.data<sstmin)*(msk==1)] = sstmin
        # t[:,0] = sst        

        go.grbts(fodir+dirname+'/ProjD-7.5_1x1_'+str(year)+'.grb2', year, lon, lat, depth, t, s)        
        go.grbsi(fodir+dirname+'/cobe-sic2_1x1_'+str(year)+'.grb2', year, lon, lat, sio)     
        go.grbptb(fodir+dirname+'/cobe-sst2_ptb_1x1_'+str(year)+'.grb2', year, lon, lat, tp, kpara =1, prec=0.001)        
        go.grbptb(fodir+dirname+'/cobe-sic2_ptb_1x1_'+str(year)+'.grb2', year, lon, lat, ip, kpara = 191, prec=0.01)        

        taa = tab.copy()
        saa = sab.copy()
        ica = icb.copy()
        tpa = tpb.copy()
        ipa = ipb.copy()

        tab = tac.copy()
        sab = sac.copy()
        icb = icc.copy()
        tpb = tpc.copy()
        ipb = ipc.copy()



def yassp(year, ybgnr = 1961, yendr = 2020, ytrnb = 2021, ybgnt = -9999, yendt = -9999):
    
    if (ybgnt == -9999)*(yendt == -9999):
        sys.exit('set ybgnt or yendt')
    elif (ybgnt != -9999)*(yendt != -9999):
        sys.exit('choose ybgnt or yendt')


    if year < ytrnb:
        yeara = ybgnr + np.mod(year-ybgn, yendr-ybgnr+1)
    elif year < ytrnb+(yendr-ybgnt+1):
        yeara = year-ytrnb+ybgnt
    else:
        yeara = ybgnr + np.mod(year-(yendr-ybgnt+1+ytrnb), yendr-ybgnr+1)

    return yeara

    


def read_ptb_dev(filename, npin = 101, npout = 50, cdev = True, cip = True):
    import pygrib
    grbf = pygrib.open(filename)
    nadd = 0
    if cdev:
        nadd += 1
    for m in range(12):        
        if cdev:
            tp0 = grbf.message(2*m*npin+1).data()[0]
            if cip:
                ip0 = grbf.message(2*m*npin+2).data()[0]
        for n in range(50):
            tpn = grbf.message(2*m*npin+2*(n+nadd)+1).data()[0]
            if cip:
                ipn = grbf.message(2*m*npin+2*(n+nadd)+2).data()[0]
            if n == 0:
                tpm = tpn[np.newaxis].copy()
                if cip:
                    ipm = ipn[np.newaxis].copy()
            else:
                tpm = np.ma.vstack((tpm, tpn[np.newaxis]))
                if cip:
                    ipm = np.ma.vstack((ipm, ipn[np.newaxis]))
        
        if cdev:
            tpm = tpm - tp0
            if cip:
                ipm = ipm - ip0
        if m == 0:
            tp = tpm[np.newaxis]
            if cip:
                ip = ipm[np.newaxis]
        else:
            tp = np.ma.vstack((tp, tpm[np.newaxis]))
            if cip:
                ip = np.ma.vstack((ip, ipm[np.newaxis]))

    if cip == False:
        ip = np.zeros_like(tp)
        ip[tp.mask] = tp.data[tp.mask]
        ip = np.ma.masked_array(ip, mask = tp.mask)

    return tp, ip


# def read_ptb_dev(filename, npin = 101, npout = 50, cdev = True):
#     import pygrib
#     grbf = pygrib.open(filename)
#     nadd = 0
#     if cdev:
#         nadd += 1
#     for m in range(12):        
#         if cdev:
#             tp0 = grbf.message(2*m*npin+1).data()[0]
#             ip0 = grbf.message(2*m*npin+2).data()[0]
#         for n in range(50):
#             tpn = grbf.message(2*m*npin+2*(n+nadd)+1).data()[0]
#             ipn = grbf.message(2*m*npin+2*(n+nadd)+2).data()[0]
#             if n == 0:
#                 tpm = tpn[np.newaxis].copy()
#                 ipm = ipn[np.newaxis].copy()
#             else:
#                 tpm = np.ma.vstack((tpm, tpn[np.newaxis]))
#                 ipm = np.ma.vstack((ipm, ipn[np.newaxis]))
        
#         if cdev:
#             tpm = tpm - tp0
#             ipm = ipm - ip0
#         if m == 0:
#             tp = tpm[np.newaxis]
#             ip = ipm[np.newaxis]
#         else:
#             tp = np.ma.vstack((tp, tpm[np.newaxis]))
#             ip = np.ma.vstack((ip, ipm[np.newaxis]))

#     return tp, ip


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

def ReadDataSpnPtb(fnameptb, year, ytrna, ytrnb, dytrn, mtrns, cip = False):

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

        tpa, ipa = read_ptb_dev(fnameptb.replace('YYYY', str(yeara)), cip = cip)
        tpb, ipb = read_ptb_dev(fnameptb.replace('YYYY', str(yearb)), cip = cip)
        tp = (da*tpa.T + db*tpb.T).T
        ip = (da*ipa.T + db*ipb.T).T
    else:
        tp, ip = read_ptb_dev(fnameptb.replace('YYYY', str(year)), cip = cip)

    return tp, ip

def icetrn(sica, sicb, year, ybgno, dytrn, mtrns):

    dy = year-ybgno    
    da = (12*dy+1.5+np.arange(12)-mtrns)/(12*dytrn)
    da = np.maximum(np.minimum(da, 1.), 0.)
    db = 1-da        
    ice = (da*sica.T + db*sicb.T).T

    return ice

def ReadAnomDataSsps(fdanm0, fnameptb, year, ytrna, ytrnb, dytrn, mtrns, ybgnr = 1961, yendr = 2020, ybgnt = 1961, cip = False):

    if year < ytrnb:
        print(year)
        ta = ReadDataHst(fdanm0+'ptempa.', 'thetao', year)
        sa = ReadDataHst(fdanm0+'sala.', 'so', year)
        tp, ip = read_ptb_dev(fnameptb.replace('YYYY', str(year)), cip = cip)
    # elif year <= ytrnb+dytrn:
    elif year <= ytrnb+dytrn+int((mtrns+10)/12)-1:
        # yeara = ya(year, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt)    
        print(year, ybgnt+ytrna-ybgnr, ytrnb)
        ta = ReadDataSpn(fdanm0+'ptempa.', 'thetao', year, ybgnt+ytrna-ybgnr, ytrnb, dytrn, mtrns)
        sa = ReadDataSpn(fdanm0+'sala.', 'so', year, ybgnt+ytrna-ybgnr, ytrnb, dytrn, mtrns)
        tp, ip = ReadDataSpnPtb(fnameptb, year, ybgnt+ytrna-ybgnr, ytrnb, dytrn, mtrns, cip = cip)
    else:
        yeara = yassp(year, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, ytrnb = ytrnb)        
        print(yeara, ytrna, ytrnb)
        ta = ReadDataSpn(fdanm0+'ptempa.', 'thetao', yeara, ytrna, ytrnb, dytrn, mtrns)
        sa = ReadDataSpn(fdanm0+'sala.', 'so', yeara, ytrna, ytrnb, dytrn, mtrns)
        tp, ip = ReadDataSpnPtb(fnameptb, yeara, ytrna, ytrnb, dytrn, mtrns, cip = cip)

    return ta, sa, tp, ip

def ReadIceDataSsps(model, scenario, esms, fnameice, year, ytrna, ytrnb, dytrn, mtrns, sst, ybgnr = 1995, yendr = 2014, ybgnt = 1961, clp = True, lpt = 'butter', order=1, coy = 10):
    if year < ytrnb:
        print(year)
        lon, lat, sic = rs.read_COBESST2(year, year, filename = fnameice, varname = 'siconc', cmg = True)
        sic = sic[0]
    # elif year <= ytrnb+dytrn:
    elif year <= ytrnb+dytrn+int((mtrns+10)/12)-1:
        # yeara = ya(year, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt)    
        print(ytrnb, year, ytrnb+dytrn+int((mtrns+10)/12)-1)
        lon, lat, sica = rs.read_COBESST2(year, year, filename = fnameice, varname = 'siconc', cmg = True)
        sica = sica[0]
        fbase = sics.outputbase(model, scenario, esms, 'siconc', ybgnr, yendr, clp = clp, lpt = lpt, order = order, coy = coy) 
        lon, lat, sicb = sics.read_clm(model, scenario, esms, year, ybgnr2 = ybgnr, yendr2 = yendr, clp = clp, lpt = lpt, order = order, coy = coy) 
        a1, a0, c1, c0 = sics.read_cef(model, scenario, esms, year, ybgnr2 = ybgnr, yendr2 = yendr, clp = clp, lpt = lpt, order = order, coy = coy) 
        sicbn = sics.sst2sic(sst[:,90:], a1, a0, c1, c0, a1+c1)                        
        sicb[:,90:] = sicbn
        sic = icetrn(sica, sicb, year, ytrnb, dytrn, mtrns)
    else:
        print(year)
        fbase = sics.outputbase(model, scenario, esms, 'siconc', ybgnr, yendr, clp = clp, lpt = lpt, order = order, coy = coy) 
        lon, lat, sic = sics.read_clm(model, scenario, esms, year, ybgnr2 = ybgnr, yendr2 = yendr, clp = clp, lpt = lpt, order = order, coy = coy) 
        a1, a0, c1, c0 = sics.read_cef(model, scenario, esms, year, ybgnr2 = ybgnr, yendr2 = yendr, clp = clp, lpt = lpt, order = order, coy = coy) 
        sicn = sics.sst2sic(sst[:,90:], a1, a0, c1, c0, a1+c1)                        
        sic[:,90:] = sicn

    return sic

    
# if __name__ == '__main__':
#     for varname in varnames:
#         main(varname, ybgn, yend)


