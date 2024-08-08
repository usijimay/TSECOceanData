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
sys.path.append(tsdir+"../obs")
import obs.read_sst_module as rs
import obs.read_ts_module as rts
import obs.read_ptb_module as rp
sys.path.append(tsdir+"../potential_temperature")
import potential_temperature.theta as pt
sys.path.append(tsdir+"../machine")
import varsrv
    

# ybgn = 1958; yend = 2020
# varnames = ['thetao', 'so']
# cbias = True
# dirname = 'PAST_BIAS/FORA-Proj_test'
# ybgnr = 1961; yendr = 2020
# dirname = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_mod'; ybgn = 1961; yend = 2020
dirname = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_mod'
dirname = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_mod_20240119'
dirname = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_mod_20240124'
# dirname = 'PAST_BIAS/FORA-Proj_6120_5525_dy1_test'
# ybgn = 1990; yend = 2020
# ybgn = 1961; yend = 1989
# ybgn = 1961; yend = 2020
ybgn = 1962; yend = 2020


def hst_tssiptb_cbst(dirname, ybgn, yend, ybgnr = 1961, yendr = 2020, cbias = True, fodir = varsrv.datadirname()+'/TSE-C/input/', fbias0 = '/data16/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fnameice = '', fnameptb = '', mf = -0.0543, nf = -0.000759, cbcef = False, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


    
    if os.path.isdir(fodir+dirname) == False:
        os.makedirs(fodir+dirname)

    renew0 = renew
    ccp00 = ccp0
    clnk0 = clnk
    fbases = ['/ProjD-7.5_1x1_', '/cobe-sic2_1x1_', '/cobe-sst2_ptb_1x1_', '/cobe-sic2_ptb_1x1_']
    for year in range(ybgn, yend+1):
        for fbase in fbases:
            outputfile = fodir + dirname + fbase + str(year) + '.grb2'
            if os.path.isfile(outputfile) == False:
                renew0 = True
            inputfile = outputfile.replace(varsrv.datausername(), user0)            
            if os.path.isfile(inputfile) == False:
                ccp00 = False
                clnk0 = False            

                
    # if fnameptb == '':
    #     fnameptb = varsrv.datadirname()+'/TSE-C/perturb/sst-glb-perturb.YYYY.nc'

    if renew0:
        if ccp00 or clnk0:
            for year in range(ybgn, yend+1):
                for fbase in fbases:
                    outputfile = fodir + dirname + fbase + str(year) + '.grb2'    
                    inputfile = outputfile.replace(varsrv.datausername(), user0)                            
                    if os.path.isfile(outputfile):
                        subprocess.run('rm '+outputfile, shell=True)  
                    if ccp00:
                        subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
                    else:
                        subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
        else:                
            lon, lat, depth, tc = rts.ReadProjClim(ybgnr, yendr, varname = 'thetao', version=73, cptn = True, cmg = True, cout = True)
            lon, lat, depth, sc = rts.ReadProjClim(ybgnr, yendr, varname = 'so', version=73, cptn = True, cmg = True, cout = True)

            if cbias:
                msk = rm.read_mskB()[:52]
                ftbias = fbias0.replace('@v@', 't')
                nc = netCDF4.Dataset(ftbias, 'r')
                tb = nc.variables['thetao'][:]
                tb = vf.vfill(tb, lon, lat, msk, expid = dirname)
                fsbias = fbias0.replace('@v@', 's')    
                nc = netCDF4.Dataset(fsbias, 'r')
                sb = nc.variables['so'][:]
                sb = vf.vfill(sb, lon, lat, msk, expid = dirname)  
                
                tcbst = cb.clmbst4d(tc+tb, expid = dirname) 
                scbst = cb.clmbst4d(sc+sb, expid = dirname) 
            else:
                tcbst = cb.clmbst4d(tc, expid = dirname) 
                scbst = cb.clmbst4d(sc, expid = dirname) 

            dtc = np.ma.vstack(((tcbst-tc)[-1:], tcbst-tc, (tcbst-tc)[:1]))
            dsc = np.ma.vstack(((scbst-sc)[-1:], scbst-sc, (scbst-sc)[:1]))

            rho0 = 1.036e3; grav = 9.81
            p0 = 1.e-4*(rho0*grav*depth[:,np.newaxis,np.newaxis]*np.ones_like(dtc))
            ptc = pt.PotTempUNESCO()

            if ybgn < 1956:
                sys.exit('ybgn < 1956 (ybgn = 1958 or ybgn = 1960 is recomended)')
            if yend > 2021:
                sys.exit('yend > 2021 (yend = 2020 is recomended)')

            msk = rm.read_mskB()[:52]
            lon, lat, sic = rs.read_COBESST2(ybgn-1, yend+1, filename = fnameice, varname = 'siconc', cmg = True)    
            # sic = vf.vfill(sic, lon, lat, msk[0], expid = dirname)  
    
            lon, lat, depth, taa = rts.ReadProj(ybgn-1, ybgn-1, varname = 'thetao', version=73, cptn = True, cmg = True)
            lon, lat, depth, saa = rts.ReadProj(ybgn-1, ybgn-1, varname = 'so', version=73, cptn = True, cmg = True)
            lon, lat, depth, tab = rts.ReadProj(ybgn, ybgn, varname = 'thetao', version=73, cptn = True, cmg = True)
            lon, lat, depth, sab = rts.ReadProj(ybgn, ybgn, varname = 'so', version=73, cptn = True, cmg = True)        
            tpa, ipa = read_ptb_dev(ybgn-1, fnameptb, cmg = True)
            tpb, ipb = read_ptb_dev(ybgn, fnameptb, cmg = True)
            for year in range(ybgn, yend+1):        
                # print(year)
                lon, lat, depth, tac = rts.ReadProj(year+1, year+1, varname = 'thetao', version=73, cptn = True, cmg = True)
                lon, lat, depth, sac = rts.ReadProj(year+1, year+1, varname = 'so', version=73, cptn = True, cmg = True)
                tpc, ipc = read_ptb_dev(year+1, fnameptb, cmg = True)
                
                t = np.ma.vstack((taa[0,-1:], tab[0], tac[0,:1])) + dtc
                s = np.ma.vstack((saa[0,-1:], sab[0], sac[0,:1])) + dsc        
                sio = np.ma.vstack((sic[year-ybgn,-1:],sic[year-ybgn+1],sic[year-ybgn+2,:1]))
                tp = np.ma.vstack((tpa[-1:], tpb, tpc[:1])) 
                ip = np.ma.vstack((ipa[-1:], ipb, ipc[:1])) 
                
                # tp = vf.vfill(tp, lon, lat, msk[0], expid = dirname)  
                # ip = vf.vfill(ip, lon, lat, msk[0], expid = dirname)  
                
                sst = t[:,0]
                sss = s[:,0]
                sstptb = sst[:,np.newaxis] + tp
                sicptb = sio[:,np.newaxis] + ip
                # sst[sst < sstmin] = sstmin
                # sst[(sst.data<sstmin)*(msk==1)] = sstmin
                # sstmin = mf * sss.data
                # tmin = mf * sss.data - 
                tmin = ptc.t2pott(mf*s.data-nf*depth[:,np.newaxis,np.newaxis], s.data, p0)
                sstmin = tmin[:,0]
                

                sstptbmin = np.tile(sstmin[:,np.newaxis], (1,50,1,1))
                sst[(sst.data<sstmin)*(msk[0]==1)] = sstmin[(sst.data<sstmin)*(msk[0]==1)]
                sst[(sio.data>0.99)*(msk[0]==1)] = sstmin[(sio.data>0.99)*(msk[0]==1)]
                
                sstptb[(sstptb.data<sstptbmin)*(msk[0]==1)] = sstptbmin[(sstptb.data<sstptbmin)*(msk[0]==1)]
                sstptb[(sicptb.data>0.99)*(msk[0]==1)] = sstptbmin[(sicptb.data>0.99)*(msk[0]==1)]        
                sicptb[(sicptb.data>0.99)*(msk[0]==1)] = 1.0
                sicptb[(sicptb.data<0.)*(msk[0]==1)] = 0.
                
                tp = sstptb - sst[:,np.newaxis]
                # tp[(sicptb.data>0.)*(msk[0]==1)] = 0.
                ip = sicptb - sio[:,np.newaxis]
                
                t[(t.data<tmin)*(msk==1)] = tmin[(t.data<tmin)*(msk==1)]
                t[:,0] = sst

                for fbase in fbases:
                    outputfile = fodir + dirname + fbase + str(year) + '.grb2'
                    inputfile = outputfile.replace(varsrv.datausername(), user0)
                    if renew or (os.path.isfile(outputfile) == False):
                        if os.path.isfile(outputfile):
                            subprocess.run('rm '+outputfile, shell=True)
                        if os.path.isfile(inputfile) * ccp0:
                            subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
                        else:
                            if os.path.isfile(inputfile) * clnk:
                                subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)                                
                            else:
                                if '/ProjD-7.5_1x1_' in outputfile:
                                    go.grbts(outputfile, year, lon, lat, depth, t, s)
                                if '/cobe-sic2_1x1_' in outputfile:                                    
                                    go.grbsi(outputfile, year, lon, lat, sio)                    
                                if '/cobe-sst2_ptb_1x1_' in outputfile:                                    
                                    go.grbptb(outputfile, year, lon, lat, tp, kpara =1, prec=0.001)
                                if '/cobe-sic2_ptb_1x1_' in outputfile:                                    
                                    go.grbptb(outputfile, year, lon, lat, ip, kpara = 191, prec=0.01)                                            
                
                # go.grbts(fodir+dirname+'/ProjD-7.5_1x1_'+str(year)+'.grb2', year, lon, lat, depth, t, s)        
                # go.grbsi(fodir+dirname+'/cobe-sic2_1x1_'+str(year)+'.grb2', year, lon, lat, sio)     
                # go.grbptb(fodir+dirname+'/cobe-sst2_ptb_1x1_'+str(year)+'.grb2', year, lon, lat, tp, kpara =1, prec=0.001)        
                # go.grbptb(fodir+dirname+'/cobe-sic2_ptb_1x1_'+str(year)+'.grb2', year, lon, lat, ip, kpara = 191, prec=0.01)        
                
                taa = tab.copy()
                saa = sab.copy()
                tab = tac.copy()
                sab = sac.copy()
                tpa = tpb.copy()
                ipa = ipb.copy()
                tpb = tpc.copy()
                ipb = ipc.copy()
                
                

