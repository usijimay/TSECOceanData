import os
import sys
import numpy as np
import netCDF4 
import subprocess
import calendar
from memory_profiler import profile
pldir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(pldir+'.')
import figconf as ff
# import tos_eof_em_em_mm as teem
sys.path.append(pldir+"../cmip")
import cmip.cmip_data as cd
import esms_user as em
import var2d_eof_em_em_out as vout
import tostrnd2thetaosotrnd as tos23d
sys.path.append(pldir+"../ANL/filter")
import lowpass as lp
sys.path.append(pldir+"../io_interface")
import io_interface.nc_write as ncw
sys.path.append(pldir+"../map")
sys.path.append(pldir+"../machine")
import varsrv
sys.path.append(pldir+"../obs")    
import obs.read_sst_module as rs    
import calendar    
import FigureModule as FM
import matplotlib.cm as cm


# ybgn = 1850; yend = 2100
# ybgnt = 1961; yendt = 2020
# # ybgnt = 1960; yendt = 2019
# ybgno = ybgn; yendo = 2021

# tgt = 'hist'
# # tgt = 'ssps'
# # tgt = 'ssp585'

# if 'hist' in tgt:
#     ybgnp = 1855; yendp = 2025; ycedgp = 5
#     scenarios = ['ssp245']
#     # models = ['ACCESS-CM2', 'CanESM5', 'CNRM-CM6-1', 
#     #           'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
#     #           'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
#     models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
#               'IPSL-CM6A-LR', 'MIROC6', 
#               'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
#     # ness = [[2,1,1,2,1,2,1,2,2], [2,1,1,2,1,2,1,2,2], [2,1,1,2,1,2,1,2,2]]
#     cem = True
#     cscl = True
# else:
#     ybgnp = 1995; yendp = 2095; ycedgp = 5
#     ybgnt = 1995; yendt = 2014
#     if '585' in tgt:
#         scenarios = ['ssp585']
#         models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
#                   'IPSL-CM6A-LR', 'MIROC6', 
#                   'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
#         # ness = [[1,2,2,1,1,2,2,2,1], [1,1,1,1,1,1,1,1,1], [1,1,1,1,1,1,1,1,1]]
#         cem = True
#         cscl = True
#     else:
#         scenarios = ['ssp126', 'ssp245']        
#         # models = ['CESM2', 'IPSL-CM6A-LR', 
#         #           'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']
#         # ness = [[2,1,2,2,2], [1,1,1,1,1], [1,1,1,1,1]]
#         models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
#                   'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']

#         # scenarios = ['ssp245']        
#         # models = ['MPI-ESM1-2-LR', 'MRI-ESM2-0']
#         # ness = [[2,2,1,2,2,2], [1,1,1,1,1,1], [1,1,1,1,1,1]]
#         cem = False
#         cscl = False

# clp = True
# lpt = 'butter'; order = 1; coy = 10
# ctd = False
# tdt = 'linear'
# clpp = False
# # clpp = True
# cout = False
# cscl = True
# cann = False
# # cann = True
# # nes0 = -999
# nes0 = 2

dpi = None
# dpi = 900
nf = 12

def main(dpi = None, nf = 12):

    figdir = ff.figdir(dpi = dpi)
    
    # figdir = 'fig/20250919/'
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)        
    
    ybgnp = 1995; yendp = 2095; ycedgp = 5
    models = ['CESM2', 'CNRM-CM6-1', 'IPSL-CM6A-LR', 
              'MIROC6', 'MPI-ESM1-2-LR', 'MRI-ESM2-0']

    # pngfile = figdir+'fig12.png'
    pngfile = figdir+'fig'+str(nf)+'.png'        
    plot2D(pngfile, 2, 'ssps', models, 'ssp126', 'tos',  ybgnp, yendp, ybgn = ybgnp, yend = 2100, ycedgp = ycedgp, clp = True, nes0=2, dpi = dpi)

    # pngfile = figdir+'fig13.png'
    pngfile = figdir+'fig'+str(nf+1)+'.png'        
    plot2D(pngfile, 2, 'ssps', models, 'ssp245', 'tos',  ybgnp, yendp, ybgn = ybgnp, yend = 2100, ycedgp = ycedgp, clp = True, nes0=2, dpi = dpi)


    models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    
    # pngfile = figdir+'fig14.png'
    pngfile = figdir+'fig'+str(nf+2)+'.png'        
    plot2D(pngfile, 2, 'ssps', models, 'ssp585', 'tos',  ybgnp, yendp, ybgn = ybgnp, yend = 2100, ycedgp = ycedgp, clp = True, nes0=2, dpi = dpi)    

    
def plot2D(pngfile, mon, tgt, models, scenario, varname, ybgnp, yendp, ycedgp = 0, ybgn = 1850, yend =2100, ybgnt = 1961, yendt = 2020, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False, nes0 = -999, ctime = True, xticks = [], ctext = True, ncols = 4, fsizex0 = 8, fsizey0 = 1.5, fontsize = 11, cabbr = False, cformx = True, cformy = True, dpi = None):

    nms = np.size(models)
    for nm in range(nms):
        model = models[nm]
        esms = em.esms_user(scenario, model, ybgn, yend)     
        nes = 2
        
        ifscr, ifptn, ifclm, lon, lat, pcnm, cvnm, tosMM, area = tos23d.ReadEOF(model, scenario, esms, ybgnp, yendp, nes, clp = True, ycedg = ycedgp, cout = False, cann = False)
        if ctext:
            pcnm = tos23d.ReadTosTrndExtend(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, clp = True, nes0 = nes, cann = False)
            
        nesm = np.size(esms)
        esmout = cd.EsmEMout(esms)                            

        pcnm = pcnm.transpose(2,0,1)[mon-1][:,ybgn-1850:yend+1-1850]
        cvnm = cvnm.transpose(1,0,2,3)[mon-1]
        nrm0 = np.sqrt(np.sum(cvnm*cvnm*area, axis = (-2,-1))/np.sum(area, axis=(-2,-1)))
        cvnm = (cvnm.T/nrm0.T).T
        if nm == 0:
            nesms = nesm
            pcnem  = [pcnm]
            cvnem  = [cvnm]            
            nrmem0 = [nrm0]            
            areaem = area[np.newaxis]
            nesem = np.array([nes])
        else:
            nesms += nesm
            pcnem.append(pcnm)
            cvnem.append(cvnm)            
            nrmem0.append(nrm0)            
            areaem = np.vstack((areaem, area[np.newaxis]))
            nesem = np.r_[nesem, np.array([nes])]

    if np.size(xticks) == 0:
        if tgt == 'hist':
            # xticks = np.linspace(1850,2025,6)
            xticks = np.arange(1850,2025,50)
            xmin = 1850; xmax = 2025
            fsizey0 = 1.5
        else:
            # xticks = np.linspace(1995,2100,4)
            # xticks = np.arange(2000,2101,50)
            xticks = np.arange(2010,2101,30)            
            xmin = 1995; xmax = 2100
            fsizey0 = 1.6
            
    FM.MultiPlot2DSD(pngfile, models, nesem, lon, lat, pcnem, cvnem, ybgn, yend, xmin = xmin, xmax=xmax, nrms = nrmem0, xticks = xticks, yticks = np.linspace(-3,3,7), vr = [[-2, 2, 5], [-4,4,5]], ctime = True, fsizey0 = fsizey0, dpi = dpi)


