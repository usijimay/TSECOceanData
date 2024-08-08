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
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw

# ybgn = 1958; yend = 2020
# varnames = ['thetao', 'so']
# cbias = True
# dirname = 'PAST_BIAS/FORA-Proj_test'

# ybgnr = 1961; yendr = 2020

# dirname = 'SPN_BIAS/FORA-Proj_6120'; ybgn = 1850; yend = 1957; ybgnr = 1961; yendr = 2020; ybgnt = -9999; yendt = 1957; ytrna = 1958: ytrnb = 2018
# dirname = 'SPN_BIAS/FORA-Proj_5514'; ybgn = 1850; yend = 1957; ybgnr = 1955; yendr = 2014; ybgnt = 1850; yendt = -9999; ytrna = 1955: ytrnb = 2015
# spn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, yendt = yendt, ytrna = ytrna, ytrnb = ytrnb)
# dirname = 'SPN_BIAS/FORA-Proj_6120_5525_dy1'; ybgn = 1845; yend = 1961; ybgnr = 1961; yendr = 2020; ybgnt =1961; yendt = -9999; ytrna = 1961; ytrnb = 2021; ybgno = 9999; dytrn = 1; mtrns = 1
# fbtrn0 = '/data38/theme-C/usijimay/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'
# fdanm0 = '/data38/theme-C/usijimay/TSE-C/IntVrb/EMS09_1855-2025/'
# spn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, yendt = yendt, ybgno = ybgno, ytrna = ytrna, ytrnb = ytrnb, dytrn=dytrn, mtrns = mtrns, fbtrn0=fbtrn0, fdanm0 = fdanm0)