def hst_tssiptb(dirname, ybgn, yend, ybgnr = 1961, yendr = 2020, cbias = True, fbias0 = '', ctbst = False, renew = False):
    
    hst_ts_cbst(dirname, ybgn, yend, ybgnr, yendr, cbias = cbias)
    hst_si(dirname, ybgn, yend)
    hst_ptb(dirname, ybgn, yend)    


def hst_ts_cbst(dirname, ybgn, yend, ybgnr, yendr, cbias = True, fodir = varsrv.datadirname()+'/TSE-C/input/', fbias0 = '/data16/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', sstmin = -1.85, renew = False):


    if os.path.isdir(fodir+dirname) == False:
        os.makedirs(fodir+dirname)

    lon, lat, depth, tc = rts.ReadProjClim(ybgnr, yendr, varname = 'thetao', version=73, cptn = True, cmg = True, cout = True)
    lon, lat, depth, sc = rts.ReadProjClim(ybgnr, yendr, varname = 'so', version=73, cptn = True, cmg = True, cout = True)
    if cbias:
        msk = rm.read_mskB()[:52] 
        ftbias = fbias0.replace('@v@', 't')
        nc = netCDF4.Dataset(ftbias, 'r')
        tb = nc.variables['thetao'][:]
        tb = vf.vfill(tb, lon, lat, msk, expid = dirname)  
        fsbias = fbias0.replace('@v@', 's')    
        nc = netCDF4.Dataset(fsbias, 'r')
        sb = nc.variables['so'][:]
        sb = vf.vfill(sb, lon, lat, msk, expid = dirname)  

        tcbst = cb.clmbst4d(tc+tb, expid = dirname) 
        scbst = cb.clmbst4d(sc+sb, expid = dirname) 
    else:
        tcbst = cb.clmbst4d(tc, expid = dirname) 
        scbst = cb.clmbst4d(sc, expid = dirname) 

    dtc = np.ma.vstack(((tcbst-tc)[-1:], tcbst-tc, (tcbst-tc)[:1]))
    dsc = np.ma.vstack(((scbst-sc)[-1:], scbst-sc, (scbst-sc)[:1]))
    if ybgn < 1956:
        sys.exit('ybgn < 1956 (ybgn = 1958 or ybgn = 1960 is recomended)')
    if yend > 2021:
        sys.exit('yend > 2021 (yend = 2020 is recomended)')

    lon, lat, depth, taa = rts.ReadProj(ybgn-1, ybgn-1, varname = 'thetao', version=73, cptn = True, cmg = True)
    lon, lat, depth, saa = rts.ReadProj(ybgn-1, ybgn-1, varname = 'so', version=73, cptn = True, cmg = True)
    lon, lat, depth, tab = rts.ReadProj(ybgn, ybgn, varname = 'thetao', version=73, cptn = True, cmg = True)
    lon, lat, depth, sab = rts.ReadProj(ybgn, ybgn, varname = 'so', version=73, cptn = True, cmg = True)        
    for year in range(ybgn, yend+1):        
        # print(year)
        lon, lat, depth, tac = rts.ReadProj(year+1, year+1, varname = 'thetao', version=73, cptn = True, cmg = True)
        lon, lat, depth, sac = rts.ReadProj(year+1, year+1, varname = 'so', version=73, cptn = True, cmg = True)

        t = np.ma.vstack((taa[0,-1:], tab[0], tac[0,:1])) + dtc
        s = np.ma.vstack((saa[0,-1:], sab[0], sac[0,:1])) + dsc        
        
        go.grbts(fodir+dirname+'/ProjD-7.5_1x1_'+str(year)+'.grb2', year, lon, lat, depth, t, s)        

        taa = tab.copy()
        saa = sab.copy()
        tab = tac.copy()
        sab = sac.copy()