# def ProjMultiPlots(tgt, models, scenario, varnames, ybgnp, yendp, ycedgp = 0, ybgn = 1850, yend =2100, ybgnt = 1961, yendt = 2020, cscl = True, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False, nes0 = 2, ctime = True, cfss = False, cf3d = False, cf2d = False, kr = [0,6,9], xticks = [], ctext = True, ncols = 4, fsizex0 = 8.26772, fsizey0 = 1.5, fontsize = 11, cabbr = False, cformx = True, cformy = True, cformz = True):

#     import calendar    
#     import FigureModule as FM
#     import matplotlib.cm as cm
    
#     if cann:
#         day = calendar.mdays[1:]
#         mbgn = 0; mend = 0
#         monnames = ['']
#     else:
#         mbgn = 1; mend = 12
#         # monnames = calendar.month_abbr[mbgn:mend+1]
#         monnames = list(map(lambda x: str(int(x)).zfill(2), 1+np.arange(12)))
        
#     nms = np.size(models)
#     for varname in varnames:
#         for nm in range(nms):
#             model = models[nm]
#             esms = em.esms_user(scenario, model, ybgn, yend)             
#             ifscr, ifptn, ifclm, lon, lat, pcnm, cvnm, tosMM, area = ReadEOF(model, scenario, esms, ybgnp, yendp, nes, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedgp, cout = False, cann = cann)
#             if ctext:
#                 pcnm = ReadTosTrndExtend(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, nes0 = nes0, cann = cann)
#             if cf3d:
#                 lon, lat, depth, varcm, trn = Read3dTrnd(tgt, model, scenario, esms, varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, nes0 = nes0)

#             nesm = np.size(esms)
#             esmout = cd.EsmEMout(esms)                            
#             if cf2d:
#                 fnameins = cd.datafiles(varname+'hga', model, scenario, ybgn = ybgnp, yend = yendp, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM', regrid = True, nlev = 28, suff = '.dat') 
#                 yfbgn = int(fnameins[0][-17:-13])
#                 for fname in fnameins:
#                     hga0 = np.fromfile(fname, '<f').reshape(-1,12,28)
#                     if fname == fnameins[0]:
#                         hga = hga0.T[kr].T
#                     else:
#                         hga = np.vstack((hga, hga0.T[kr].T))
#                 hga = hga[ybgnp-yfbgn:yendp-yfbgn+1] 
#                 hga = hga - np.mean(hga[ybgnt-ybgnp:yendt-ybgnp+1] , axis=0)

#             if cann:
#                 pcnm = pcnm[:,:,np.newaxis]
#                 cvnm = cvnm[:,np.newaxis]
#                 if cf3d:
#                     trn = trn[:,np.newaxis]
#                 if cf2d:
#                     hga = np.average(hga, axis=1, weights = day)[:,np.newaxis]

#             pcnm = pcnm.transpose(2,0,1)
#             cvnm = cvnm.transpose(1,0,2,3)
#             nrm0 = np.sqrt(np.sum(cvnm*cvnm*area, axis = (-2,-1))/np.sum(area, axis=(-2,-1)))
#             cvnm = (cvnm.T/nrm0.T).T
#             if cf3d:            
#                 trnk = trn[:,:,kr]
#                 trnk = trnk.transpose(1,0,2,3,4)
#                 nrm = np.sqrt(np.sum(trnk[:,:,0]*trnk[:,:,0]*area, axis = (-2,-1))/np.sum(area, axis=(-2,-1)))
#                 trnk = (trnk.T/nrm.T).T            
#             if cf2d:
#                 areak = ((1-trnk[0,0].mask.astype(np.float)) * np.cos(np.deg2rad(lat))[:,np.newaxis]).data
#                 rhga = np.sum(((np.sum(trnk.data * areak, axis=(-2,-1))/np.sum(areak, axis=(-2,-1))).T[:,np.newaxis] * pcnm.T[np.newaxis])[:,:,:nes], axis=2)
#                 rhga = rhga - np.mean(rhga[:,ybgnt-ybgnp:yendt-ybgnp+1], axis=1)[:,np.newaxis]                

#             if nm == 0:
#                 nesms = nesm
#                 pcnem  = [pcnm]
#                 cvnem  = [cvnm]            
#                 nrmem0 = [nrm0]            
#                 if cf3d:
#                     trnem  = [trnk]
#                     nrmem = [nrm]
#                 if cf2d:
#                     rhgaem  = rhga[np.newaxis]
#                     hgaem  = hga[np.newaxis]
#                 areaem = area[np.newaxis]
#                 nesem = np.array([nes])
#             else:
#                 nesms += nesm
#                 pcnem.append(pcnm)
#                 cvnem.append(cvnm)            
#                 nrmem0.append(nrm0)            
#                 if cf3d:            
#                     trnem.append(trnk)
#                     nrmem.append(nrm)
#                 if cf2d:
#                     rhgaem = np.vstack((rhgaem, rhga[np.newaxis]))
#                     hgaem = np.vstack((hgaem, hga[np.newaxis]))
#                 areaem = np.vstack((areaem, area[np.newaxis]))
#                 nesem = np.r_[nesem, np.array([nes])]

#         if varname == varnames[0]:
#             cvnems  = [cvnem]            
#             nrmem0s = [nrmem0]
#             if cf3d:
#                 trnems  = [trnem]
#                 nrmems = [nrmem]
#             if cf2d:
#                 rhgaems  = rhgaem[np.newaxis]
#                 hgaems  = hgaem[np.newaxis]
#         else:
#             cvnems.append(cvnem)            
#             nrmem0s.append(nrmem0)            
#             if cf3d:            
#                 trnems.append(trnem)
#                 nrmems.append(nrmem)
#             if cf2d:
#                 rhgaems = np.vstack((rhgaems, rhgaem[np.newaxis]))
#                 hgaems = np.vstack((hgaems, hgaem[np.newaxis]))
                
#     if np.size(xticks) == 0:
#         if tgt == 'hist':
#             # xticks = np.linspace(1850,2030,4)
#             xticks = np.linspace(1850,2025,6) 
#         else:
#             xticks = np.linspace(1995,2100,4)


            
# def main(tgt, models, scenario, ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend =2100, ybgnt = 1961, yendt = 2020, cscl = True, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False, esmsem = [], nes0 = -999, renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):

