import os
import sys
import numpy as np
import matplotlib.cm as cm
# sys.path.append("../tsec")
# import tsec.input_file_cmip as ifc
# import tsec.vertical_interpolate as vi
import esms_user as em
from cmip.configulations import fnameadd
# import cmip1x1_em_em as cem
import pandas as pd
import locale
# from scipy import signal
# import string
import var2d_eof_em_em_out as vout

import seaborn as sns
sns.set_theme(style = 'whitegrid', font_scale = 1.)

locale.setlocale(locale.LC_TIME, 'en_US.UTF-8')

# ybgn0 = 1950; yend0 = 2014
# ybgn0 = 2015; yend0 = 2100
# models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'EC-Earth3', 
#                'IPSL-CM6A-LR', 'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
# models = ['IPSL-CM6A-LR', 'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
# models = ['CNRM-CM6-1', 'EC-Earth3']
# models = np.array(['ACCESS-CM2'])
# models = ['ACCESS-ESM1-5', 'CNRM-ESM2-1', 'CanESM5', 'EC-Earth3-Veg', 'EC-Earth3-Veg-LR', 'MIROC-ES2L']
# models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'EC-Earth3', 
#                'IPSL-CM6A-LR', 'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL', 
#                'ACCESS-ESM1-5', 'CNRM-ESM2-1', 'CanESM5', 'EC-Earth3-Veg', 'EC-Earth3-Veg-LR', 'MIROC-ES2L']
# models = ['ACCESS-CM2', 'ACCESS-ESM1-5', 'CanESM5', 'CESM2', 'CNRM-CM6-1', 'CNRM-ESM2-1', 
#                'EC-Earth3', 'EC-Earth3-Veg', 'EC-Earth3-Veg-LR', 'IPSL-CM6A-LR', 'MIROC6', 
#                'MIROC-ES2L', 'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
# models = ['ACCESS-CM2', 'CanESM5', 'CESM2', 'CNRM-CM6-1', 
#                'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
#                'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL', 
#                'CNRM-CM6-1-HR', 'GFDL-CM4', 'HadGEM3-GC31-MM']
# models = ['ACCESS-CM2', 'CanESM5', 'CESM2', 'CNRM-CM6-1', 
#                'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
#                'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL', 
#                'CNRM-CM6-1-HR', 'HadGEM3-GC31-MM', 'GFDL-CM4']
# models = ['ACCESS-CM2', 'CanESM5', 'CNRM-CM6-1', 
#                'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
#                'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL', 
#                'CNRM-CM6-1-HR', 'HadGEM3-GC31-MM', 'GFDL-CM4']
# models = ['ACCESS-CM2', 'CanESM5', 'CNRM-CM6-1', 'CESM2', 
#           'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
#           'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
# models = ['ACCESS-CM2', 'CanESM5', 'CESM2','CNRM-CM6-1', 
#           'IPSL-CM6A-LR', 'MIROC6', 
#           'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
models = ['ACCESS-CM2', 'CESM2','CNRM-CM6-1', 'CanESM5', 
          'IPSL-CM6A-LR', 'MIROC6', 
          'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
# models = ['MRI-ESM2-0']
# models = ['CESM2', 'IPSL-CM6A-LR', 'MIROC6', 
#           'MPI-ESM1-2-LR', 'MRI-ESM2-0']
# models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
#           'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
# models = ['EC-Earth3', 'MIROC6', 'MPI-ESM1-2-LR']
# scenarios = ['historical']
# ybgn = 1850; yend = 2014; ycedg = 0
# ybgn = 1855; yend = 2009; ycedg = 5
# ybgn = 1960; yend = 2009; ycedg = 5
# # ybgn = 1955; yend = 2014; ycedg = 5
# # # ybgn = 1950; yend = 2014; ycedg = 5
# scenarios = ['ssp126', 'ssp245', 'ssp585']
# scenarios = ['ssp126', 'ssp245']
# scenarios = ['ssp126']
# scenarios = ['ssp245']
scenarios = ['ssp585']
# ybgn = 2015; yend = 2100; ycedg = 0
# ybgn = 1995; yend = 2100; ycedg = 5
ybgn = 1995; yend = 2095; ycedg = 5
# ybgn = 2020; yend = 2095; ycedg = 5
# ybgn = 1855; yend = 2030; ycedg = 5
# mbgn = 1; mend = 12
# mbgn = 2; mend = 2
# mbgn = 0; mend = 12
mbgn = 0; mend = 0
varnames = ['tos']
# nesmmax = 999
# nesmmax = 1
# ctd = True
ctd = False
tdt = 'linear'
# ctda = True
ctda = False

# clp = False
clp = True
lpt = 'butter'
order = 1
coy = 10.
# clpa = True
clpa = False

cfc = False
cst = False

cem = False
# cout = False
cout = True

def main():
    global lon, lat, depth
    global tos, tosems, tosM, tosS
    global tosga, tosgaems, tosgaM, tosgaS, tosgamonM, tosgamonS, tosgaannM, tosgaannS
    global pcnm, vfrm, cvnm
    global pcnem, vfrem, cvnem, areaem
    global scenario, model, fnadd
    global nesm, nesms, nmskp, nmdls
    global tosgaMA, tosMV, prj
    global tosgaMAm, tosMVm, prjm
    global tosgaMAem, tosMVem, prjem
    
    # ERR = -9.99e33
    # m = 0
    # fnadd = ''
    # if ctd:
    #     fnadd = fnadd+'_'+tdt+'_trend'
    #     if ctda:
    #         fnadd = fnadd+'_after'            
    #     # titles[1:] = titles[:-1]
    #     # titles[0] = tdt + ' trend'

    # if clp:
    #     if order == 1:
    #         oth = 'st_'
    #     elif order == 2:
    #         oth = 'nd_'
    #     elif order == 3:
    #         oth = 'rd_'
    #     else:
    #         oth = 'th_'
    #     fnadd = fnadd+'_'+str(int(coy))+'ycutoff_'+str(order)+oth+lpt 
    #     if clpa:
    #         fnadd = fnadd+'_after'            
    #     # b, a = signal.butter(order, 1/coy, btype='low')
    # if ycedg > 0.:
    #     fnadd = fnadd + '_' + str(ycedg) + 'edge'

    # if cem:
    #     fnadd = fnadd + '_EM'

    nes = 3
    nmdls = np.size(models)
    nmadd = 0
    if cem:
        nmadd = 1
    nmskp = 0
    for nmdl in range(nmdls+nmadd):
        if nmdl < nmdls:
            model = models[nmdl]
            # configulation()
            esms = em.esms_user(scenario, model, ybgn, yend)            
            print(model, scenario, np.size(esms))
            nesm = np.size(esms)
            if nmdl == 0:
                nesms = np.array([nesm])
            else:
                nesms = np.r_[nesms, np.array([nesm])]

            if nesm == 0:
                nmskp += 1
            else:                
                lon, lat, vfrm, pcnm, cvnm, tosMM, tosMVm, area, fnadd = ReadEOF(mbgn, mend, model, varname, scenario, esms, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedg, nes = nes, cout = cout)
        
        if nmdl == 0:
            vfrem = np.array([vfrm])
            pcnem = np.array([pcnm])
            cvnem = np.ma.array([cvnm])                
            # tosgaMAem = np.ma.array([tosgaMAm])                
            # prjem = np.ma.array([prjm])                
            tosMVem = np.ma.array([tosMVm])                
            areaem = np.ma.array([area])                
        else:
            vfrem = np.vstack((vfrem,np.array([vfrm])))
            pcnem = np.vstack((pcnem,np.array([pcnm])))
            cvnem = np.ma.vstack((cvnem,np.ma.array([cvnm])))
            # tosgaMAem = np.ma.vstack((tosgaMAem,np.ma.array([tosgaMAm])))
            # prjem = np.ma.vstack((prjem,np.ma.array([prjm])))
            tosMVem = np.ma.vstack((tosMVem,np.ma.array([tosMVm])))
            areaem = np.ma.vstack((areaem,np.ma.array([area])))
    
    if cem:
        nesms = np.r_[nesms, np.sum(nesms)]
        modelfs = np.r_[np.array(models).astype(object), np.array('Ensemble mean')]
    else:
        modelfs = np.array(models).astype(object)

    # fnadd = fnameadd(ctd = ctd, ctda = ctda, clp = clp, tdt = tdt, lpt = lpt, order=order, coy = coy)
    # MultiPlot(models, scenario, 3, lon, lat, pcnem, cvnem, nesms, ybgn, yend, mbgn, mend, cnrm = '', fnadd = fnadd)

    # nrms = np.sum(cvnem*areaem[:,np.newaxis,np.newaxis], axis=(-2,-1))/np.sum(areaem[:,np.newaxis,np.newaxis], axis=(-2,-1))
    # MultiPlot(models, scenario, 1, lon, lat, (nrms.T*pcnem.T).T, (cvnem.T/nrms.T).T, nesms, ybgn, yend, mbgn, mend, cnrm = '_normga', fnadd = fnadd)

    nrms = np.sqrt(np.sum(cvnem*cvnem*areaem[:,np.newaxis,np.newaxis], axis=(-2,-1))/np.sum(areaem[:,np.newaxis,np.newaxis], axis=(-2,-1)))
    MultiPlot(models, scenario, 3, lon, lat, pcnem, (cvnem.T/nrms.T).T, nesms, ybgn, yend, mbgn, mend, nrms = nrms, cnrm = '_normeig', fnadd = fnadd)

    # for mon in range(mbgn, mend+1):
    #     # m = mon - 1
    #     m = mon - mbgn
    #     if mon == 0:
    #         monname = 'annmean'
    #     else:
    #         monname = str(mon).zfill(2)
    #     # df0 = np.tile(' ', (np.size(models), 2)).astype(object)
    #     # for nm in range(np.size(models)):
    #     #     if nesms[nm] == 0:
    #     #         df0[nm] = '--'
    #     #     else:
    #     #         df0[nm,0] = str(nesms[nm])
    #     #         variance = np.var(pcnem[nm,m,0])*np.sum(cvnem[nm,m,0]**2*areaem[nm], axis=(-2,-1))/np.sum(areaem[nm], axis=(-2,-1))
    #     #         # df0[nm,1] = "{:.2%}".format(vfrem[nm,m,0])+' ('+"{:.1e}".format(variance)+')'
    #     #         df0[nm,1] = "{:.1e}".format(variance)+' ('+"{:.2%}".format(vfrem[nm,m,0])+')'

    #     #         variance = np.var(pcnem[nm,m,1])*np.sum(cvnem[nm,m,1]**2*areaem[nm], axis=(-2,-1))/np.sum(areaem[nm], axis=(-2,-1))
    #     #         # df0[nm,2] = "{:.2%}".format(vfrem[nm,m,0])+' ('+"{:.1e}".format(variance)+')'
    #     #         df0[nm,2] = "{:.1e}".format(variance)+' ('+"{:.2%}".format(vfrem[nm,m,1])+')'

    #     # df = pd.DataFrame(df0, columns = ['number', '1st mode', '2nd mode'], index = models)
    #     # # df.to_csv("CMIP_"+str(nms)+'models_'+str(nss)+'scn.csv')
    #     # df.to_csv('csv/EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof12_'+scenario+'_'+yearc+'_'+monname+'.csv')

    #     # for nm1 in range(np.size(models)):
    #     #     model = models[nm1]
    #     #     csvdir='csv/'+model+'/'
    #     #     if os.path.isdir(csvdir) == False:
    #     #         os.makedirs(csvdir)    

    #     #     cort = np.sum(pcnem[:,m]*pcnem[nm1,m], axis=-1)/np.sqrt(np.sum(pcnem[:,m]*pcnem[:,m], axis=-1))/np.sqrt(np.sum(pcnem[nm1,m]*pcnem[nm1,m], axis=-1))
    #     #     cors = np.sum(cvnem[:,m]*cvnem[nm1,m]*np.sqrt(areaem[nm1]*areaem[:,np.newaxis]), axis=(-2,-1))/np.sqrt(np.sum(cvnem[nm1,m]*cvnem[nm1,m]*areaem[nm1], axis=(-2,-1)))/np.sqrt(np.sum(cvnem[:,m]*cvnem[:,m]*areaem[:,np.newaxis], axis=(-2,-1)))
    #     #     rstd = np.sqrt(np.sum(cvnem[nm1,m]*cvnem[nm1,m]*areaem[nm1], axis=(-2,-1)))/np.sqrt(np.sum(cvnem[:,m]*cvnem[:,m]*areaem[:,np.newaxis], axis=(-2,-1)))
            
    #     #     wgttmp = np.ones(np.size(models))
    #     #     wgttmp[nm1] = 0
    #     #     mnametmp = np.r_[models[:nm1], models[nm1+1:], ['Multi-Model Mean']]

    #     #     for ne in range(2):
    #     #         csvfile = csvdir+model+'_tos_corr_'+str(np.size(models))+'models'+fnadd+'_eof'+str(ne+1)+'_'+scenario+'_'+yearc+'_'+monname+'.csv'
    #     #         print(csvfile)
    #     #         df0 = np.tile(' ', (np.size(models), 3)).astype(object)
    #     #         for nm2 in range(np.size(mnametmp)):                    
    #     #             df0[nm2,0] = "{:.2f}".format(cort[nm2,ne]) 
    #     #             df0[nm2,1] = "{:.2f}".format(cors[nm2,ne]) 
    #     #             df0[nm2,2] = "{:.2f}".format(rstd[nm2,ne])

    #     #         df0[nm1:-1] = df0[nm1+1:]
    #     #         df0[-1,0] = "{:.2f}".format(np.average(cort[:,ne], weights = wgttmp))
    #     #         df0[-1,1] = "{:.2f}".format(np.average(cors[:,ne], weights = wgttmp))
    #     #         df0[-1,2] = "{:.2f}".format(np.average(rstd[:,ne], weights = wgttmp))
        
    #     #         df = pd.DataFrame(df0, columns = ['temp. corr.', 'spac. corr.', 'std ratio'], index = mnametmp)
    #     #         df.to_csv(csvfile)
                
    #     #     if nm1 == 0:
    #     #         df2 = np.average(np.array([cort,cors,rstd]), axis=1, weights = wgttmp)[np.newaxis]
    #     #     else:
    #     #         df2 = np.vstack((df2, np.average(np.array([cort,cors,rstd]), axis=1, weights = wgttmp)[np.newaxis]))

    #     # df2 = np.vstack((df2, np.mean(df2, axis=0)[np.newaxis]))

    #     # mnametmp = np.r_[models, ['Multi-Model Mean']]
    #     # model = 'EMS'+str(nmdls).zfill(2)
    #     # csvdir='csv/'+model+'/'            
    #     # for ne in range(2):
    #     #     csvfile = csvdir+model+'_tos_corr_'+str(np.size(models))+'models'+fnadd+'_eof'+str(ne+1)+'_'+scenario+'_'+yearc+'_'+monname+'.csv'
    #     #     print(csvfile)        
    #     #     df = pd.DataFrame(df2.T[ne].T.astype('U4'), columns = ['temp. corr.', 'spac. corr.', 'std ratio'], index = mnametmp)
    #     #     df.to_csv(csvfile)


    #     # df0 = np.tile(' ', (np.size(models), 1)).astype(object)
    #     # for nm in range(np.size(models)):
    #     #     if nesms[nm] == 0:
    #     #         df0[nm] = '--'
    #     #     else:
    #     #         df0[nm,0] = str(nesms[nm])

    #     # df = pd.DataFrame(df0, columns = ['number'], index = models)
    #     # # df.to_csv("CMIP_"+str(nms)+'models_'+str(nss)+'scn.csv')
    #     # df.to_csv('csv/EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_member_'+scenario+'_'+yearc+'_'+monname+'.csv')


    #     # df0 = np.tile(' ', (np.size(models), 7)).astype(object)
    #     # for nm in range(np.size(models)):
    #     #     if nesms[nm] == 0:
    #     #         df0[nm] = '--'
    #     #     else:
    #     #         cort = np.sum(pcnem[nm,m]*pcnem[-1,m], axis=-1)/np.sqrt(np.sum(pcnem[nm,m]*pcnem[nm,m], axis=-1))/np.sqrt(np.sum(pcnem[-1,m]*pcnem[-1,m], axis=-1))
    #     #         cors = np.sum(cvnem[nm,m]*cvnem[-1,m]*areaem[-1], axis=(-2,-1))/np.sqrt(np.sum(cvnem[nm,m]*cvnem[nm,m]*areaem[-1], axis=(-2,-1)))/np.sqrt(np.sum(cvnem[-1,m]*cvnem[-1,m]*areaem[-1], axis=(-2,-1)))

    #     #         df0[nm,0] = "{:.2%}".format(vfrem[nm,m,0])
    #     #         df0[nm,1] = "{:.2f}".format(cort[0])
    #     #         df0[nm,2] = "{:.2f}".format(cors[0])
    #     #         df0[nm,3] = "{:.2%}".format(vfrem[nm,m,1])
    #     #         df0[nm,4] = "{:.2f}".format(cort[1])
    #     #         df0[nm,5] = "{:.2f}".format(cors[1])
    #     #         df0[nm,6] = "{:.2%}".format(1-np.sum(vfrem[nm,m,:2]))

    #     # df = pd.DataFrame(df0, columns = ['contribution', 'temp. corr.', 'spacial corr.', 'contribution', 'temp. corr.', 'spacial corr.', 'res contribution'], index = models)
    #     # # df.to_csv("CMIP_"+str(nms)+'models_'+str(nss)+'scn.csv')
    #     # df.to_csv('csv/EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof12_cntcorr_'+scenario+'_'+yearc+'_'+monname+'.csv')

    #     # df0 = np.tile(' ', (np.size(models), 4)).astype(object)
    #     # for nm in range(np.size(models)):
    #     #     if nesms[nm] == 0:
    #     #         df0[nm] = '--'
    #     #     else:
    #     #         df0[nm,0] = "{:.2%}".format(vfrem[nm,m,0])
    #     #         df0[nm,1] = "{:.2%}".format(vfrem[nm,m,1])
    #     #         df0[nm,2] = "{:.2%}".format(vfrem[nm,m,2])
    #     #         df0[nm,3] = "{:.2%}".format(1-np.sum(vfrem[nm,m,:3]))

    #     # df = pd.DataFrame(df0, columns = ['1st mode', '2nd mode', '3rd mode', 'Res.'], index = models)
    #     # # df.to_csv("CMIP_"+str(nms)+'models_'+str(nss)+'scn.csv')
    #     # df.to_csv('csv/EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof123_cnt_'+scenario+'_'+yearc+'_'+monname+'.csv')

        
    #     # df0 = np.tile(' ', (np.size(models), nes)).astype(object)
    #     # for nm in range(np.size(models)):
    #     #     if nesms[nm] == 0:
    #     #         df0[nm] = '--'
    #     #     else:
    #     #         # covems = np.sum(cvnem[nm,m]*cvnem[nm,m]*areaem[nm], axis=(-2,-1))/np.sum(areaem[nm], axis=(-2,-1))*(yend-ybgn)/(yend-ybgn+1)
    #     #         covems = np.sum(cvnem[nm,m]*cvnem[nm,m]*areaem[nm], axis=(-2,-1))/np.sum(areaem[nm], axis=(-2,-1))*(yend-ybgn-2*ycedg)/(yend-ybgn+1-2*ycedg)
    #     #         for ne in range(nes):
    #     #             df0[nm,ne] = "{:.2e}".format(covems[ne])

    #     # df = pd.DataFrame(df0, columns = titles, index = models)
    #     # # df.to_csv("CMIP_"+str(nms)+'models_'+str(nss)+'scn.csv')
    #     # df.to_csv('csv/EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof1-'+str(nes)+'_var_'+scenario+'_'+yearc+'_'+monname+'.csv')


    #     # # df0 = np.tile(' ', (np.size(models), 2)).astype(object)
    #     # # for nm in range(np.size(models)):
    #     # #     if nesms[nm] == 0:
    #     # #         df0[nm] = '--'
    #     # #     else:
    #     # #         vart = np.sum(tosMVem[nm,m]*areaem[nm])/np.sum(areaem[nm])
    #     # #         varg = np.var(tosgaMAem[nm,m])*np.sum(prjem[nm,m]*prjem[nm,m]*areaem[nm])/np.sum(areaem[nm])

    #     # #         df0[nm,0] = "{:.1%}".format(varg/vart)
    #     # #         df0[nm,1] = "{:.1%}".format(1-varg/vart)

    #     # # df = pd.DataFrame(df0, columns = ['GM', 'Res.'], index = models)
    #     # # # df.to_csv("CMIP_"+str(nms)+'models_'+str(nss)+'scn.csv')
    #     # # df.to_csv('csv/EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_gaprj_cnt_'+scenario+'_'+yearc+'_'+monname+'.csv')



    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof_1st_modes_normga_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
                
    #         nrm = np.sum(cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl])
    #         # print(nrm)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #         # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=vr, cmap = cmo.balance)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=[-2,2,5], cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             nrm = np.sum(cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ygmin, ygmax) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ygmin,ygmax,ygint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()


    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof_1st_modes_normeig_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7)) 
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
                
    #         nrm = np.sqrt(np.sum(cvnem[nmdl,m,0]*cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl]))
    #         # print(nrm)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #         # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=vr, cmap = cmo.balance)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=[-2,2,5], cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+'{:.2f}'.format(nrm)+')')

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             # nrm = np.sum(cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,0], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ygmin, ygmax) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ymin,ymax,yint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()


    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof_2nd_modes_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,1], vr=vr2, cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,1], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,1], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ymin, ymax) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ymin,ymax,yint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()

    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof_2nd_modes_normga_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
                
    #         nrm = np.sum(cvnem[nmdl,m,1]*areaem[nmdl])/np.sum(areaem[nmdl])
    #         # print(nrm)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #         # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=vr, cmap = cmo.balance)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,1]/nrm, vr=vrg2, cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             nrm = np.sum(cvnem[nmdl,m,1]*areaem[nmdl])/np.sum(areaem[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,1], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,1], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ygmin2, ygmax2) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ygmin2,ygmax2,ygint2)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()

    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof_2nd_modes_normeig_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
                
    #         nrm = np.sqrt(np.sum(cvnem[nmdl,m,1]*cvnem[nmdl,m,1]*areaem[nmdl])/np.sum(areaem[nmdl]))
    #         # print(nrm)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #         # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=vr, cmap = cmo.balance)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,1]/nrm, vr=[-4,4,5], cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+'{:.3f}'.format(nrm)+')')

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             # nrm = np.sum(cvnem[nmdl,m,1]*areaem[nmdl])/np.sum(areaem[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,1], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,1], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,1], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ygmin2, ygmax2) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ymin,ymax,yint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()


    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof_3rd_modes_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,2], vr=vr2, cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,2], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,2], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ymin, ymax) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ymin,ymax,yint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()

    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof_3rd_modes_normeig_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
                
    #         nrm = np.sqrt(np.sum(cvnem[nmdl,m,2]*cvnem[nmdl,m,2]*areaem[nmdl])/np.sum(areaem[nmdl]))
    #         # print(nrm)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #         # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=vr, cmap = cmo.balance)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,2]/nrm, vr=[-4,4,5], cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+'{:.3f}'.format(nrm)+')')

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             # nrm = np.sum(cvnem[nmdl,m,1]*areaem[nmdl])/np.sum(areaem[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,1], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,1], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,2], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ygmin2, ygmax2) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ymin,ymax,yint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()


    #     # pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_tosga_prj_normvar_'+ yearc+'_'+monname+'.png'
    #     # print(pngfile)
    #     # # fig = plt.figure(figsize = (13, 7))
    #     # fig = plt.figure(figsize = (11, 2*nrows))
    #     # ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     # for nmdl in range(nmdls+nmadd):
    #     #     # cformy = True
    #     #     if nesms[nmdl] < 1:
    #     #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #     #         continue
    #     #     # cformy = True
    #     #     cformx = True
    #     #     if np.mod(nmdl, ncols) == 0:
    #     #         cformy = True
    #     #     else:
    #     #         cformy = False
    #     #     # # if int(nmdl/ncols) == nrows-1:
    #     #     # if int(nmdl/ncols) > nrows-3:
    #     #     #     cformx = True
    #     #     # else:
    #     #     #     cformx = False
    #     #     nrm = np.std(tosgaMAem[nmdl,m])

    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #     #     ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, nrm*prjem[nmdl,m], vr=vr, cmap = cmo.balance)
    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #     #     # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #     #     # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #     #     # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     # cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     # cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)

    #     # # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # if nrows == 3:
    #     #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # elif nrows == 4:
    #     #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     # for nmdl in range(nmdls+nmadd):
    #     #     if nesms[nmdl] > 0:
    #     #         nrm = np.std(tosgaMAem[nmdl,m])
    #     #         # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,0], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #     #         axadd.plot(np.arange(ybgn,yend+1), tosgaMAem[nmdl,m]/nrm, color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     # axadd.set_xlim(xmin, xmax)
    #     # axadd.set_ylim(ymin, ymax) 
    #     # # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     # axadd.set_xticks(xlin) 
    #     # axadd.set_yticks(np.linspace(ymin,ymax,yint)) 
    #     # axadd.set_title('time series of PCs')
    #     # axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     # for nc in range(ncols):
    #     #     ax[-1,nc].remove()
    #     #     if nc > np.mod(nmdl,ncols):
    #     #         ax[-2,nc].remove()

    #     # # plt.tight_layout()
    #     # plt.savefig(pngfile)    
    #     # plt.close()

    #     # pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_tosga_prj_'+ yearc+'_'+monname+'.png'
    #     # print(pngfile)
    #     # # fig = plt.figure(figsize = (13, 7))
    #     # fig = plt.figure(figsize = (11, 2*nrows))
    #     # ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     # for nmdl in range(nmdls+nmadd):
    #     #     # cformy = True
    #     #     cformx = True
    #     #     if nesms[nmdl] < 1:
    #     #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #     #         continue
    #     #     if np.mod(nmdl, ncols) == 0:
    #     #         cformy = True
    #     #     else:
    #     #         cformy = False
    #     #     # if int(nmdl/ncols) == nrows-1:
    #     #     #     cformx = True
    #     #     # else:
    #     #     #     cformx = False
                
    #     #     # print(nrm)
    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #     #     # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=vr, cmap = cmo.balance)
    #     #     ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, prjem[nmdl,m], vr=[-2,2,5], cmap = cmo.balance)
    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #     #     # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #     #     # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #     #     # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #     #     ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     # cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     # cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # if nrows == 3:
    #     #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # elif nrows == 4:
    #     #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     # for nmdl in range(nmdls+nmadd):
    #     #     if nesms[nmdl] > 0:
    #     #         # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #     #         axadd.plot(np.arange(ybgn,yend+1), tosgaMAem[nmdl,m], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     # axadd.set_xlim(xmin, xmax)
    #     # axadd.set_ylim(ygmin, ygmax) 
    #     # # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     # axadd.set_xticks(xlin) 
    #     # axadd.set_yticks(np.linspace(ygmin,ygmax,ygint)) 
    #     # axadd.set_title('time series of PCs')
    #     # axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     # for nc in range(ncols):
    #     #     ax[-1,nc].remove()
    #     #     if nc > np.mod(nmdl,ncols):
    #     #         ax[-2,nc].remove()

    #     # # plt.tight_layout()
    #     # plt.savefig(pngfile)    
    #     # plt.close()


    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tosano'+fnadd+'_eof_1st_modes_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         # cformy = True
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # # if int(nmdl/ncols) == nrows-1:
    #         # if int(nmdl/ncols) > nrows-3:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #         if nmdl == nmdls:
    #             ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[-1,m,0], vr=vr, cmap = cmo.balance)
    #         else:
    #             ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]-cvnem[-1,m,0], vr=vr, cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)

    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,0], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,0]-pcnem[-1,m,0], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(0.1*ymin, 0.1*ymax) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(0.1*ymin,0.1*ymax,yint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()


    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tosano'+fnadd+'_eof_1st_modes_normga_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     nrm0 = np.sum(cvnem[-1,m,0]*areaem[-1])/np.sum(areaem[-1])
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
                
    #         nrm = np.sum(cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl])
    #         # print(nrm)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
    #         # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=vr, cmap = cmo.balance)
    #         if nmdl == nmdls:
    #             ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[-1,m,0]/nrm0, vr=[-2,2,5], cmap = cmo.balance)        
    #         else:
    #             ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm-cvnem[-1,m,0]/nrm0, vr=[-2,2,5], cmap = cmo.balance)            
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             nrm = np.sum(cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0]-nrm0*pcnem[-1,m,0], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ygamin, ygamax) 
    #     axadd.set_yticks(np.linspace(ygamin,ygamax,ygint)) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()


    #     lonbgn = 120; lonend = 160; lonint = 20
    #     latbgn = 20; latend = 60; latint = 20
    #     ibgn = np.argmin(np.abs(lon-0.5-lonbgn)); iend = np.argmin(np.abs(lon+0.5-lonend))+1
    #     jbgn = np.argmin(np.abs(lat-0.5-latbgn)); jend = np.argmin(np.abs(lat+0.5-latend))+1
    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tosano_JPN'+fnadd+'_eof_1st_modes_normga_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     nrm0 = np.sum(cvnem[-1,m,0]*areaem[-1])/np.sum(areaem[-1])
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
                
    #         nrm = np.sum(cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl])
    #         # print(nrm)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, xlim = [lonbgn,lonend], ylim = [latbgn,latend], lon_interval=lonint, lat_interval=latint)
    #         # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,0]/nrm, vr=vr, cmap = cmo.balance)
    #         if nmdl == nmdls:
    #             ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon[ibgn:iend], lat[jbgn:jend], cvnem[-1,m,0,jbgn:jend,ibgn:iend]/nrm0, vr=[-2,2,5], cmap = cmo.balance)        
    #         else:
    #             ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon[ibgn:iend], lat[jbgn:jend], cvnem[nmdl,m,0,jbgn:jend,ibgn:iend]/nrm-cvnem[-1,m,0,jbgn:jend,ibgn:iend]/nrm0, vr=[-2,2,5], cmap = cmo.balance)            
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             nrm = np.sum(cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0]-nrm0*pcnem[-1,m,0], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ygamin, ygamax) 
    #     axadd.set_yticks(np.linspace(ygamin,ygamax,ygint)) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()

    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos_JPN'+fnadd+'_eof_1st_modes_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         # cformy = True
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # # if int(nmdl/ncols) == nrows-1:
    #         # if int(nmdl/ncols) > nrows-3:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, xlim = [lonbgn,lonend], ylim = [latbgn,latend], lon_interval=lonint, lat_interval=latint)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon[ibgn:iend], lat[jbgn:jend], cvnem[nmdl,m,0,jbgn:jend,ibgn:iend], vr=vr, cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)

    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,0], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,0], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ymin, ymax) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ymin,ymax,yint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()


    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos_JPN'+fnadd+'_eof_1st_modes_normga_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
                
    #         nrm = np.sum(cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl])
    #         # print(nrm)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, xlim = [lonbgn,lonend], ylim = [latbgn,latend], lon_interval=lonint, lat_interval=latint)
    #         # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon[ibgn:iend], lat[jbgn:jend], cvnem[nmdl,m,0]/nrm, vr=vr, cmap = cmo.balance)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon[ibgn:iend], lat[jbgn:jend], cvnem[nmdl,m,0,jbgn:jend,ibgn:iend]/nrm, vr=[-2,2,5], cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             nrm = np.sum(cvnem[nmdl,m,0]*areaem[nmdl])/np.sum(areaem[nmdl])
    #             # axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), nrm*pcnem[nmdl,m,0], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ygmin, ygmax) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ygmin,ygmax,ygint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()


    #     pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos_JPN'+fnadd+'_eof_2nd_modes_'+ yearc+'_'+monname+'.png'
    #     print(pngfile)
    #     # fig = plt.figure(figsize = (13, 7))
    #     fig = plt.figure(figsize = (11, 2*nrows))
    #     ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    #     for nmdl in range(nmdls+nmadd):
    #         # cformy = True
    #         if nesms[nmdl] < 1:
    #             ax[int(nmdl/ncols),np.mod(nmdl, ncols)].remove()
    #             continue
    #         cformx = True
    #         if np.mod(nmdl, ncols) == 0:
    #             cformy = True
    #         else:
    #             cformy = False
    #         # if int(nmdl/ncols) == nrows-1:
    #         #     cformx = True
    #         # else:
    #         #     cformx = False
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].add_feature(cfeature.LAND, color = 'w')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].coastlines(lw=0.5)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, xlim = [lonbgn,lonend], ylim = [latbgn,latend], lon_interval=lonint, lat_interval=latint)
    #         ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon[ibgn:iend], lat[jbgn:jend], cvnem[nmdl,m,1,jbgn:jend,ibgn:iend], vr=vr2, cmap = cmo.balance)
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
    #         # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
    #         # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
    #         ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl])

    #     cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    #     cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
    #     # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     if nrows == 3:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
    #     elif nrows == 4:
    #         axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])


    #     for nmdl in range(nmdls+nmadd):
    #         if nesms[nmdl] > 0:
    #             # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,1], color = cm.viridis(nmdl/nmdls), label = modelfs[nmdl])
    #             axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,1], color = cols[nmdl], linestyle = lntyp[nmdl], label = modelfs[nmdl])
    #     axadd.set_xlim(xmin, xmax)
    #     axadd.set_ylim(ymin, ymax) 
    #     # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
    #     axadd.set_xticks(xlin) 
    #     axadd.set_yticks(np.linspace(ymin,ymax,yint)) 
    #     axadd.set_title('time series of PCs')
    #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        
    #     for nc in range(ncols):
    #         ax[-1,nc].remove()
    #         if nc > np.mod(nmdl,ncols):
    #             ax[-2,nc].remove()

    #     # plt.tight_layout()
    #     plt.savefig(pngfile)    
    #     plt.close()