def hst_sss_cbst(dirname, ybgn, yend, ybgnr, yendr, cbias = True, fodir = varsrv.datadirname()+'/TSE-C/input/', fbias0 = '/data16/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


    if os.path.isdir(fodir+dirname) == False:
        os.makedirs(fodir+dirname)

    renew0 = renew
    ccp00 = ccp0
    clnk0 = clnk
    for year in range(ybgn, yend+1):
        outputfile = fodir+dirname+'/ProjD-7.5_sss_1x1.'+str(year)
        if os.path.isfile(outputfile) == False:
            renew0 = True
        inputfile = outputfile.replace(varsrv.datausername(), user0)            
        if os.path.isfile(inputfile) == False:
            ccp00 = False
            clnk0 = False            

    if renew0:
        if ccp00 or clnk0:
            for year in range(ybgn, yend+1):
                outputfile = fodir+dirname+'/ProjD-7.5_sss_1x1.'+str(year)                
                inputfile = outputfile.replace(varsrv.datausername(), user0)                            
                if os.path.isfile(outputfile):
                    subprocess.run('rm '+outputfile, shell=True)  
                if ccp00:
                    subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
                else:
                    subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
        else:                                    
            lon, lat, depth, sc = rts.ReadProjClim(ybgnr, yendr, varname = 'so', version=73, cptn = True, cmg = True, cout = True)
            if cbias:
                msk = rm.read_mskB()[:52] 
                fsbias = fbias0.replace('@v@', 's')    
                nc = netCDF4.Dataset(fsbias, 'r')
                sb = nc.variables['so'][:]
                sb = vf.vfill(sb, lon, lat, msk, expid = dirname)  

                scbst = cb.clmbst4d(sc+sb, expid = dirname) 
            else:
                scbst = cb.clmbst4d(sc, expid = dirname) 

            dsc = scbst[:,0]-sc[:,0]
            msk = rm.read_mskB()[0] 
            
            if ybgn < 1956:
                sys.exit('ybgn < 1956 (ybgn = 1958 or ybgn = 1960 is recomended)')
            if yend > 2021:
                sys.exit('yend > 2021 (yend = 2020 is recomended)')

            for year in range(ybgn, yend+1):        
                # print(year)
                lon, lat, depth, sa = rts.ReadProj(year, year, varname = 'so', version=73, cptn = True, cmg = True)
                sss = sa[0,:,0] + dsc
                sss = sss.data
                sss = msk * sss + (1-msk) * 1.e31
                outputfile = fodir+dirname+'/ProjD-7.5_sss_1x1.'+str(year)                
                inputfile = outputfile.replace(varsrv.datausername(), user0)
                if renew or (os.path.isfile(outputfile) == False):
                    if os.path.isfile(outputfile):
                        subprocess.run('rm '+outputfile, shell=True)
                    if os.path.isfile(inputfile) * ccp0:
                        subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
                    else:
                        if os.path.isfile(inputfile) * clnk:
                            subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)                                
                        else:
                            sss.reshape(-1).astype('<f').tofile(outputfile)                
                # sss.reshape(-1).astype('<f').tofile(fodir+dirname+'/ProjD-7.5_sss_1x1.'+str(year))