#     nms = np.size(models)    
#     for nm in range(nms):
#         model = models[nm]
#         print(model, scenario)
#         if np.size(esmsem) == 0:
#             esms = em.esms_user(scenario, model, ybgn, yend)     
#         else:
#             esms = esmsem[model]
#         if nes0 == -999:
#             nes = em.neof_user(tgt, scenario, model)  
#         else:
#             nes = nes0

#         ifegv,  ifscr,  ifptn,  ifclm  = vout.outputfiles(model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, ycedg = ycedgp)

#         for varname in ['thetao', 'so']:
#             ofclm = ifclm.replace('tos', varname)
#             if os.path.isfile(ofclm) == False:
#                 renew = True
#             for ne in range(nes):                
#                 ofptn = ifptn.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')                        
#                 if os.path.isfile(ofptn) == False:
#                     renew = True
#         if cscl:
#             if tgt == 'hist':
#                 ofscl = ifscr.replace('scr', 'sclfct_'+str(ybgnt)+'-'+str(yendt)+'_obstrnd')
#             elif 'ssp' in tgt:
#                 ofscl = ifscr.replace('scr', 'sclfct_aw')
#             if os.path.isfile(ofscl) == False:
#                 renew = True            
                    

#         ifegv0, ifscr0, ifptn0, ifclm0 = vout.outputfiles(model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, ycedg = ycedgp, user = user0)
#         ofscr0 = ifscr0.replace('.dat', '_extend_'+str(ybgn)+'-'+str(yend)+'.dat')        

#         if os.path.isfile(ofscr0) == False:
#             ccp0 = False
#             clnk = False

#         for varname in ['thetao', 'so']:
#             ofclm0 = ifclm0.replace('tos', varname)
#             if os.path.isfile(ofclm0) == False:
#                 ccp0 = False
#                 clnk = False
                
#             for ne in range(nes):                
#                 ofptn0 = ifptn0.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')                        
#                 if os.path.isfile(ofptn0) == False:
#                     ccp0 = False
#                     clnk = False
                    
#         if cscl:
#             if tgt == 'hist':
#                 ofscl0 = ifscr0.replace('scr', 'sclfct_'+str(ybgnt)+'-'+str(yendt)+'_obstrnd')
#             elif 'ssp' in tgt:
#                 ofscl0 = ifscr0.replace('scr', 'sclfct_aw')
#             if os.path.isfile(ofscl0) == False:
#                 ccp0 = False
#                 clnk = False

#         if renew:
#             if os.path.isfile(ofscr):
#                 subprocess.run('rm '+ofscr, shell=True)                                
#             for varname in ['thetao', 'so']:
#                 ofclm = ifclm.replace('tos', varname)
#                 if os.path.isfile(ofclm):
#                     subprocess.run('rm '+ofclm, shell=True) 
#                 for ne in range(nes):                
#                     ofptn = ifptn.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')                        
#                     if os.path.isfile(ofptn):
#                         subprocess.run('rm '+ofptn, shell=True)
#             if cscl:
#                 if tgt == 'hist':
#                     ofscl = ifscr.replace('scr', 'sclfct_'+str(ybgnt)+'-'+str(yendt)+'_obstrnd')
#                 elif 'ssp' in tgt:
#                     ofscl = ifscr.replace('scr', 'sclfct_aw')
#                 if os.path.isfile(ofscl):
#                     subprocess.run('rm '+ofscl, shell=True)                    
                        
#             if ccp0:
#                 subprocess.run('cp '+ofscr0+' '+ofscr, shell=True)    
#                 for varname in ['thetao', 'so']:
#                     ofclm  =  ifclm.replace('tos', varname)
#                     ofclm0 = ifclm0.replace('tos', varname)
#                     subprocess.run('cp '+ofclm0+' '+ofclm, shell=True)    
#                     for ne in range(nes):                
#                         ofptn  =  ifptn.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')                        
#                         ofptn0 = ifptn0.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')   
#                         subprocess.run('cp '+ofptn0+' '+ofptn, shell=True)
#                 if cscl:
#                     if tgt == 'hist':
#                         ofscl  =  ifscr.replace('scr', 'sclfct_'+str(ybgnt)+'-'+str(yendt)+'_obstrnd')
#                         ofscl0 = ifscr0.replace('scr', 'sclfct_'+str(ybgnt)+'-'+str(yendt)+'_obstrnd')                        
#                     elif 'ssp' in tgt:
#                         ofscl  =  ifscr.replace('scr', 'sclfct_aw')
#                         ofscl0 = ifscr0.replace('scr', 'sclfct_aw')                        
#                     subprocess.run('cp '+ofscl0+' '+ofscl, shell=True)                            
#             else:
#                 if clnk:
#                     subprocess.run('ln -sfn '+ofscr0+' '+ofscr, shell=True)    
#                     for varname in ['thetao', 'so']:
#                         ofclm  =  ifclm.replace('tos', varname)
#                         ofclm0 = ifclm0.replace('tos', varname)
#                         subprocess.run('ln -sfn '+ofclm0+' '+ofclm, shell=True)    
#                         for ne in range(nes):                
#                             ofptn  =  ifptn.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')                        
#                             ofptn0 = ifptn0.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')   
#                             subprocess.run('ln -sfn '+ofptn0+' '+ofptn, shell=True)
#                     if cscl:
#                         if tgt == 'hist':
#                             ofscl  =  ifscr.replace('scr', 'sclfct_'+str(ybgnt)+'-'+str(yendt)+'_obstrnd')
#                             ofscl0 = ifscr0.replace('scr', 'sclfct_'+str(ybgnt)+'-'+str(yendt)+'_obstrnd')                        
#                         elif 'ssp' in tgt:
#                             ofscl  =  ifscr.replace('scr', 'sclfct_aw')
#                             ofscl0 = ifscr0.replace('scr', 'sclfct_aw')                        
#                         subprocess.run('ln -sfn '+ofscl0+' '+ofscl, shell=True)                              
#                 else:            
#                     ifscr, ifptn, ifclm, lon, lat, pcnm, cvnm, tosMM, area = ReadEOF(model, scenario, esms, ybgnp, yendp, -999, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedgp, cout = cout, cann = cann)

#                     tosM = ReadTos(model, scenario, esms, ybgn, yend, cann = cann)
#                     prjt = PrjTTos(-999, tosM, tosMM, cvnm, area)
#                     prjt[:,ybgnp-ybgn:yendp+1-ybgn] = pcnm
#                     print(ofscr)
#                     prjt.data.reshape(-1).astype('<f').tofile(ofscr)
        
#                     depth, km0 = depthkm0()
#                     for varname in ['thetao', 'so']:
#                         ofclm = ifclm.replace('tos', varname)

