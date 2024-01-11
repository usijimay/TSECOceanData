import calendar
import numpy as np
from eofs.standard import Eof


def CalcEofMon2D(lon, lat, tosM, cann = False, weight = 'area'):
    
    if weight == 'area':
        coslat = np.cos(np.deg2rad(lat)).clip(0.,1.)
        # wgts = np.sqrt(coslat)[np.newaxis].T
        wgts = np.sqrt(coslat/np.sum(coslat))[np.newaxis].T
    else:
        wgts = 1.

    nmon = 12
    if cann:
        nmon = 1

    for m in range(nmon):
        if cann:
            day = calendar.mdays[1:]
            tosM0 = np.average(tosM, axis=1, weights = day)
        else:
            tosM0 = tosM[:,m]

        tosMM = np.mean(tosM0, axis=0)
        tosMA = tosM0-tosMM

        solver = Eof(tosMA, weights = wgts)
        egv = solver.eigenvalues()        
        pcn = solver.pcs(pcscaling = 1).T
        cvn = solver.eofsAsCovariance()

        if m == 0:
            egvm = egv[:,np.newaxis]
            pcnm = pcn[:,np.newaxis]
            cvnm = cvn[:,np.newaxis]
            tosMMm = tosMM[np.newaxis]
        else:
            egvm = np.concatenate([egvm, egv[:,np.newaxis]], axis=1)
            pcnm = np.concatenate([pcnm, pcn[:,np.newaxis]], axis=1)
            cvnm = np.ma.concatenate([cvnm, cvn[:,np.newaxis]], axis=1)    
            tosMMm = np.ma.concatenate([tosMMm, tosMM[np.newaxis]], axis=0)    

    return egvm, pcnm, cvnm, tosMMm