def hst_si(dirname, ybgn, yend, fnamei = '', varname = 'siconc', fodir = varsrv.datadirname()+'/TSE-C/input/', renew = False):

    if os.path.isdir(fodir+dirname) == False:
        os.makedirs(fodir+dirname)

    if ybgn < 1956:
        sys.exit('ybgn < 1956 (ybgn = 1958 or ybgn = 1960 is recomended)')
    if yend > 2021:
        sys.exit('yend > 2021 (yend = 2020  is recomended)')
    
    lon, lat, sic = rs.read_COBESST2(ybgn-1, yend+1, filename = fnamei, varname = varname)
    
    msk = rm.read_mskB()[0] 
    sic = vf.vfill(sic, lon, lat, msk, expid = dirname)  

    for year in range(ybgn, yend+1):
        sio = np.ma.vstack((sic[year-ybgn,-1:],sic[year-ybgn+1],sic[year-ybgn+2,:1]))
        go.grbsi(fodir+dirname+'/cobe-sic2_1x1_'+str(year)+'.grb2', year, lon, lat, sio)     

def hst_ptb(dirname, ybgn, yend, fnamei = '', fodir = varsrv.datadirname()+'/TSE-C/input/', renew = False):

    # if fnamei == '':
    #     fnamei = varsrv.datadirname()+'/TSE-C/perturb/sst-glb-perturb.YYYY.dat'

    if os.path.isdir(fodir+dirname) == False:
        os.makedirs(fodir+dirname)

    if ybgn < 1956:
        sys.exit('ybgn < 1956 (ybgn = 1958 or ybgn = 1960 is recomended)')
    if yend > 2021:
        sys.exit('yend > 2021 (yend = 2020  is recomended)')
    
    lon = np.arange(0.5, 360.5)
    lat = np.arange(-89.5, 90.5)

    
    msk = rm.read_mskB()[0] 
    tpa, ipa = read_ptb_dev(ybgn-1, fnamei)
    tpb, ipb = read_ptb_dev(ybgn, fnamei)

    for year in range(ybgn, yend+1):        
        # print(year)
        tpc, ipc = read_ptb_dev(year, fnamei)
        tp = np.ma.vstack((tpa[-1:], tpb, tpc[:1])) 
        ip = np.ma.vstack((ipa[-1:], ipb, ipc[:1])) 
        
        tp = vf.vfill(tp, lon, lat, msk, expid = dirname)  
        ip = vf.vfill(ip, lon, lat, msk, expid = dirname)  
        
        go.grbptb(fodir+dirname+'/cobe-sst2_ptb_1x1_'+str(year)+'.grb2', year, lon, lat, tp, kpara =1, prec=0.001)        
        go.grbptb(fodir+dirname+'/cobe-sic2_ptb_1x1_'+str(year)+'.grb2', year, lon, lat, ip, kpara = 191, prec=0.01)        

        tpa = tpb.copy()
        ipa = ipb.copy()
        tpb = tpc.copy()
        ipb = ipc.copy()


