import os
import sys
import calendar
import numpy as np
cmdir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(cmdir+".")
import cmip.cmip_data as cd
import cmip.configulations as cf
import esms_user as em
import var2d_eof_em_em_out as vout
sys.path.append(cmdir + "../ANL/filter")
import lowpass as lp
import pandas as pd

# tgt = 'hist'
tgt = 'ssps'
# tgt = 'ssp585'
if 'hist' in tgt:
    ybgnp = 1855; yendp = 2025; ycedgp = 5
    scenarios = ['ssp245']
    models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
else:
    ybgnp = 1995; yendp = 2095; ycedgp = 5
    if '585' in tgt:
        scenarios = ['ssp585']
        models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
                  'IPSL-CM6A-LR', 'MIROC6', 
                  'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    else:
        scenarios = ['ssp126', 'ssp245']        
        models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
                  'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']

clp = True; lpt = 'butter'; order = 1; coy = 10
ctd = False; ctdp = True; tdt = 'linear'
cann = False
# cann = True
esmsem = []
nes = 3


def main(tgt, models, scenario, ybgnp, yendp, ycedgp = 5, ctd = False, tdt = 'linear', ctdp = True, clp = True, lpt = 'butter', order=1, coy = 10, cann = False, esmsem = [], nes = 3):

    nms = np.size(models)
    for nm in range(nms):                    
        model = models[nm]
        print(model, scenario)
        if np.size(esmsem) == 0:
            esms = em.esms_user(scenario, model, ybgnp, yendp)     
        else:
            esms = esmsem[model]
        nesm = np.size(esms)

        ifegv, ifscr, ifptn, ifclm = vout.outputfiles(model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, ycedg = ycedgp)      
        lon, lat, egvm, pcnm, cvnm, tosMM = vout.ReadFile(ifegv, ifscr, ifptn, ifclm, 'tos')
        if cann:
            egvm = egvm[:,np.newaxis]
            pcnm = pcnm[:,np.newaxis]
            cvnm = cvnm[:,np.newaxis]
            tosMM= tosMM[np.newaxis]    
        
        vfrm = egvm/np.sum(egvm, axis=0) 
        msk = 1-tosMM[0].mask.astype(float)
        area0 = msk * np.cos(np.deg2rad(lat))[:,np.newaxis]        
        covm = np.sum(cvnm*cvnm*area0, axis=(-2,-1))/np.sum(area0, axis=(-2,-1))
        vrnm = np.sum(covm, axis= 0)
        ncvm = (cvnm.T/np.sqrt(covm.T)).T
                
        fnameins = cd.datafiles('tos', model, 'piControl', ybgn = 1, yend = 9999, regrid = True)
        ybgnpc = int(fnameins[0][-16:-12])
        yendpc = int(fnameins[-1][-9:-5])
        lon, lat, time, tos0 = cd.ReadData2d(fnameins, 'tos', ybgnpc, yendpc)
        if cann:
            mbgn = 0; mend = 0
            tos0 = np.average(tos0.reshape(-1,12,180,360), axis=1, weights=day)
        else:
            mbgn = 1; mend = 12
            tos0 = tos0.reshape(-1,12,180,360)

        
        for m in range(mend-mbgn+1):  # # <= To save memory            
            tosC = np.mean(tos0[:,m], axis=0)
            tosA = tos0[:,m]-tosC     
            dof = yendpc-ybgnpc
            if ctdp:
                xx = np.linspace(-1,1,yendpc-ybgnpc+1)
                tosA = tosA - (np.sum(xx*tosA.T, axis=-1).T[np.newaxis].T/np.sum(xx*xx)*xx).T
                dof = dof-1
            
            if clp:
                tosA = lp.lowpass(tosA, coy, filttyp = lpt)
                if ycedgp > 0:
                    tosA  = tosA[ycedgp:-ycedgp]
                    dof = dof-2*ycedgp

            for ne in range(nes):
                prjs0 = np.sum((ncvm[ne,m]*tosA*area0), axis=(-2,-1))/np.sum(ncvm[ne,m]*ncvm[ne,m]*area0, axis=(-2,-1))
                if ne == 0:
                    prjs  = prjs0[np.newaxis]
                else:
                    prjs  = np.ma.vstack((prjs,  prjs0[np.newaxis]))        

            # prjsv = np.var(prjs, axis=1)
            prjsv = np.sum((prjs.T-np.mean(prjs,axis=1)).T**2, axis=1)/dof
            if m == 0:
                prjsvm = prjsv[:,np.newaxis]
            else:
                prjsvm = np.hstack((prjsvm, prjsv[:,np.newaxis]))

        if nm == 0:
            nesms = np.array([nesm])
            pcnem = pcnm[np.newaxis,:nes]
            cvnem = cvnm[np.newaxis,:nes]
            vfrem = vfrm[np.newaxis,:nes]
            covem = covm[np.newaxis,:nes]  
            prjsvem = prjsv[np.newaxis]
            areaem = area0[np.newaxis]
        else:
            nesms = np.r_[nesms, np.array([nesm])]
            pcnem = np.vstack((pcnem, pcnm[np.newaxis,:nes]))
            cvnem = np.ma.vstack((cvnem, cvnm[np.newaxis,:nes]))
            vfrem = np.vstack((vfrem, vfrm[np.newaxis,:nes]))
            covem = np.vstack((covem, covm[np.newaxis,:nes]))
            prjsvem = np.vstack((prjsvem, prjsv[np.newaxis]))
            areaem = np.vstack((areaem, area0[np.newaxis]))

    csvdir='csv/EMS'+str(nms).zfill(2)+'/'
    if os.path.isdir(csvdir) == False:
        os.makedirs(csvdir)

    fnadd = cf.fnameadd(ctd=ctd, clp=clp, tdt=tdt, lpt=lpt, order=order, coy=coy, ycedg=ycedgp)
    yearc = str(ybgnp)+'-'+str(yendp)
    titles = np.arange(nes).astype(str)
    if cann:
        csvfile = csvdir+'EMS'+str(nms).zfill(2)+'_tos_num_vfr_SN'+fnadd+'_eof01-'+str(nes).zfill(2)+'_'+scenario+'_'+yearc+'_annmean.csv'
        print(csvfile)
        df0 = np.tile(' ', (nms, 1+2*nes)).astype(object)
        for nm in range(nms):
            if nesms[nm] == 0:
                df0[nm] = '--'
            else:
                df0[nm,0] = str(nesms[nm])
                clms = ['ensemble number']
                for ne in range(nes):
                    df0[nm,2*ne+1] = "{:.4f}".format(np.average(vfrem[nm][ne], axis=0, weights=day))+' \pm '+"{:.4f}".format(np.std(vfrem[nm][ne],axis=0))
                    df0[nm,2*ne+2] = "{:.1f}".format(np.average(covem[nm][ne]/prjsvem[nm][ne]*nesms[nm]-1, axis=0)) + ' \pm ' + "{:.1f}".format(np.std(covem[nm][ne]/prjsvem[nm][ne]*nesms[nm]-1, axis=0)) 
                    clms.append(titles[ne] + ' (cont)')
                    clms.append(titles[ne] + ' (SN)')                    
        df = pd.DataFrame(df0, columns = clms, index = models)
        df.to_csv(csvfile)
        
    else:
        day = calendar.mdays[1:]
        csvfile = csvdir+'EMS'+str(nms).zfill(2)+'_tos_num_vfr_SN'+fnadd+'_eof01-'+str(nes).zfill(2)+'_'+scenario+'_'+yearc+'_monthy.csv'
        print(csvfile)
        df0 = np.tile(' ', (nms, 1+2*nes)).astype(object)
        for nm in range(nms):
            if nesms[nm] == 0:
                df0[nm] = '--'
            else:
                df0[nm,0] = str(nesms[nm])
                clms = ['ensemble number']
                for ne in range(nes):
                    df0[nm,2*ne+1] = "{:.2e}".format(np.average(vfrem[nm][ne], axis=0, weights=day))+' \pm '+"{:.2e}".format(np.std(vfrem[nm][ne],axis=0))
                    df0[nm,2*ne+2] = "{:.2e}".format(np.average(covem[nm][ne]/prjsvem[nm][ne]*nesms[nm]-1, axis=0)) +' \pm ' + "{:.2e}".format(np.std(covem[nm][ne]/prjsvem[nm][ne]*nesms[nm]-1, axis=0)) 
                    clms.append(titles[ne] + ' (cont)')
                    clms.append(titles[ne] + ' (SN)')                    
        df = pd.DataFrame(df0, columns = clms, index = models)
        df.to_csv(csvfile)

        


if __name__ == '__main__':
    # pass
    for scenario in scenarios:
        main(tgt, models, scenario, ybgnp, yendp, ycedgp = ycedgp, cann = False)

        