def rmn(var, nrm, axis=0):
    if np.size(np.shape(var)) == 1:
        varrm = np.convolve(var, np.ones(nrm)/nrm, mode = 'valid')
    else:
        if axis==0:
            varrm = var[nrm-1:]/nrm
            for n in range(1, nrm):
                varrm = varrm + var[nrm-n-1:-n]/nrm
            
    return varrm 
        
    
def configulation():
    global ifdir, esms, ofbase, ofbasew, mdir

    ifdir = varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/'
    scdir = ifc.scnr2scnrdir(scenario)
    TID = ifc.TableID(varname)
    mdir = ifdir+scdir+scenario+'/'+TID+'/'+varname+'/'+model
    if os.path.isdir(mdir):
        esms = np.sort(os.listdir(mdir)).astype(object)
        esma = np.array([], 'object')
        esmb = np.array([], 'object')
        esmc = np.array([], 'object')
        for esm in esms:
            fnameins = ifc.input_file_cmip(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = True, showcomment=False)
            if int(np.sort(fnameins)[-1][-9:-5]) < yend:
                continue
            if int(np.sort(fnameins)[0][-16:-12]) > ybgn:
                continue
            if ('CanESM5' in model)*('p1f' in esm):
                continue
            if ('CNRM-ESM2-1' in model)*('126' in scenario)*('r4' in esm):
                continue
            if esm[2] == 'i':
                if (esm[3:5] == '1p'):
                    esma = np.append(esma, esm)        
                # esma = np.append(esma, esm)        
            if esm[3] == 'i':
                esmb = np.append(esmb, esm)
            if esm[4] == 'i':
                esmc = np.append(esmc, esm)
        esms = np.r_[esma, esmb, esmc]
        # print(esms)        
    else:
        esms = []
    