def read_ptb_dev(year, filename, npin = 101, npout = 50, cdev = True, dtype = 'nc', cmg = True):

    if dtype == 'nc':
        lon, lat, num, tps = rp.read_d4pdfptb(year, year, filename = filename, varname = 'tos', cmg = cmg)
        lon, lat, num, ips = rp.read_d4pdfptb(year, year, filename = filename, varname = 'siconc', cmg = cmg)
        if cdev:
            tp = tps[0,:,1:npout+1]-tps[0,:,:1]
            ip = ips[0,:,1:npout+1]-ips[0,:,:1]
        else:
            tp = tps[0,:,:npout]
            ip = ips[0,:,:npout]
        
    else:
        import pygrib
        grbf = pygrib.open(filename.replace('YYYY', str(year)))
        nadd = 0
        if cdev:
            nadd += 1
        for m in range(12):        
            if cdev:
                tp0 = grbf.message(2*m*npin+1).data()[0]
                ip0 = grbf.message(2*m*npin+2).data()[0]
            for n in range(npout):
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


# def hst_ts_tbst(model, ybgn, yend, fbclm0 = '/data16/theme-C/usijimay/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2030_r1961-2020.', fdanm0 = '/data16/theme-C/usijimay/TSE-C/IntVrb/EMS09_1855-2030/', cbias = True, fbias0 = '/data16/theme-C/usijimay/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016'):

