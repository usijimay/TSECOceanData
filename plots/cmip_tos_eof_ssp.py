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
    plot2D(pngfile, 2, 'ssps', models, 'ssp126', 'tos',  ybgnp, yendp, ybgn = ybgnp, yend = 2100, ycedgp = ycedgp, clp = True, nes0=2, dpi = dpi, unit = r"$\!{}^\circ\!\mathrm{C}$")

    # pngfile = figdir+'fig13.png'
    pngfile = figdir+'fig'+str(nf+1)+'.png'        
    plot2D(pngfile, 2, 'ssps', models, 'ssp245', 'tos',  ybgnp, yendp, ybgn = ybgnp, yend = 2100, ycedgp = ycedgp, clp = True, nes0=2, dpi = dpi, unit = r"$\!{}^\circ\!\mathrm{C}$")


    models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    
    # pngfile = figdir+'fig14.png'
    pngfile = figdir+'fig'+str(nf+2)+'.png'        
    plot2D(pngfile, 2, 'ssps', models, 'ssp585', 'tos',  ybgnp, yendp, ybgn = ybgnp, yend = 2100, ycedgp = ycedgp, clp = True, nes0=2, dpi = dpi, unit = r"$\!{}^\circ\!\mathrm{C}$")    

    
def plot2D(pngfile, mon, tgt, models, scenario, varname, ybgnp, yendp, ycedgp = 0, ybgn = 1850, yend =2100, ybgnt = 1961, yendt = 2020, cem = True, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10, cann = False, nes0 = -999, ctime = True, xticks = [], ctext = True, ncols = 4, fsizex0 = 8, fsizey0 = 1.5, fontsize = 11, cabbr = False, cformx = True, cformy = True, dpi = None, unit = ''):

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
            
    FM.MultiPlot2DSD(pngfile, models, nesem, lon, lat, pcnem, cvnem, ybgn, yend, xmin = xmin, xmax=xmax, nrms = nrmem0, xticks = xticks, yticks = np.linspace(-3,3,7), vr = [[-2, 2, 5], [-4,4,5]], ctime = True, fsizey0 = fsizey0, dpi = dpi, unit = unit)


if __name__ == '__main__':
    main(dpi = dpi, nf = nf)