def spn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = -9999, yendt = -9999, ybgno = 1961, yendo = 2020, ytrna = 1961, ytrnb = 2021, dytrn = 1, mtrns = 1, cbias = True, fodir = varsrv.datadirname()+'/TSE-C/input/', fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fbtrn0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.', fdanm0 = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2025_r1961-2020/', fnameice = '', fnameptb = '', sstmin = -1.85, mf = -0.0543, nf = -0.000759, cip = False, sityp = 'default', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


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
    #     # fnameptb = varsrv.datadirname()+'/TSE-C/perturb/sst-glb-perturb.YYYY.dat'
    #     fnameptb = varsrv.datadirname()+'/TSE-C/perturb/sst-glb-perturb.YYYY.dat'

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
            
            if yend > 2021:
                sys.exit('yend > 2021 (yend = 1957 or yend = 1959 is recomended)')            
            if ybgn > ybgno:
                sys.exit('ybgn > '+str(ybgno))

            msk = rm.read_mskB()[0] 
            # lon, lat, sic0 = rs.read_COBESST2_clim(1850, 1850, filename = fnameice, varname = 'siconc')
            # lon, lat, sic0 = rs.read_COBESST2_clim(1850, 1899, filename = fnameice, varname = 'siconc')
            lon, lat, sic0 = rs.read_COBESST2_clim(1850, 1899, filename = fnameice, varname = 'siconc', cmg = True)
            # sic0 = vf.vfill(sic0, lon, lat, msk)  
            if (yend+1 >= ybgno):
                lon, lat, sic = rs.read_COBESST2(ybgno, yend+1, filename = fnameice, varname = 'siconc', cmg = True)
                # sic = vf.vfill(sic, lon, lat, msk)  

            yaa = ya(ybgn-1, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
            taa = ReadDataSpn(fdanm0+'ptempa.', 'thetao', yaa, ytrna, ytrnb, dytrn, mtrns)
            saa = ReadDataSpn(fdanm0+'sala.', 'so', yaa, ytrna, ytrnb, dytrn, mtrns)
            ica = sic0.copy()
            tpa, ipa = ReadDataSpnPtb(fnameptb, yaa, ytrna, ytrnb, dytrn, mtrns, cip = cip, cmg = True)

            tta = ReadDataHst(fbtrn0.replace('varname', 'thetao'), 'thetao', np.maximum(ybgn-1, 1850))
            sta = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', np.maximum(ybgn-1, 1850))
 
            yab = ya(ybgn, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
            tab = ReadDataSpn(fdanm0+'ptempa.', 'thetao', yab, ytrna, ytrnb, dytrn, mtrns)
            sab = ReadDataSpn(fdanm0+'sala.', 'so', yab, ytrna, ytrnb, dytrn, mtrns)
            icb = sic0.copy()
            tpb, ipb = ReadDataSpnPtb(fnameptb, yab, ytrna, ytrnb, dytrn, mtrns, cip = cip, cmg = True)
            ttb = ReadDataHst(fbtrn0.replace('varname', 'thetao'), 'thetao', np.maximum(ybgn, 1850))
            stb = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', np.maximum(ybgn, 1850))


            print(ybgn)
            ytrnbo = ya(ybgno, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
            for year in range(ybgn, yend+1):        
                yac = ya(year+1, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
                print(year, yac-1)
                if year+1 < ybgno:
                    tac = ReadDataSpn(fdanm0+'ptempa.', 'thetao', yac, ytrna, ytrnb, dytrn, mtrns)
                    sac = ReadDataSpn(fdanm0+'sala.', 'so', yac, ytrna, ytrnb, dytrn, mtrns)
                    icc = sic0.copy()

            
                    tpc, ipc = ReadDataSpnPtb(fnameptb, yac, ytrna, ytrnb, dytrn, mtrns, cip = cip, cmg = True)
                elif year+1 <= ybgno+dytrn:
                    tac = ReadDataSpn(fdanm0+'ptempa.', 'thetao', year+1, ybgno, ytrnbo, dytrn, mtrns)
                    sac = ReadDataSpn(fdanm0+'sala.', 'so', year+1, ybgno, ytrnb, dytrn, mtrns)
                    icc = icetrn(sic[year+1-ybgno], sic0, year+1, ybgno, dytrn, mtrns)
                    tpc, ipc = ReadDataSpnPtb(fnameptb, year+1, ybgno, ytrnbo, dytrn, mtrns, cip = cip, cmg = True)
                else:
                    tac = ReadDataHst(fdanm0+'ptempa.', 'thetao', year+1)
                    sac = ReadDataHst(fdanm0+'sala.', 'so', year+1)
                    icc = sic[year+1-ybgno]
                    tpc, ipc = read_ptb_dev(fnameptb, year+1, cip = cip, cmg = True)

                ttc = ReadDataHst(fbtrn0.replace('varname', 'thetao'), 'thetao', np.maximum(year+1,1850))
                stc = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', np.maximum(year+1,1850))

        
                t = np.ma.vstack((taa[-1:]+tta[-1:], tab+ttb, tac[:1]+ttc[:1])) + dtc
                s = np.ma.vstack((saa[-1:]+sta[-1:], sab+stb, sac[:1]+stc[:1])) + dsc
                sio = np.ma.vstack((ica[-1:], icb, icc[:1]))   
                tp = np.ma.vstack((tpa[-1:], tpb, tpc[:1])) 
                ip = np.ma.vstack((ipa[-1:], ipb, ipc[:1]))                 
                
                # tp = vf.vfill(tp, lon, lat, msk)  
                # ip = vf.vfill(ip, lon, lat, msk)  
                
                sst = t[:,0]
                sss = s[:,0]
                sstptb = sst[:,np.newaxis] + tp
                sicptb = sio[:,np.newaxis] + ip
                # sst[sst < sstmin] = sstmin
                # sst[(sst.data<sstmin)*(msk==1)] = sstmin
                # sstmin = mf * sss.data
                tmin = ptc.t2pott(mf*s.data-nf*depth[:,np.newaxis,np.newaxis], s.data, p0)
                sstmin = tmin[:,0]
                sstptbmin = np.tile(sstmin[:,np.newaxis], (1,50,1,1))

                # if sityp == 'default':
                #     sicptb = sio[:,np.newaxis] + ip
                # else:        
                #     sio = np.maximum(np.minimum(0.5*(-bc-np.sqrt(np.maximum(bc*bc-4*ac*(cc-sst), 0.)))/ac, 1), 0)
                #     sio[sst>cc] = 0.
                #     sio[bc*bc-4*ac*(cc-sst) < 0.] = 0.                         
                #     msk0 = 1-sio.mask.astype(float)
                #     sio = sio.data*msk0
                #     sio = np.ma.masked_array(sio, mask = (sst.mask))
            
                #     sicptb = np.maximum(np.minimum(0.5*(-bc[:,np.newaxis]-np.sqrt(np.maximum(bc[:,np.newaxis]*bc[:,np.newaxis]-4*ac[:,np.newaxis]*(cc[:,np.newaxis]-sstptb), 0.)))/ac[:,np.newaxis], 1), 0)
                #     sicptb[sstptb>cc[:,np.newaxis]] = 0.
                #     sicptb[bc[:,np.newaxis]*bc[:,np.newaxis]-4*ac[:,np.newaxis]*(cc[:,np.newaxis]-sstptb) < 0.] = 0.                        
                #     msk0 = 1-sicptb.mask.astype(float)
                #     sicptb = sicptb.data*msk0
                #     sicptb = np.ma.masked_array(sicptb, mask = (sstptb.mask))
                #     ip = sicptb - sio[:,np.newaxis]        
                
                sst[(sst.data<sstmin)*(msk==1)] = sstmin[(sst.data<sstmin)*(msk==1)]
                sst[(sio.data>0.99)*(msk==1)] = sstmin[(sio.data>0.99)*(msk==1)]            
                sstptb[(sstptb.data<sstptbmin)*(msk==1)] = sstptbmin[(sstptb.data<sstptbmin)*(msk==1)]
                sstptb[(sicptb.data>0.99)*(msk==1)] = sstptbmin[(sicptb.data>0.99)*(msk==1)]        
                sicptb[(sicptb.data>0.99)*(msk[0]==1)] = 1.0
                sicptb[(sicptb.data<0.)*(msk[0]==1)] = 0.
                
                tp = sstptb - sst[:,np.newaxis]
                tp[(sicptb.data>0.)*(msk==1)] = 0.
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
                                if '/cobe-sst2_sic_1x1_' in outputfile:                                    
                                    go.grbptb(outputfile, year, lon, lat, ip, kpara = 191, prec=0.01)                                            
                                    
                # go.grbts(fodir+dirname+'/ProjD-7.5_1x1_'+str(year)+'.grb2', year, lon, lat, depth, t, s)                
                # go.grbsi(fodir+dirname+'/cobe-sic2_1x1_'+str(year)+'.grb2', year, lon, lat, sio)
                # go.grbptb(fodir+dirname+'/cobe-sst2_ptb_1x1_'+str(year)+'.grb2', year, lon, lat, tp, kpara =1, prec=0.001)
                # go.grbptb(fodir+dirname+'/cobe-sic2_ptb_1x1_'+str(year)+'.grb2' , year, lon, lat, ip, kpara = 191, prec=0.01)        
                
                taa = tab.copy()
                saa = sab.copy()
                tta = ttb.copy()
                sta = stb.copy()
                ica = icb.copy()
                tpa = tpb.copy()
                ipa = ipb.copy()
            
                tab = tac.copy()
                sab = sac.copy()
                ttb = ttc.copy()
                stb = stc.copy()
                icb = icc.copy()
                tpb = tpc.copy()
                ipb = ipc.copy()



def spn_sss_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = -9999, yendt = -9999, ybgno = 1955, yendo = 2020, ytrna = 1958, ytrnb = 2018, dytrn = 1, mtrns = 1, cbias = True, fodir = varsrv.datadirname()+'/TSE-C/input/', fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fbtrn0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.', fdanm0 = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2025/', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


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
                sb = vf.vfill(sb, lon, lat, msk)  

                scbst = cb.clmbst4d(sc+sb) 
            else:
                scbst = cb.clmbst4d(sc) 

            dsc = scbst[:,0]-sc[:,0]
            msk = rm.read_mskB()[0] 
    
            print(ybgn)
            ytrnbo = ya(ybgno, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
            for year in range(ybgn, yend+1):        
                yeara = ya(year, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
                print(year, yeara)
                if year < ybgno:
                    sa = ReadDataSpn(fdanm0+'sala.', 'so', yeara, ytrna, ytrnb, dytrn, mtrns)
                elif year <= ybgno+dytrn:
                    sa = ReadDataSpn(fdanm0+'sala.', 'so', year, ybgno, ytrnb, dytrn, mtrns)
                else:
                    sa = ReadDataHst(fdanm0+'sala.', 'so', year)

                st = ReadDataHst(fbtrn0.replace('varname', 'so'), 'so', np.maximum(year,1850))

                sss = st[:,0] + sa[:,0] + dsc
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


# dirname = 'NWMSPN_BIAS/FORA-Proj_6120'; ybgn = 1961; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1958; ytrnb = 2018
# fbtrn0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2030_r1961-2020.'
# fdanm0 = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2030/'
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0)
# dirname = 'NWM_BIAS/FORA-Proj_6120'; ybgn = 2018; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1958; ytrnb = 9999
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, delty = 0, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0)

# dirname = 'NWMSPN_BIAS/FORA-Proj_6120'; ybgn = 1961; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1958; ytrnb = 2018
# fbtrn0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'
# fdanm0 = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2030/'
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0)
# dirname = 'NWM_BIAS/FORA-Proj_6120'; ybgn = 2018; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1958; ytrnb = 9999
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, delty = 0, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0)

# dirname = 'NWMSPN_BIAS/FORA-Proj_6120_dy1'; ybgn = 1961; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1961; ytrnb = 2021; dytrn = 1; mtrns = 1
# dirname = 'NWMSPN_BIAS/FORA-Proj_6120_5525_dy1'; ybgn = 1956; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1961; ytrnb = 2021; dytrn = 1; mtrns = 1
# fbtrn0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'
# fdanm0 = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2025/'
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0, dytrn = dytrn, mtrns = mtrns)
# dirname = 'NWM_BIAS/FORA-Proj_6120'; ybgn = 2018; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1958; ytrnb = 9999
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, delty = 0, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0)