def data():
    global lon, lat, depth
    global tos, tosems, tosM, tosS
    global tosga, tosgaems, tosgaM, tosgaS, tosgamonM, tosgamonS, tosgaannM, tosgaannS
    global scenario
    global nesm
    global thetao, depth, dz, km

    # nesm = np.size(esms)
    if os.path.isdir(mdir+'/001-'+str(nesm).zfill(3)+'EM') == False:
        cem.main(model, scenario, varname, nesm)
    if nesm == 1:
        fnameins = ifc.input_file_cmip(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, spf = False, showcomment=False)
    else:
        fnameins = ifc.input_file_cmip(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = '001-'+str(nesm).zfill(3)+'EM', spf = False, showcomment=False)
    lon, lat, time, tosM = ifc.var_func_2D(fnameins, varname, ybgn, yend)
    tosM = tosM.reshape(-1,12,180,360)

def ReadEOF(mbgn, mend, model, varname, scenario, esms, ybgn, yend, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, ycedg = 0, nes = -1, cout = False):
    
    if mbgn == 0:
        ofegv, ofscr, ofptn, ofclm = vout.outputfiles(model, varname, scenario, esms, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = True, ycedg = ycedg)

        if os.path.isfile(ofegv):
            lon, lat, egvm, pcnm, cvnm, tosMM = vout.ReadFile(ofegv, ofscr, ofptn, ofclm, varname)
        else:
            if cout:
                vout.main(model, varname, scenario, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = True, cout = cout, ycedg = ycedg, esms = esms)        
                lon, lat, egvm, pcnm, cvnm, tosMM = vout.ReadFile(ofegv, ofscr, ofptn, ofclm, varname)
            else:
                lon, lat, egvm, pcnm, cvnm, tosMM = vout.main(model, varname, scenario, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = True, cout = False, ycedg = ycedg, esms = esms)        
        
        
        egvm  = egvm[:,np.newaxis]
        pcnm  = pcnm[:,np.newaxis]
        cvnm  = cvnm[:,np.newaxis]
        tosMM = tosMM[np.newaxis]

    if mend > 0:
        ofegv, ofscr, ofptn, ofclm = vout.outputfiles(model, varname, scenario, esms, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, ycedg = ycedg)      
        if mbgn == 0:
            pcnm0  = pcnm.copy()
            egvm0  = egvm.copy()
            cvnm0  = cvnm.copy()
            tosMM0 = tosMM.copy()

        if os.path.isfile(ofegv):
            lon, lat, egvm, pcnm, cvnm, tosMM = vout.ReadFile(ofegv, ofscr, ofptn, ofclm, varname)
        else:
            if cout:
                vout.main(model, varname, scenario, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, cout = cout, ycedg = ycedg, esms = esms)        
                lon, lat, egvm, pcnm, cvnm, tosMM = vout.ReadFile(ofegv, ofscr, ofptn, ofclm, varname)
            else:
                lon, lat, egvm, pcnm, cvnm, tosMM = vout.main(model, varname, scenario, ybgn, yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, cout = cout, ycedg = ycedg, esms = esms)     

        # if mbgn == 0:        
        #     egvm = np.concatenate([egvm0, egvm[:,np.maximum(mbgn-1,0):mend]], axis=1)
        #     pcnm = np.concatenate([pcnm0, pcnm[:,np.maximum(mbgn-1,0):mend]], axis=1)
        #     cvnm = np.ma.concatenate([cvnm0, cvnm[:,np.maximum(mbgn-1,0):mend]], axis=1)
        #     tosMM = np.ma.concatenate([tosMM0, tosMM[np.maximum(mbgn-1,0):mend]], axis=0)
        egvm = egvm[:,np.maximum(mbgn-1,0):mend]
        pcnm = pcnm[:,np.maximum(mbgn-1,0):mend]
        cvnm = cvnm[:,np.maximum(mbgn-1,0):mend]
        tosMM = tosMM[np.maximum(mbgn-1,0):mend]
        if mbgn == 0:        
            egvm = np.concatenate([egvm0, egvm], axis=1)
            pcnm = np.concatenate([pcnm0, pcnm], axis=1)
            cvnm = np.ma.concatenate([cvnm0, cvnm], axis=1)
            tosMM = np.ma.concatenate([tosMM0, tosMM], axis=0)
                     
   
    msk = 1-tosMM[0].mask.astype(float)
    area = msk * np.cos(np.deg2rad(lat))[:,np.newaxis]
    # vfrm = np.sum(cvnm * cvnm * area, axis=(-2,-1))/np.sum(cvnm * cvnm * area, axis=(0,-2,-1))
    vfrm = egvm/np.sum(egvm, axis=0)
    tosMVm = np.mean(cvnm * cvnm, axis=0)

    if nes > 0:
        pcnm = pcnm[:nes]
        cvnm = cvnm[:nes]
    egvm = egvm.T
    vfrm = vfrm.T
    pcnm = pcnm.transpose(1,0,2)
    cvnm = cvnm.transpose(1,0,2,3)
    fnadd = ofptn[ofptn.find('_eofs')+5:ofptn.find('_ptn')]

    return lon, lat, vfrm, pcnm, cvnm, tosMM, tosMVm, area, fnadd 