#                         ptn, varMM = PrjS3D(model, scenario, varname, esms, ybgnp, yendp, nes, pcnm, km0, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedgp, cann = cann)

#                         if cann:
#                             for ne in range(nes):
#                                 # ofptn = ifptn.replace('tos_eofs', varname+'_tospcsprj')
#                                 ofptn = ifptn.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')
#                                 print(ofptn)
#                                 ncw.write_woa1x1_4d(ofptn, 1+np.arange(1), depth[:km0], lon, lat, ptn.reshape(nes,km0,180,360)[ne:ne+1], varname)    

#                             print(ofclm)
#                             ncw.write_woa1x1_4d(ofclm, 1+np.arange(1), depth[:km0], lon, lat, varMM.reshape(1,km0,180,360), varname)       
#                         else:
#                             for ne in range(nes):
#                                 ofptn = ifptn.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')
#                                 print(ofptn)
#                                 ncw.write_woa1x1_4d(ofptn, 1+np.arange(12), depth[:km0], lon, lat, ptn[ne], varname)
#                             print(ofclm)
#                             ncw.write_woa1x1_4d(ofclm, 1+np.arange(12), depth[:km0], lon, lat, varMM.reshape(12,km0,180,360), varname)       
        
#                     if cscl:
#                         if tgt == 'hist':
#                             tosgaM = ReadANNGMEM(scenario, model, 'tos', esms, ybgn, yend)
#                             fct0 = ScalingFactorHist(ybgnt, yendt, tosgaM[ybgnt-ybgn:yendt-ybgn+1])
#                             ofscl = ifscr.replace('scr', 'sclfct_'+str(ybgnt)+'-'+str(yendt)+'_obstrnd')
#                         elif 'ssp' in tgt:
#                             fct0 = ScalingFactorSSP(scenario, model, esms)
#                             ofscl = ifscr.replace('scr', 'sclfct_aw')
            
#                         print(ofscl)
#                         fct0.reshape(-1).astype('<f').tofile(ofscl)


# def ScalingFactorHist(ybgnt, yendt, sstglbm, cann = True):
#     import calendar
    
#     day = calendar.mdays[1:]    
    
#     sstglbo = rs.read_COBESST2_GM(ybgnt, yendt)  
#     if cann:
#         sstglbo = np.average(sstglbo, axis=1, weights = day)

#     trdo = np.polyfit(np.arange(ybgnt, yendt+1), sstglbo, 1)[0]
#     trdm = np.polyfit(np.arange(ybgnt, yendt+1), sstglbm, 1)[0]

#     fct0 = trdo/trdm
    
#     return fct0

# def ScalingFactorSSP(scenario, model, esms, ybgnr = 1995, yendr = 2014, ybgn = 2081, yend = 2100):
    
#     if ybgnr == 1995:
#         if ybgn == 2081:
#             if '126' in scenario:
#                 aw = 0.9
#             elif '245' in scenario:
#                 aw = 1.8            
#             elif '585' in scenario:
#                 aw = 3.5            

#     tasgaM = ReadANNGMEM(scenario, model, 'tas', esms, ybgnr, yend)
#     trda = np.mean(tasgaM[ybgn-ybgnr:yend-ybgnr+1]) - np.mean(tasgaM[:yendr-ybgnr+1])
#     fct0 = aw/trda
    
#     return fct0

    
# def ReadEOF(model, scenario, esms, ybgnp, yendp, nes, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, ycedg = 0, cout = False, cann = False):

#     ifegv, ifscr, ifptn, ifclm = vout.outputfiles(model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, ycedg = ycedg)      
#     lon, lat, egvm, pcnm, cvnm, tosMM = vout.ReadFile(ifegv, ifscr, ifptn, ifclm, 'tos')
#     if cann:
#         msk = 1-tosMM.mask.astype(float)
#     else:
#         msk = 1-tosMM[0].mask.astype(float)
#     area = msk * np.cos(np.deg2rad(lat))[:,np.newaxis]
#     if nes != -999:
#         pcnm = pcnm[:nes]
#         cvnm = cvnm[:nes]
#     if cann == False:
#         pcnm = pcnm.transpose(0,2,1)

#     return ifscr, ifptn, ifclm, lon, lat, pcnm, cvnm, tosMM, area

# def ReadTos(model, scenario, esms, ybgn, yend, cann = False):

#     nesm = np.size(esms)
#     esmout = cd.EsmEMout(esms)
#     fnameins = cd.datafiles('tos', model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM')
#     lon, lat, time, tosM = cd.ReadData2d(fnameins, 'tos', ybgn, yend)
#     tosM = tosM.reshape(-1,12,180,360)
#     if cann:
#         import calendar
#         day = calendar.mdays[1:]    
#         tosM = np.average(tosM, axis=1, weights=day)

#     return tosM

# @profile()
# def Read3D(model, scenario, varname, esms, ybgn, yend):

#     nesm = np.size(esms)
#     esmout = cd.EsmEMout(esms)
#     fnameins = cd.datafiles(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM', nlev = 28)
#     lon, lat, depth, time, varM = cd.ReadData3d(fnameins, varname, ybgn, yend)
#     varM = varM.reshape(yend-ybgn+1,12,-1,180,360)

#     return varM

# @profile()
# def Read3DMon(model, scenario, varname, esms, ybgn, yend, mon):
#     nesm = np.size(esms)
#     esmout = cd.EsmEMout(esms)
#     fnameins = cd.datafiles(varname, model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM', nlev = 28)
#     lon, lat, depth, time, varM = cd.ReadData3dMon(fnameins, varname, ybgn, yend, mon)
#     # lon, lat, depth, time, varM = cd.ReadData3d(fnameins, varname, ybgn, yend)
#     # varM = varM[mon-1::12]

#     return varM


# def PrjTTos(nes, tosM, tosMM, cvnm, area):

#     if nes == -999:
#         nes = np.shape(cvnm)[0]

#     tosMA = tosM - tosMM
#     for n in range(nes):
#         prjt0 = np.sum(tosMA*cvnm[n]*area, axis=(-2,-1))/np.sum(cvnm[n]*cvnm[n]*area, axis=(-2,-1))
#         if n == 0:
#             prjt = prjt0[np.newaxis]
#         else:
#             prjt = np.vstack((prjt, prjt0[np.newaxis]))

#     return prjt

# def PrjTTos2(nes, tosM, tosMM, cvnm, area):

#     if nes == -999:
#         nes = np.shape(cvnm)[0]

#     tosMA = tosM - tosMM
#     prjt = np.sum(tosMA[np.newaxis]*cvnm[:nes,np.newaxis]*area, axis=(-2,-1))/np.sum(cvnm*cvnm*area, axis=(-2,-1))[:nes,np.newaxis]

