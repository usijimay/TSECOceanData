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

dpi = None
# dpi = 900
nf = 7

def main(dpi = None, nf = 7):

    tgt = 'hist'
    figdir = ff.figdir(dpi = dpi)
    
    # figdir = 'fig/20250919/'
    # if os.path.isdir(figdir) == False:
    #     os.makedirs(figdir)

    # pngfile = figdir+'fig7.png'
    pngfile = figdir+'fig'+str(nf)+'.png'        
    # pngfile = 'fig/SI/figS1.png'
    # k = 6  # # 100 m
    # pngfile = 'fig/SI/figS2.png'    
    #  k = 9  # # 200 m
    # pngfile = 'fig/SI/figS3.png'    
    k = 11  # # 300 m
    
    ybgn = 1850; yendp = 2025
    ybgnp = 1855; yendp = 2025; ycedgp = 5
    mon = 2
    scenario = 'ssp245'
    varname = 'thetao'
    models = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
        
    nms = np.size(models)
    for nm in range(nms):
        model = models[nm]
        esms = em.esms_user(scenario, model, ybgnp, yendp)     
        nes = 2

        ifscr, ifptn, ifclm, lon, lat, pcnm, cvnm, tosMM, area = tos23d.ReadEOF(model, scenario, esms, ybgnp, yendp, nes, clp = True, ycedg = ycedgp, cout = False, cann = False)

        lon, lat, depth, varM, ptn = tos23d.Read3dTrnd(tgt, model, scenario, esms, varname, ybgnp, yendp, ycedgp = ycedgp, clp = True, cann = False, nes0 = 2)
            
        nesm = np.size(esms)
        esmout = cd.EsmEMout(esms)                            

        pcnm = pcnm.transpose(2,0,1)[mon-1]
        # cvnm = cvnm.transpose(1,0,2,3)[mon-1]
        cvnm = ptn[:,mon-1,k]
        if (mon == 2)*(('CNRM' in model) or ('IPSL' in model)):
            pcnm[1] = -pcnm[1]
            cvnm[1] = -cvnm[1]                            
        nrm0 = np.sqrt(np.sum(cvnm*cvnm*area, axis = (-2,-1))/np.sum(area, axis=(-2,-1)))
        # cvnm = (cvnm.T/nrm0.T).T
        cvnm = (ptn[:,mon-1,k].T/nrm0.T).T        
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


    xticks = np.arange(1850,2025,50)
    xmin = 1850; xmax = 2025
    fsizey0 = 1.5

    FM.MultiPlot2DSD(pngfile, models, nesem, lon, lat, pcnem, cvnem, ybgnp, yendp, xmin = xmin, xmax=xmax, nrms = nrmem0, xticks = xticks, yticks = np.linspace(-3,3,7), vr = [[-2, 2, 5], [-4,4,5]], ctime = False, fsizey0 = fsizey0, dpi = dpi, unit = r"$\!{}^\circ\!\mathrm{C}$")

    
if __name__ == '__main__':
    main(dpi = dpi, nf = nf)