def MultiPlot(models, scenario, nes, lon, lat, pcnem, cvnem, nesms, ybgn, yend, mbgn, mend, nrms = [], cnrm = '', fnadd = '', ncols = 4, hratio0 = 8, fontsize = 11, fontsizec = 11, xticks = [], yticks = [], vr = [], rt = 10, cem = False):

    import matplotlib.pyplot as plt
    import matplotlib.cm as cm
    import cmocean.cm as cmo
    import cartopy.crs as ccrs
    import cartopy.feature as cfeature
    import matplotlib.ticker as mticker
    import matplotlib.path as mpath
    sys.path.append("../SHARED_SCRIPT")    
    import map_cartopy as mc

    nmdls = np.size(models)
    if cem:
        nmadd = 1
    else:
        nmadd = 0

    nrows = int((nmdls+nmadd+2-1)/ncols+1)
    nncols = ncols
    nnrows = nrows+1
    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    hratio = hratio0*np.ones(nnrows); hratio[-1] = 1
    gs_kw = dict(height_ratios = hratio) 
    wdt = 1/nncols

    figdir = 'fig/cmip6/EMS'+str(nmdls).zfill(2)+'/'+scenario+'/tos/EMS/'
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)

    yearc = str(ybgn) +'-'+ str(yend)

    plt.rcParams['font.size'] = fontsize   
    lntyp, cols = LineDefault(nmdls, linecolor = cm.viridis, cem = cem)

    for mon in range(mbgn, mend+1):
        # m = mon - 1
        m = mon - mbgn
        if mon == 0:
            monname = 'annmean'
        else:
            monname = str(mon).zfill(2)

        vr0 = vr.copy()
        for ne in range(nes):
            xticks, yticks, vr = FigRangeDefault(scenario, ne, ybgn, yend, xticks=xticks, yticks=yticks, vr=vr0, cnrm = cnrm)
            
            ordinal = (lambda n: "%d%s" % (n, "tsnrhtdd"[(n / 10 % 10 != 1) * (n % 10 < 4) * n % 10::4]))(ne+1)
            
            pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof_'+ordinal+'_modes'+cnrm+'_'+yearc+'_'+monname+'.png'
            print(pngfile)
            # fig = plt.figure(figsize = (13, 7))
            fig = plt.figure(figsize = (11, 2*nrows))
            ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
            for nmdl in range(nmdls):
                # cformy = True
                if nesms[nmdl] < 1:
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].remove()
                    continue
                # cformy = True
                cformx = True
                if np.mod(nmdl, ncols) == 0:
                    cformy = True
                else:
                    cformy = False
                    # # if int(nmdl/ncols) == nrows-1:
                    # if int(nmdl/ncols) > nrows-3:
                    #     cformx = True
                    # else:
                #     cformx = False
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].add_feature(cfeature.LAND, color = 'w')
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].coastlines(lw=0.5)
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
                ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,ne], vr=vr, cmap = cmo.balance)
                ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
                
                # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
                # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
                # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
                if np.size(nrms) == 0:
                    ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl])
                else:
                    ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl]+' ('+'{:.2f}'.format(nrms[nmdl,m,ne])+')')
            cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
            cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
                
            # if nrows == 3:
            #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            # elif nrows == 4:
            #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])

            axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+(0.9-0.15*nrows)*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            
            # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])

            for nmdl in range(nmdls):
                # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,ne], 'k')
                if nesms[nmdl] > 0:
                    axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl])
            axadd.set_xlim(xticks[0], xticks[-1])
            axadd.set_ylim(yticks[0], yticks[-1]) 
            # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
            axadd.set_xticks(xticks) 
            axadd.set_yticks(yticks) 
            axadd.set_title('time series of PCs')
            if np.mod(nmdls, ncols)  > 1:
                axadd.legend(loc='lower left', bbox_to_anchor=(1.15, -0.3, 0.7, 1.4), ncol = 1, fontsize=fontsizec)
            else:
                axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)

        
            for nc in range(ncols):
                ax[-1,nc].remove()
                if nc > np.mod(nmdl,ncols):
                    ax[-2,nc].remove()

            # plt.tight_layout()
            plt.savefig(pngfile)    
            plt.close()