#     return prjt

# def ReadANNGMEM(scenario, model, varname, esms, ybgn, yend, cann = True):

#     nesm = np.size(esms)                
#     for n in range(nesm):
#         esm = esms[n]
#         fnameins = cd.datafiles(varname+'ga', model, scenario, ybgn = ybgn, yend = yend, regrid = True, pforcingdir = esm, spf = True, showcomment=False, suff = '.dat')
#         # print(fnameins)


#         ybgn0 = int(np.sort(fnameins)[0][-17:-13])
#         yend0 = int(np.sort(fnameins)[-1][-10:-6])
#         if yend0 < yend:
#             continue
#         if ybgn0 > ybgn:
#             continue
        
#         for nf in range(np.size(fnameins)):
#             if nf == 0:
#                 varga = np.fromfile(fnameins[nf], '<f')
#             else:
#                 varga = np.r_[varga, np.fromfile(fnameins[nf], '<f')]

#         if n == 0:
#             vargaems = varga.copy().reshape(1,-1,12)
#         else:
#             vargaems = np.vstack((vargaems, varga.reshape(1,-1,12)))

#     vargaM = np.mean(vargaems, axis=0)[ybgn-ybgn0:yend-ybgn0+1]
#     if cann:
#         import calendar
#         day = calendar.mdays[1:]    
#         vargaM = np.average(vargaM, axis=1, weights=day)

#     return vargaM

# @profile()
# def PrjS3D(model, scenario, varname, esms, ybgn, yend, nes, pcnm, km0, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedgp, cann = False):
   
#     ybgnr = np.maximum(ybgn-ycedg, 1850)
#     yendr = np.minimum(yend+ycedg, 2100)
   
#     if cann:
#         import calendar
#         day = calendar.mdays    
 
#     for mon in range(1,13):
#         # print(mon)
#         varM = Read3DMon(model, scenario, varname, esms, ybgnr, yendr, mon)[:,:km0]
#         if clp:
#             varM = lp.lowpass(varM, coy, filttyp = lpt)[ybgn-ybgnr:yend-ybgnr+1]
        
#         if cann:
#             if mon == 1:
#                 varMANN = varM * day[mon]/365.
#             else:
#                 varMANN = varMANN + varM * day[mon]/365.

#             if mon == 12:
#                 varMM = np.mean(varMANN, axis=0)
#                 varMA = varMANN - varMM          
#                 for n in range(nes):
#                     ptn0 = np.sum(varMA.T * pcnm[n,:], axis=-1).T/np.sum(pcnm[n,:]**2)
#                     if n == 0:
#                         ptn = ptn0[np.newaxis]
#                     else:
#                         ptn = np.ma.vstack((ptn, ptn0[np.newaxis]))                
#         else:
#             varMM0 = np.mean(varM, axis=0)
#             varMA = varM - varMM0
#             for n in range(nes):
#                 ptnm0 = np.sum(varMA.T * pcnm[n,:,mon-1], axis=-1).T/np.sum(pcnm[n,:,mon-1]**2)
#                 if n == 0:
#                     ptnm = ptnm0[np.newaxis]
#                 else:
#                     ptnm = np.ma.vstack((ptnm, ptnm0[np.newaxis]))
        
#             if mon == 1:
#                 ptn = ptnm[:,np.newaxis]
#                 varMM = varMM0[np.newaxis]
#             else:
#                 ptn = np.ma.concatenate([ptn, ptnm[:,np.newaxis]], axis=1)
#                 varMM = np.ma.vstack((varMM, varMM0[np.newaxis]))

#     return ptn, varMM 

# def depthkm0():

#     depth = np.array([  0.,     10.,   20.,   30.,   50.,   75.,  100.,  125.,  150.,
#                         200.,  250.,  300.,  400.,  500., 600.,  700.,  800.,
#                         900., 1000., 1100., 1200., 1300., 1400., 1500., 1750.,
#                         2000.,2500., 3000., 3500., 4000., 4500., 5000., 5500.])

#     km0 = np.where(depth == 3000.)[0][0] + 1
    
#     return depth, km0

# def ReadTosTrndExtend(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend =2100, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, nes0 = -999, cann = False):

#     ifegv0, ifscr0, ifptn0, ifclm0 = vout.outputfiles(model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, ycedg = ycedgp)      

#     ifscr = ifscr0.replace('.dat', '_extend_'+str(ybgn)+'-'+str(yend)+'.dat')    
#     if cann:
#         scr = np.fromfile(ifscr, '<f').reshape(-1,yend-ybgn+1)
#     else:
#         scr = np.fromfile(ifscr, '<f').reshape(-1,yend-ybgn+1,12)

#     if nes0 != -999:
#         scr = scr[:nes0]

#     return scr

# def Read3dTrnd(tgt, model, scenario, esms, varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = 1850, yend = 2100, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False, nes0 = -999):
#     import netCDF4

#     ifegv0, ifscr0, ifptn0, ifclm0 = vout.outputfiles(model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, ycedg = ycedgp)      

#     if nes0 == -999:
#         nes = em.neof_user(tgt, scenario, model)  
#     else:
#         nes = nes0

#     ifclm = ifclm0.replace('tos', varname)
#     print(ifclm)

#     ncc = netCDF4.Dataset(ifclm, 'r') 
#     lon = ncc.variables['lon'][:]
#     lat = ncc.variables['lat'][:]
#     depth = ncc.variables['depth'][:]
#     km = np.size(depth)    
#     varM = ncc.variables[varname][:]
    
#     for ne in range(nes):
#         ifptn = ifptn0.replace('tos_eofs', varname+'_tospc'+str(ne+1)+'prj')
#         print(ifptn)
#         ncp = netCDF4.Dataset(ifptn, 'r') 
#         if cann:
#             ptn0 = ncp.variables[varname][:].reshape(-1,km,180,360)
#         else:
#             ptn0 = ncp.variables[varname][:].reshape(-1,12,km,180,360)

#         if ne == 0:
#             ptn = ptn0.copy()
#         else:
#             ptn = np.ma.vstack((ptn, ptn0))

#     return lon, lat, depth, varM, ptn

# def ReadScFct(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgnt = 1961, yendt = 2020, cscl = False, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10):

#     ifegv0, ifscr0, ifptn0, ifclm0 = vout.outputfiles(model, 'tos', scenario, esms, ybgnp, yendp, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = False, ycedg = ycedgp)      

#     if tgt == 'hist':
#         ifscl = ifscr0.replace('scr', 'sclfct_'+str(ybgnt)+'-'+str(yendt)+'_obstrnd')
#     elif 'ssp' in tgt:
#         ifscl = ifscr0.replace('scr', 'sclfct_aw')

#     fct = np.fromfile(ifscl, '<f')

#     return fct