# dirname = 'NWMSPN_BIAS/FORA-Proj_5514'; ybgn = 1955; yend = 2014; ybgnr = 1955; yendr = 2014; ybgnt = 1955; ytrna = 1955; ytrnb = 2015
# fbtrn0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1955-2014.'
# fdanm0 = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2025/'
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0)
# # dirname = 'NWM_BIAS/FORA-Proj_5514'; ybgn = 1955; yend = 2014; ybgnr = 1955; yendr = 2014; ybgnt = 1955; ytrna = 1955; ytrnb = 2015
# # nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0)
# dirname = 'NWM_BIAS/FORA-Proj_5514'; ybgn = 2015; yend = 2021; ybgnr = 1955; yendr = 2014; ybgnt = 1955; ytrna = 1955; ytrnb = 9999
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, delty = 0, ytrna = ytrna, ytrnb = ytrnb, fbtrn0 = fbtrn0, fdanm0 = fdanm0)


# dirname = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_defsi'; ybgn = 1961; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1961; ytrnb = 2021; sityp = 'default'
# dirname = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_cobesi'; ybgn = 1961; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1961; ytrnb = 2021; sityp = 'cobe'
# dirname = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_cobesim'; ybgn = 1961; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1961; ytrnb = 2021; sityp = 'cobem'
# nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, delty = 0, ytrna = ytrna, ytrnb = ytrnb)

def nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = -9999, yendt = -9999, ybgno = 1961, yendo = 2021, ytrna = 1961, ytrnb = 2021, dytrn = 1, mtrns = 1, cbias = True, fodir = varsrv.datadirname()+'/TSE-C/input/', fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fbtrn0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.', fdanm0 = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2025_r1961-2020/', fnameice = '', fnameptb = '', sstmin = -1.85, mf = -0.0543, nf = -0.000759, delty = -9999, cip = False, sityp = 'default', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


    if os.path.isdir(fodir+dirname) == False:
        os.makedirs(fodir+dirname)

    # if fnameptb == '':
    #     fnameptb = varsrv.datadirname()+'/TSE-C/perturb/sst-glb-perturb.YYYY.dat'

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

            rho0 = 1.036e3; grav = 9.81
            p0 = 1.e-4*(rho0*grav*depth[:,np.newaxis,np.newaxis]*np.ones_like(dtc))
            ptc = pt.PotTempUNESCO()

            # if yend > 2021:
            #     sys.exit('yend > 2021 (yend = 1957 or yend = 1959 is recomended)')            
            # if ybgn > ybgno:
            #     sys.exit('ybgn > '+str(ybgno))

            msk = rm.read_mskB()[0]
            if sityp == 'default':
                # lon, lat, sic0 = rs.read_COBESST2_clim(1850, 1850, filename = fnameice, varname = 'siconc')
                lon, lat, sic0 = rs.read_COBESST2_clim(1850, 1899, filename = fnameice, varname = 'siconc', cmg = True)
                # sic0 = vf.vfill(sic0, lon, lat, msk)  
                sio = np.ma.vstack((sic0[-1:], sic0, sic0[:1]))   
            else:
                ac, bc, cc = datacef()        
                ac, bc, cc  = vf.vfill(np.ma.array([ac, bc, cc]), lon, lat, msk, expid = dirname)          
                if sityp == 'cobem':
                    lon, lat, sicoc = rs.read_COBESST2_clim(1961, 2020, filename = fnameice, varname = 'siconc', cmg = True)
                    mskm = msk * (sicoc > 0.).astype(float)
                    ac = np.ma.masked_array(ac, mask = (mskm==0.))
                    bc = np.ma.masked_array(bc, mask = (mskm==0.))
                    cc = np.ma.masked_array(cc, mask = (mskm==0.))

                ac = np.ma.vstack((ac[-1:], ac, ac[:1]))
                bc = np.ma.vstack((bc[-1:], bc, bc[:1]))
                cc = np.ma.vstack((cc[-1:], cc, cc[:1]))        
                if sityp == 'nwm':
                    lon, lat, sic = rs.read_COBESST2(ybgn-1, yend+1, filename = fnameice, varname = 'siconc', cmg = True)                       
                
        
            tt = ReadDataHstClm(fbtrn0.replace('varname', 'thetao'), 'thetao', 1850, 1899, cout = True)
            st = ReadDataHstClm(fbtrn0.replace('varname', 'so'),     'so',     1850, 1899, cout = True)            


            if delty == -9999:
                yaa = ya(ybgn-1, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
            else:
                # yaa = ybgn-1+delty
                yaa = ya(ybgn-1+delty, ybgnr = ytrna, yendr = ytrnb-1, ybgnt = ytrna)
        
        
            taa = ReadDataSpn(fdanm0+'ptempa.', 'thetao', yaa, ytrna, ytrnb, dytrn, mtrns)
            saa = ReadDataSpn(fdanm0+'sala.', 'so', yaa, ytrna, ytrnb, dytrn, mtrns)
            tpa, ipa = ReadDataSpnPtb(fnameptb, yaa, ytrna, ytrnb, dytrn, mtrns, cip = cip, cmg = True)
            if delty == -9999:
                yab = ya(ybgn, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
            else:
                # yab = ybgn+delty
                yab = ya(ybgn+delty, ybgnr = ytrna, yendr = ytrnb-1, ybgnt = ytrna)        
            tab = ReadDataSpn(fdanm0+'ptempa.', 'thetao', yab, ytrna, ytrnb, dytrn, mtrns)
            sab = ReadDataSpn(fdanm0+'sala.', 'so', yab, ytrna, ytrnb, dytrn, mtrns)
            tpb, ipb = ReadDataSpnPtb(fnameptb, yab, ytrna, ytrnb, dytrn, mtrns, cip = cip, cmg = True)

            print(ybgn)
            for year in range(ybgn, yend+1):        
                if delty == -9999:
                    yac = ya(year+1, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
                else:
                    # yac = year+1+delty
                    yac = ya(year+1+delty, ybgnr = ytrna, yendr = ytrnb-1, ybgnt = ytrna)         
                print(year, yac-1)
                tac = ReadDataSpn(fdanm0+'ptempa.', 'thetao', yac, ytrna, ytrnb, dytrn, mtrns)
                sac = ReadDataSpn(fdanm0+'sala.', 'so', yac, ytrna, ytrnb, dytrn, mtrns)
                tpc, ipc = ReadDataSpnPtb(fnameptb, yac, ytrna, ytrnb, dytrn, mtrns, cip = cip, cmg = True)            
        
                t = np.ma.vstack((taa[-1:]+tt[-1:], tab+tt, tac[:1]+tt[:1])) + dtc
                s = np.ma.vstack((saa[-1:]+st[-1:], sab+st, sac[:1]+st[:1])) + dsc
                tp = np.ma.vstack((tpa[-1:], tpb, tpc[:1])) 
                ip = np.ma.vstack((ipa[-1:], ipb, ipc[:1]))                 

                # tp = vf.vfill(tp, lon, lat, msk)  
                # ip = vf.vfill(ip, lon, lat, msk)  
                
                sst = t[:,0]
                sss = s[:,0]
                sstptb = sst[:,np.newaxis] + tp
                # sst[sst < sstmin] = sstmin
                # sst[(sst.data<sstmin)*(msk==1)] = sstmin
                # sstmin = mf * sss.data
                tmin = ptc.t2pott(mf*s.data-nf*depth[:,np.newaxis,np.newaxis], s.data, p0)
                sstmin = tmin[:,0]
                sstptbmin = np.tile(sstmin[:,np.newaxis], (1,50,1,1))

                if sityp == 'default':
                    sicptb = sio[:,np.newaxis] + ip
                else:        
                    sio = np.maximum(np.minimum(0.5*(-bc-np.sqrt(np.maximum(bc*bc-4*ac*(cc-sst), 0.)))/ac, 1), 0)
                    sio[sst>cc] = 0.
                    sio[bc*bc-4*ac*(cc-sst) < 0.] = 0.                        
                    msk0 = 1-sio.mask.astype(float)            
                    sio = sio.data*msk0
                    sio = np.ma.masked_array(sio, mask = (sst.mask))

                    sicptb = np.maximum(np.minimum(0.5*(-bc[:,np.newaxis]-np.sqrt(np.maximum(bc[:,np.newaxis]*bc[:,np.newaxis]-4*ac[:,np.newaxis]*(cc[:,np.newaxis]-sstptb), 0.)))/ac[:,np.newaxis], 1), 0)
                    sicptb[sstptb>cc[:,np.newaxis]] = 0.
                    sicptb[bc[:,np.newaxis]*bc[:,np.newaxis]-4*ac[:,np.newaxis]*(cc[:,np.newaxis]-sstptb) < 0.] = 0.                        
                    msk0 = 1-sicptb.mask.astype(float)
                    if sityp == 'nwm':
                        sio[:,:90] = np.ma.vstack((sic[year-ybgn,-1:,:90],sic[year-ybgn+1,:,:90],sic[year-ybgn+2,:1,:90]))
                        sicptb[:,:,:90] = sio[:,np.newaxis,:90] + ip[:,:,:90]
                    sicptb = sicptb.data*msk0
                    sicptb = np.ma.masked_array(sicptb, mask = (sstptb.mask))                        
                    ip = sicptb - sio[:,np.newaxis]                                                
                    

                sst[(sst.data<sstmin)*(msk==1)] = sstmin[(sst.data<sstmin)*(msk==1)]
                sst[(sio.data>0.99)*(msk==1)] = sstmin[(sio.data>0.99)*(msk==1)]

                sstptb[(sstptb.data<sstptbmin)*(msk==1)] = sstptbmin[(sstptb.data<sstptbmin)*(msk==1)]
                sstptb[(sicptb.data>0.99)*(msk==1)] = sstptbmin[(sicptb.data>0.99)*(msk==1)]        

                tp = sstptb - sst[:,np.newaxis]
                tp[(sicptb.data>0.)*(msk==1)] = 0.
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
                tpa = tpb.copy()
                ipa = ipb.copy()
                
                tab = tac.copy()
                sab = sac.copy()
                tpb = tpc.copy()
                ipb = ipc.copy()


def nwmspn_sss_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = -9999, yendt = -9999, ybgno = 1955, yendo = 2020, ytrna = 1958, ytrnb = 2018, dytrn = 2, mtrns = 5, cbias = True, fodir = varsrv.datadirname()+'/TSE-C/input/', fbias0 = varsrv.datadirname()+'/TSE-C/BIAS/FORA-Proj/hs_@v@_bias.1982-2016', fbtrn0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2030_r1961-2020.', fdanm0 = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2030/', delty = -9999, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):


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
                sb = vf.vfill(sb, lon, lat, msk)  

                scbst = cb.clmbst4d(sc+sb) 
            else:
                scbst = cb.clmbst4d(sc) 

            dsc = scbst[:,0]-sc[:,0]

            msk = rm.read_mskB()[0] 
    
            st = ReadDataHstClm(fbtrn0.replace('varname', 'so'),     'so',     1850, 1899, cout = True)            
            print(ybgn)
            for year in range(ybgn, yend+1):        
                if delty == -9999:
                    yeara = ya(year, ybgnr = ybgnr, yendr = yendr, ybgnt = ybgnt, yendt = yendt)
                else:
                    yeara = year+delty
                print(year, yeara)
                sa = ReadDataSpn(fdanm0+'sala.', 'so', yeara, ytrna, ytrnb, dytrn, mtrns)
        
                sss = st[:,0] + sa[:,0] + dsc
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

    


def read_ptb_dev(filename, year, npin = 101, npout = 50, cdev = True, cip = True, dtype = 'nc', cmg = True):

    if dtype == 'nc':
        lon, lat, num, tps = rp.read_d4pdfptb(year, year, filename = filename, varname = 'tos', cmg = cmg)
        if cip:
            lon, lat, num, ips = rp.read_d4pdfptb(year, year, filename = filename, varname = 'siconc', cmg = cmg)
        if cdev:
            tp = tps[0,:,1:npout+1]-tps[0,:,:1]
            if cip:
                ip = ips[0,:,1:npout+1]-ips[0,:,:1]
        else:
            tp = tps[0,:,:npout]
            if cip:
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


def ReadDataHst(fbase0, varname, year):

    nc = netCDF4.Dataset(fbase0+str(year), 'r')
    var0 = nc.variables[varname][:]
    nc.close()

    return var0

def ReadDataHstClm(fbase0, varname, ybgn, yend, cout = False):

    fnamein = fbase0[:-1]+'_clm.'+str(ybgn)+'-'+str(yend)
    if os.path.isfile(fnamein):
        nc = netCDF4.Dataset(fnamein, 'r')
        var = nc.variables[varname][:]
        nc.close()
    else:
        for year in range(ybgn, yend+1):            
            var0 = ReadDataHst(fbase0, varname, year)
            if year == ybgn:
                var = var0/(yend-ybgn+1)
            else:
                var = var + var0/(yend-ybgn+1)
        if cout:
            nc = netCDF4.Dataset(fbase0+str(yend), 'r')
            lon = nc.variables['lon'][:]
            lat = nc.variables['lat'][:]
            if np.size(np.shape(var)) == 4:
                depth = nc.variables['depth'][:]                
                ncw.write_woa1x1_4d(fnamein, np.arange(1,13), depth, lon, lat, var, varname)                    
            else:
                ncw.write_woa1x1_3d(fnamein, np.arange(1,13), lon, lat, var, varname)          
            nc.close()            
            print(fnamein)

    return var


def ReadDataSpn(fbase0, varname, year, ytrna, ytrnb, dytrn, mtrns):

    # if ((ytrna<=year)*(year<=ytrna+dytrn) | (ytrnb<=year)*(year<=ytrnb+dytrn)):
    if ((ytrna<=year)*(year<=ytrna+dytrn+(mtrns-1.5)/12) | (ytrnb<=year)*(year<=ytrnb+dytrn+(mtrns-1.5)/12)):
        if (ytrna<=year)*(year<=ytrna+dytrn):                        
            dy = year-ytrna
        else:
            dy = year-ytrnb

        yeara = ytrna+dy
        yearb = ytrnb+dy

        print('--transition--')
        print(yeara, yearb)
        print('--------------')
        da = (12*dy+1.5+np.arange(12)-mtrns)/(12*dytrn)
        da = np.maximum(np.minimum(da, 1.), 0.)
        db = 1-da    

        vara = ReadDataHst(fbase0, varname, int(yeara))
        varb = ReadDataHst(fbase0, varname, int(yearb))        
        var = (da*vara.T + db*varb.T).T
    else:
        var = ReadDataHst(fbase0, varname, year)

    return var

def ReadDataSpnPtb(fnameptb, year, ytrna, ytrnb, dytrn, mtrns, cip = True, cmg = True):

    # if ((ytrna<=year)*(year<=ytrna+dytrn) | (ytrnb<=year)*(year<=ytrnb+dytrn)):
    if ((ytrna<=year)*(year<=ytrna+dytrn+(mtrns-1.5)/12) | (ytrnb<=year)*(year<=ytrnb+dytrn+(mtrns-1.5)/12)):
        if (ytrna<=year)*(year<=ytrna+dytrn):                        
            dy = year-ytrna
        else:
            dy = year-ytrnb

        yeara = ytrna+dy
        yearb = ytrnb+dy

        print('--transition--')
        print(yeara, yearb)
        print('--------------')

        da = (12*dy+1.5+np.arange(12)-mtrns)/(12*dytrn)
        da = np.maximum(np.minimum(da, 1.), 0.)
        db = 1-da    

        # tpa, ipa = read_ptb_dev(fnameptb.replace('YYYY', str(yeara)), cip = cip, cmg = cmg)
        # tpb, ipb = read_ptb_dev(fnameptb.replace('YYYY', str(yearb)), cip = cip, cmg = cmg)
        tpa, ipa = read_ptb_dev(fnameptb, yeara, cip = cip, cmg = cmg)
        tpb, ipb = read_ptb_dev(fnameptb, yearb, cip = cip, cmg = cmg)
        tp = (da*tpa.T + db*tpb.T).T
        ip = (da*ipa.T + db*ipb.T).T
    else:
        # tp, ip = read_ptb_dev(fnameptb.replace('YYYY', str(year)), cip = cip, cmg = cmg)
        tp, ip = read_ptb_dev(fnameptb, year, cip = cip, cmg = cmg)

    return tp, ip

def icetrn(sica, sicb, year, ybgno, dytrn, mtrns):

    dy = year-ybgno    
    da = (12*dy+1.5+np.arange(12)-mtrns)/(12*dytrn)
    da = np.maximum(np.minimum(da, 1.), 0.)
    db = 1-da        
    ice = (da*sica.T + db*sicb.T).T

    return ice

def datacef():
    import pygrib

    fls2i = varsrv.datadirname()+'/TSE-C/cnst/icesst-glb.dat'
    grbfabc = pygrib.open(fls2i)         
    for mo in range(12):
        if mo == 0:
            a = grbfabc.message(8*mo+1).data()[0][np.newaxis]
            b = grbfabc.message(8*mo+2).data()[0][np.newaxis]
            c = grbfabc.message(8*mo+3).data()[0][np.newaxis]        
        else:
            a = np.ma.vstack((a, grbfabc.message(8*mo+1).data()[0][np.newaxis]))
            b = np.ma.vstack((b, grbfabc.message(8*mo+2).data()[0][np.newaxis]))
            c = np.ma.vstack((c, grbfabc.message(8*mo+3).data()[0][np.newaxis]))

    return a, b, c


if __name__ == '__main__':
    # dirname = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_defsi'; ybgn = 1961; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1961; ytrnb = 2021; sityp = 'default'
    dirname = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_cobesi'; ybgn = 1961; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1961; ytrnb = 2021; sityp = 'cobe'
    # dirname = 'NWM_BIAS/FORA-Proj_6120_5525_dy1_cobesim'; ybgn = 1961; yend = 2020; ybgnr = 1961; yendr = 2020; ybgnt = 1961; ytrna = 1961; ytrnb = 2021; sityp = 'cobem'
    nwmspn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, delty = 0, ytrna = ytrna, ytrnb = ytrnb, sityp = sityp)
    
#     for varname in varnames:
#         main(varname, ybgn, yend)

# dirname = 'SPN_BIAS/FORA-Proj_6120_5525_dy1_mod_20240123'; ybgn = 1850; yend = 1961; ybgnr = 1961; yendr = 2020
# dirname = 'SPN_BIAS/FORA-Proj_6120_5525_dy1_mod_20240123'; ybgn = 1959; yend = 1961; ybgnr = 1961; yendr = 2020
# spn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = 1961)

# dirname = 'SPN_BIAS/FORA-Proj_6120'; ybgn = 1850; yend = 1957; ybgnr = 1961; yendr = 2020; ybgnt = -9999; yendt = 1957; ytrna = 1958: ytrnb = 2018
# dirname = 'SPN_BIAS/FORA-Proj_5514'; ybgn = 1850; yend = 1957; ybgnr = 1955; yendr = 2014; ybgnt = 1850; yendt = -9999; ytrna = 1955: ytrnb = 2015
# spn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, yendt = yendt, ytrna = ytrna, ytrnb = ytrnb)
# dirname = 'SPN_BIAS/FORA-Proj_6120_5525_dy1'; ybgn = 1845; yend = 1961; ybgnr = 1961; yendr = 2020; ybgnt =1961; yendt = -9999; ytrna = 1961; ytrnb = 2021; ybgno = 9999; dytrn = 1; mtrns = 1
# fbtrn0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_scl_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.'
# fdanm0 = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2025/'
# spn_tssiptb_cbst(dirname, ybgn, yend, ybgnr, yendr, ybgnt = ybgnt, yendt = yendt, ybgno = ybgno, ytrna = ytrna, ytrnb = ytrnb, dytrn=dytrn, mtrns = mtrns, fbtrn0=fbtrn0, fdanm0 = fdanm0)