def FigRangeDefault(scenario, ne, ybgn, yend, xticks = [], yticks = [], vr = [], cnrm = ''):

    xmin = ybgn - np.mod(ybgn,5); xmax = yend - np.mod(yend,-5); xint = 6
    if xmin==1850:
        if xmax==2015:
            xint = 4
        elif xmax == 2030:
            xint = 4
    elif xmin==1855:
        if xmax==2010:
            xmin = 1850; xmax = 2015; xint = 4
        elif xmax==2030:
            xmin = 1850; xmax = 2030; xint = 4
    elif xmin == 1995:
        if xmax == 2095:
            xint = 5
            xmax = 2100; xint = 4
        else:
            xint = 6
        # xint = 3            
    elif xmin == 2015:
        if xmax == 2100:
            xmin = 2010; xint = 4
    elif xmin == 2020:
        if xmax == 2095:
            xmax = 2100; xint = 5

    if cnrm == '_normga':
        if ne == 0:
            vr0 = [-2, 2, 5]
        else:
            vr0 = [-4.e1, 4.e1, 5]
        if scenario == 'historical':
            ymin = -.4; ymax = .8; yint = 4
        elif scenario == 'ssp126':
            ymin = -1.; ymax = 1.; yint = 5
        elif scenario == 'ssp245':
            ymin = -1.2; ymax = 1.2; yint = 5
        elif scenario == 'ssp585':            
            ymin = -2.6; ymax = 2.6; ygint = 5
    elif cnrm == '_normeig':        
        if ne == 0:
            vr0 = [-2, 2, 5]
        else:
            vr0 = [-4, 4, 5]
        ymin = -3; ymax = -ymin; yint = 7
    else:
        ymin = -3; ymax = -ymin; yint = 7
        if scenario == 'historical':
            vr0 = [-.4, .4, 5]
        elif scenario == 'ssp126':
            vr0 = [-.6, .6, 5]
        elif scenario == 'ssp245':
            vr0 = [-.9, .9, 7]
        elif scenario == 'ssp585':
            vr0 = [-1.8, 1.8, 7]

    if np.size(xticks) == 0:
        xticks = np.linspace(xmin, xmax, xint)
    if np.size(yticks) == 0:
        yticks = np.linspace(ymin, ymax, yint)
    if np.size(vr) == 0:
        vr = vr0
        
    return xticks, yticks, vr

def LineDefault(nmdls, linecolor = cm.viridis, cem = False):
    lntyp0 = ['solid', 'dashed', 'dotted']
    nln = np.size(lntyp0)
    ncol = int((nmdls-1)/nln+1)
    # cols0 = list(map(lambda n: cm.viridis(n), np.arange(ncol)/(ncol-1)))
    cols0 = list(map(lambda n: linecolor(n), np.arange(ncol)/(ncol-1)))
    if cem:
        lntyp = np.r_[np.tile(lntyp0, ncol)[:nmdls], ['solid']]
        cols = np.vstack((np.repeat(cols0, nln, axis=0)[:nmdls], cm.gray(0.)))
    else:
        lntyp = np.tile(lntyp0, ncol)[:nmdls]
        cols = np.repeat(cols0, nln, axis=0)[:nmdls]

    return lntyp, cols 

if __name__ == '__main__':
    # main()
    for scenario in scenarios:
        for varname in varnames:            
            main()
            # pass