# # # kr = [0,9,12]
# def ProjMultiPlot(tgt, models, scenario, varname, ybgnp, yendp, ycedgp = 0, ybgn = 1850, yend =2100, ybgnt = 1961, yendt = 2020, cscl = True, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False, nes0 = -999, ctime = True, cfss = False, cf3d = False, cf2d = False, kr = [0,6,9], xticks = [], ctext = True, ncols = 4, fsizex0 = 13, fsizey0 = 3.5, fontsize = 11, cabbr = False, cformx = True, cformy = True, cformz = True):

#     import calendar    
#     import FigureModule as FM
#     import matplotlib.cm as cm
    
#     if cann:
#         day = calendar.mdays[1:]
#         mbgn = 0; mend = 0
#         monnames = ['']
#     else:
#         mbgn = 1; mend = 12
#         # monnames = calendar.month_abbr[mbgn:mend+1]
#         monnames = list(map(lambda x: str(int(x)).zfill(2), 1+np.arange(12)))
        
#     nms = np.size(models)
#     for nm in range(nms):
#         model = models[nm]
#         esms = em.esms_user(scenario, model, ybgn, yend)     
#         if nes0 == -999:
#             nes = em.neof_user(tgt, scenario, model)  
#         else:
#             nes = nes0
        
#         ifscr, ifptn, ifclm, lon, lat, pcnm, cvnm, tosMM, area = ReadEOF(model, scenario, esms, ybgnp, yendp, nes, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedgp, cout = False, cann = cann)
#         if ctext:
#             pcnm = ReadTosTrndExtend(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, nes0 = nes0, cann = cann)
#         if cf3d:
#             lon, lat, depth, varcm, trn = Read3dTrnd(tgt, model, scenario, esms, varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, nes0 = nes0)

#         nesm = np.size(esms)
#         esmout = cd.EsmEMout(esms)                            
#         if cf2d:
#             fnameins = cd.datafiles(varname+'hga', model, scenario, ybgn = ybgnp, yend = yendp, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM', regrid = True, nlev = 28, suff = '.dat') 
#             yfbgn = int(fnameins[0][-17:-13])
#             for fname in fnameins:
#                 hga0 = np.fromfile(fname, '<f').reshape(-1,12,28)
#                 if fname == fnameins[0]:
#                     hga = hga0.T[kr].T
#                 else:
#                     hga = np.vstack((hga, hga0.T[kr].T))
#             hga = hga[ybgnp-yfbgn:yendp-yfbgn+1] 
#             hga = hga - np.mean(hga[ybgnt-ybgnp:yendt-ybgnp+1] , axis=0)

#         if cann:
#             pcnm = pcnm[:,:,np.newaxis]
#             cvnm = cvnm[:,np.newaxis]
#             if cf3d:
#                 trn = trn[:,np.newaxis]
#             if cf2d:
#                 hga = np.average(hga, axis=1, weights = day)[:,np.newaxis]

#         pcnm = pcnm.transpose(2,0,1)
#         cvnm = cvnm.transpose(1,0,2,3)
#         nrm0 = np.sqrt(np.sum(cvnm*cvnm*area, axis = (-2,-1))/np.sum(area, axis=(-2,-1)))
#         cvnm = (cvnm.T/nrm0.T).T
#         if cf3d:            
#             trnk = trn[:,:,kr]
#             trnk = trnk.transpose(1,0,2,3,4)
#             nrm = np.sqrt(np.sum(trnk[:,:,0]*trnk[:,:,0]*area, axis = (-2,-1))/np.sum(area, axis=(-2,-1)))
#             trnk = (trnk.T/nrm.T).T            
#         if cf2d:
#             areak = ((1-trnk[0,0].mask.astype(np.float)) * np.cos(np.deg2rad(lat))[:,np.newaxis]).data
#             rhga = np.sum(((np.sum(trnk.data * areak, axis=(-2,-1))/np.sum(areak, axis=(-2,-1))).T[:,np.newaxis] * pcnm.T[np.newaxis])[:,:,:nes], axis=2)
#             rhga = rhga - np.mean(rhga[:,ybgnt-ybgnp:yendt-ybgnp+1], axis=1)[:,np.newaxis]
        

#         if nm == 0:
#             nesms = nesm
#             pcnem  = [pcnm]
#             cvnem  = [cvnm]            
#             nrmem0 = [nrm0]            
#             if cf3d:
#                 trnem  = [trnk]
#                 nrmem = [nrm]
#             if cf2d:
#                 rhgaem  = rhga[np.newaxis]
#                 hgaem  = hga[np.newaxis]
#             areaem = area[np.newaxis]
#             nesem = np.array([nes])
#         else:
#             nesms += nesm
#             pcnem.append(pcnm)
#             cvnem.append(cvnm)            
#             nrmem0.append(nrm0)            
#             if cf3d:            
#                 trnem.append(trnk)
#                 nrmem.append(nrm)
#             if cf2d:
#                 rhgaem = np.vstack((rhgaem, rhga[np.newaxis]))
#                 hgaem = np.vstack((hgaem, hga[np.newaxis]))
#             areaem = np.vstack((areaem, area[np.newaxis]))
#             nesem = np.r_[nesem, np.array([nes])]

#     if np.size(xticks) == 0:
#         if tgt == 'hist':
#             # xticks = np.linspace(1850,2030,4)
#             xticks = np.linspace(1850,2025,6) 
#         else:
#             xticks = np.linspace(1995,2100,4)

            
#     if cfss:
#         pngbase = os.path.basename(ifptn).replace('.nc', '.png').replace(model, 'EMS'+str(nms).zfill(2)).replace(esmout+'_'+str(nesm).zfill(3)+'EM', str(nesms)+'EM')
#         pngfile = 'fig/cmip6/EMS'+str(nms).zfill(2)+'/'+scenario+'/tos/EMS/'+ pngbase
#         FM.MultiPlot2D(pngfile, models, nesem, lon, lat, pcnem, cvnem, ybgnp, yendp, mbgn, mend, nrms = nrmem0, xticks = xticks, yticks = np.linspace(-3,3,7), vr = [[-2, 2, 5], [-4,4,5]], ctime = True, monnames = monnames)

                
#     if cf2d:
#         for kk in range(np.size(kr)):
#             k = kr[kk]            
#             for nm in range(nms):                
#                 vpf0 = trnem[nm]
#                 if nm == 0:
#                     vpf = [vpf0[:,:,kk]]
#                 else:
#                     vpf.append(vpf0[:,:,kk])                    