#     lon = np.arange(0.5, 360.5)
#     lat = np.arange(-89.5, 90.5)
#     depth = o2m.depthm()

#     msk = rm.read_mskB()[:52] 
#     fbtanm = fdanm0 + 'ptempa.'
#     fsbanm = fdanm0 + 'sala.'

#     if cbias:
#         ftbias = fbias0.replace('@v@', 't')
#         nc = netCDF4.Dataset(ftbias, 'r')
#         tb = nc.variables['thetao'][:]
#         tb = vfill.vfill4(tb, lon, lat, msk)  
#         fsbias = fbias0.replace('@v@', 's')    
#         nc = netCDF4.Dataset(fsbias, 'r')
#         sb = nc.variables['so'][:]
#         sb = vfill.vfill4(sb, lon, lat, msk)  

#     fodir = varsrv.datadirname()+'/TSE-C/input/'+model+'/'
#     if os.path.isdir(fodir) == False:
#         os.makedirs(fodir)



#     for varname in ['thetao', 'so']:
#         if os.path.isfile(fbase0.replace('varname', varname)+str(ybgn-1)):
#             varca = ReadDataHst(fbase0.replace('varname', varname), varname, ybgn-1)  
#         else:
#             varca = ReadDataHst(fbase0.replace('varname', varname), varname, ybgn)  
#         varca = cb.clmbst4d(varca)          
#         if os.path.isfile(fbanm0+str(ybgn-1)):
#             varaa = ReadDataHst(fbanm0, varname, ybgn-1)
#         else:
#             varaa = ReadDataHst(fbanm0, varname, ybgn)

#         varcb = ReadDataHst(fbase0.replace('varname', varname), varname, ybgn)  
#         varcb = cb.clmbst4d(varcb)          
#         varab = ReadDataHst(fbanm0, varname, ybgn)
#         if varname == 'thetao':
#             tca = varca.copy()
#             tcb = varcb.copy()
#             taa = varaa.copy()
#             tab = varab.copy()
#         else:
#             sca = varca.copy()
#             scb = varcb.copy()
#             saa = varaa.copy()
#             sab = varab.copy()        

#     for year in range(ybgn, yend+1):
#         print(year)
#         for varname in ['thetao', 'so']:        
#             if os.path.isfile(fbase0.replace('varname', varname)+str(year+1)):
#                 varcc = ReadDataHst(fbase0.replace('varname', varname), varname, year+1)  
#             else:
#                 varcc = ReadDataHst(fbase0.replace('varname', varname), varname, year)  
#             varcc = cb.clmbst4d(varcc)          

#             if os.path.isfile(fbanm0+str(year+1)):
#                 varac = ReadDataHst(fbanm0, varname, year+1)
#             else:
#                 varac = ReadDataHst(fbanm0, varname, year)  

#             if varname == 'thetao':
#                 tcc = varcc.copy()
#                 tac = varac.copy()
#             else:
#                 scc = varcc.copy()
#                 sac = varac.copy()        

#         t = np.ma.concatenate([tca[-1:]+taa[-1:], tcb+tab, tcc[:1]+tac[:1]], axis=0)
#         s = np.ma.concatenate([sca[-1:]+saa[-1:], scb+sab, scc[:1]+sac[:1]], axis=0)
            
#         if varname == 'thetao':
#             outputfile = fodir + 'ptempa.'+str(year)
#         else:
#             outputfile = fodir + 'sala.'+str(year)

#         ncw.write_woa1x1_4d('./tmp.nc', np.arange(14), depth, lon, lat, var, varname)  
#         go.grb5d(outputfile, np.ma.array([t,s]))
        
#         tca = tcb.copy()
#         tcb = tcc.copy()
#         taa = tab.copy()
#         tab = tac.copy()
#         sca = scb.copy()
#         scb = scc.copy()
#         saa = sab.copy()
#         sab = sac.copy()
        

def ReadDataHst(fbase0, varname, year):

    nc = netCDF4.Dataset(fbase0+str(year), 'r')
    var0 = nc.variables[varname][:]
    nc.close()

    return var0

    
# if __name__ == '__main__':
#     for varname in varnames:
#         main(varname, ybgn, yend)

# hst_tssiptb_cbst(dirname, ybgn, yend)