#             # pngbase = os.path.basename(ifptn).replace('tos', varname+'_d'+str(int(depth[k])).zfill(4)).replace('.nc', '.png').replace(model, 'EMS'+str(nms).zfill(2))    
#             # pngfile = 'fig/cmip6/EMS'+str(nms).zfill(2)+'/'+scenario+'/'+varname+'/EMS/'+ pngbase
#             # FM.MultiPlot2D(pngfile, models, nesem, lon, lat, pcnem, vpf, ybgnp, yendp, 0, 0, nrms = nrmem,  xticks = xticks, yticks = np.linspace(-3,3,7), vr = [[-2, 2, 5], [-4,4,5]], lonticks = np.linspace(0, 360, 3), latticks = np.linspace(-90, 90, 3), ctime = ctime)
      
#             pngbase = os.path.basename(ifptn).replace('tos', varname+'hga-time_d'+str(int(depth[k])).zfill(4)).replace('.nc', '.png').replace(model, 'EMS'+str(nms).zfill(2)).replace(esmout+'_'+str(nesm).zfill(3)+'EM', str(nesms)+'EM')
#             pngfile = 'fig/cmip6/EMS'+str(nms).zfill(2)+'/'+scenario+'/'+varname+'/EMS/'+ pngbase
#             yticks = yticksvga(tgt, models, scenario, varname, depth[k])
#             # FM.MultiPlotTime(pngfile, models, rhgaem[:,kk], ybgnp, yendp, 0, 0, varga0 = hgaem.T[kk].T, xticks = xticks, yticks = yticks, color = cm.viridis(kk/(np.size(kr)-1)))
#             FM.MultiPlotTime(pngfile, models, rhgaem[:,kk], ybgnp, yendp, mbgn, mend, varga0 = hgaem.T[kk].T, xticks = xticks, yticks = yticks, color = 'b', color0 = 'r', line0 = 'solid')

    
#     if cf3d:
#         pngbase = os.path.basename(ifptn).replace('tos', varname).replace('.nc', '.png').replace(model, 'EMS'+str(nms).zfill(2)).replace(esmout+'_'+str(nesm).zfill(3)+'EM', str(nesms)+'EM')
#         pngfile = 'fig/cmip6/EMS'+str(nms).zfill(2)+'/'+scenario+'/'+varname+'/EMS/'+ pngbase

#         if ctext:
#             FM.MultiPlot3D(pngfile, models, nesem, lon, lat, depth[kr], pcnem, trnem, ybgn, yend, mbgn, mend, nrms = nrmem,  xticks = xticks, yticks = np.linspace(-3,3,7), zticks = depth[kr][::-1], vr = [[-2, 2, 5], [-4,4,5]], lonticks = np.linspace(0, 360, 3), latticks = np.linspace(-90, 90, 3), ctime = ctime, monnames = monnames, ncols = ncols, fsizex0 = fsizex0, fsizey0 = fsizey0, fontsize = fontsize, cabbr = cabbr, cformx = cformx, cformy = cformy, cformz = cformz)
#         else:
#             FM.MultiPlot3D(pngfile, models, nesem, lon, lat, depth[kr], pcnem, trnem, ybgnp, yendp, mbgn, mend, nrms = nrmem,  xticks = xticks, yticks = np.linspace(-3,3,7), zticks = depth[kr][::-1], vr = [[-2, 2, 5], [-4,4,5]], lonticks = np.linspace(0, 360, 3), latticks = np.linspace(-90, 90, 3), ctime = ctime, monnames = monnames, ncols = ncols, fsizex0 = fsizex0, fsizey0 = fsizey0, fontsize = fontsize, cabbr = cabbr, cformx = cformx, cformy = cformy, cformz = cformz)

#         if ctime == False:
#             if ctext:
#                 pngfile = 'fig/cmip6/EMS'+str(nms).zfill(2)+'/'+scenario+'/'+varname+'/EMS/'+ pngbase                
#                 pngbase = os.path.basename(ifptn).replace('tos', 'tos_pcn').replace('.nc', '.png').replace(model, 'EMS'+str(nms).zfill(2)).replace(esmout+'_'+str(nesm).zfill(3)+'EM', str(nesms)+'EM')                

#                 yticks = yticksvga(tgt, models, scenario, varname, depth[k])
#                 # FM.MultiPlotTime(pngfile, models, rhgaem[:,kk], ybgnp, yendp, 0, 0, varga0 = hgaem.T[kk].T, xticks = xticks, yticks = yticks, color = cm.viridis(kk/(np.size(kr)-1)))
#             FM.MultiPlotTime(pngfile, models, rhgaem[:,kk], ybgnp, yendp, mbgn, mend, varga0 = hgaem.T[kk].T, xticks = xticks, yticks = yticks, color = 'b', color0 = 'r', line0 = 'solid')                


# def ProjMultiPlots(tgt, models, scenario, varnames, ybgnp, yendp, ycedgp = 0, ybgn = 1850, yend =2100, ybgnt = 1961, yendt = 2020, cscl = True, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False, nes0 = 2, ctime = True, cfss = False, cf3d = False, cf2d = False, kr = [0,6,9], xticks = [], ctext = True, ncols = 4, fsizex0 = 8.26772, fsizey0 = 1.5, fontsize = 11, cabbr = False, cformx = True, cformy = True, cformz = True):

#     import calendar    
#     import FigureModule as FM
#     import matplotlib.cm as cm
    
#     if cann:
#         day = calendar.mdays[1:]
#         mbgn = 0; mend = 0
#         monnames = ['']
#     else:
#         mbgn = 1; mend = 12
#         # monnames = calendar.month_abbr[mbgn:mend+1]
#         monnames = list(map(lambda x: str(int(x)).zfill(2), 1+np.arange(12)))
        
#     nms = np.size(models)
#     for varname in varnames:
#         for nm in range(nms):
#             model = models[nm]
#             esms = em.esms_user(scenario, model, ybgn, yend)             
#             ifscr, ifptn, ifclm, lon, lat, pcnm, cvnm, tosMM, area = ReadEOF(model, scenario, esms, ybgnp, yendp, nes, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, ycedg = ycedgp, cout = False, cann = cann)
#             if ctext:
#                 pcnm = ReadTosTrndExtend(tgt, model, scenario, esms, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, nes0 = nes0, cann = cann)
#             if cf3d:
#                 lon, lat, depth, varcm, trn = Read3dTrnd(tgt, model, scenario, esms, varname, ybgnp, yendp, ycedgp = ycedgp, ybgn = ybgn, yend = yend, ctd = ctd, tdt = tdt, clp = clp, lpt = lpt, order=order, coy = coy, cann = cann, nes0 = nes0)

#             nesm = np.size(esms)
#             esmout = cd.EsmEMout(esms)                            
#             if cf2d:
#                 fnameins = cd.datafiles(varname+'hga', model, scenario, ybgn = ybgnp, yend = yendp, pforcingdir = esmout+'_'+str(nesm).zfill(3)+'EM', regrid = True, nlev = 28, suff = '.dat') 
#                 yfbgn = int(fnameins[0][-17:-13])
#                 for fname in fnameins:
#                     hga0 = np.fromfile(fname, '<f').reshape(-1,12,28)
#                     if fname == fnameins[0]:
#                         hga = hga0.T[kr].T
#                     else:
#                         hga = np.vstack((hga, hga0.T[kr].T))
#                 hga = hga[ybgnp-yfbgn:yendp-yfbgn+1] 
#                 hga = hga - np.mean(hga[ybgnt-ybgnp:yendt-ybgnp+1] , axis=0)

#             if cann:
#                 pcnm = pcnm[:,:,np.newaxis]
#                 cvnm = cvnm[:,np.newaxis]
#                 if cf3d:
#                     trn = trn[:,np.newaxis]
#                 if cf2d:
#                     hga = np.average(hga, axis=1, weights = day)[:,np.newaxis]

#             pcnm = pcnm.transpose(2,0,1)
#             cvnm = cvnm.transpose(1,0,2,3)
#             nrm0 = np.sqrt(np.sum(cvnm*cvnm*area, axis = (-2,-1))/np.sum(area, axis=(-2,-1)))
#             cvnm = (cvnm.T/nrm0.T).T
#             if cf3d:            
#                 trnk = trn[:,:,kr]
#                 trnk = trnk.transpose(1,0,2,3,4)
#                 nrm = np.sqrt(np.sum(trnk[:,:,0]*trnk[:,:,0]*area, axis = (-2,-1))/np.sum(area, axis=(-2,-1)))
#                 trnk = (trnk.T/nrm.T).T            
#             if cf2d:
#                 areak = ((1-trnk[0,0].mask.astype(np.float)) * np.cos(np.deg2rad(lat))[:,np.newaxis]).data
#                 rhga = np.sum(((np.sum(trnk.data * areak, axis=(-2,-1))/np.sum(areak, axis=(-2,-1))).T[:,np.newaxis] * pcnm.T[np.newaxis])[:,:,:nes], axis=2)
#                 rhga = rhga - np.mean(rhga[:,ybgnt-ybgnp:yendt-ybgnp+1], axis=1)[:,np.newaxis]                

#             if nm == 0:
#                 nesms = nesm
#                 pcnem  = [pcnm]
#                 cvnem  = [cvnm]            
#                 nrmem0 = [nrm0]            
#                 if cf3d:
#                     trnem  = [trnk]
#                     nrmem = [nrm]
#                 if cf2d:
#                     rhgaem  = rhga[np.newaxis]
#                     hgaem  = hga[np.newaxis]
#                 areaem = area[np.newaxis]
#                 nesem = np.array([nes])
#             else:
#                 nesms += nesm
#                 pcnem.append(pcnm)
#                 cvnem.append(cvnm)            
#                 nrmem0.append(nrm0)            
#                 if cf3d:            
#                     trnem.append(trnk)
#                     nrmem.append(nrm)
#                 if cf2d:
#                     rhgaem = np.vstack((rhgaem, rhga[np.newaxis]))
#                     hgaem = np.vstack((hgaem, hga[np.newaxis]))
#                 areaem = np.vstack((areaem, area[np.newaxis]))
#                 nesem = np.r_[nesem, np.array([nes])]

#         if varname == varnames[0]:
#             cvnems  = [cvnem]            
#             nrmem0s = [nrmem0]
#             if cf3d:
#                 trnems  = [trnem]
#                 nrmems = [nrmem]
#             if cf2d:
#                 rhgaems  = rhgaem[np.newaxis]
#                 hgaems  = hgaem[np.newaxis]
#         else:
#             cvnems.append(cvnem)            
#             nrmem0s.append(nrmem0)            
#             if cf3d:            
#                 trnems.append(trnem)
#                 nrmems.append(nrmem)
#             if cf2d:
#                 rhgaems = np.vstack((rhgaems, rhgaem[np.newaxis]))
#                 hgaems = np.vstack((hgaems, hgaem[np.newaxis]))
                
#     if np.size(xticks) == 0:
#         if tgt == 'hist':
#             # xticks = np.linspace(1850,2030,4)
#             xticks = np.linspace(1850,2025,6) 
#         else:
#             xticks = np.linspace(1995,2100,4)


            
            
# def yticksvga(tgt, models, scenario, varname, depth):

#     nms = np.size(models)
#     if tgt == 'hist':
#         if nms > 8:
#             tmax0 = 1.2; tmin0 = -.8; tint0 = 6            
#         else:
#             tmax0 = .8; tmin0 = -.8; tint0 = 5
#     else:
#         if '126' in scenario:
#             if np.size(models) > 8:
#                 tmax0 = 1.6; tmin0 = -.4; tint0 = 4
#             else:
#                 tmax0 = 1.2; tmin0 = -.4; tint0 = 5
#         elif '245' in scenario:
#             if np.size(models) > 8:
#                 tmax0 = 2; tmin0 = -1; tint0 = 4
#             else:
#                 tmax0 = 2; tmin0 = -1; tint0 = 4
#         elif '585' in scenario:
#             tmax0 = 4.8; tmin0 = -1.6; tint0 = 5

#     smax0 = -0.05*tmin0; smin0 = -0.05*tmax0; sint0 = 6
    
#     if varname == 'thetao':
#         vmax0 = tmax0; vmin0 = tmin0; vint0 = tint0
#     elif varname == 'so':
#         vmax0 = smax0; vmin0 = smin0; vint0 = sint0

#     if depth < 50:
#         vmax = vmax0; vmin = vmin0; vint = vint0
#     elif depth < 150:
#         vmax = 0.8*vmax0; vmin = 0.8*vmin0; vint = vint0
#     elif depth < 250:
#         if varname == 'thetao':
#             if tgt == 'hist':
#                 vmax = 0.4*vmax0; vmin = 0.4*vmin0; vint = vint0
#             else:
#                 # vmax = 0.8*vmax0; vmin = 0.8*vmin0; vint = vint0
#                 vmax = vmax0; vmin = vmin0; vint = vint0
#         else:
#             vmax = 0.6*vmax0; vmin = 0.6*vmin0; vint = vint0
#     elif depth < 350:
#         vmax = 0.3*vmax0; vmin = 0.3*vmin0; vint = vint0
#     elif depth < 450:
#         if varname == 'thetao':
#             if tgt == 'hist':            
#                 vmax = 0.2*vmax0; vmin = 0.2*vmin0; vint = vint0
#             else:
#                 # vmax = 0.4*vmax0; vmin = 0.4*vmin0; vint = vint0
#                 vmax = vmax0; vmin = vmin0; vint = vint0
#         else:
#             vmax = 0.4*vmax0; vmin = 0.4*vmin0; vint = vint0

#     return np.linspace(vmin, vmax, vint)

if __name__ == '__main__':
    main(dpi = dpi, nf = nf)
