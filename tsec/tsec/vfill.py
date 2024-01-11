import os
import sys
import numpy as np

def vfill(var0, lon, lat, msk, icyc = 1, itmxin = 10):

    aa = 1.e0
    bb = 36.
    nx = 2
    ny = 1

    im = np.size(lon)
    jm = np.size(lat)
    
    bbi = 1/bb
    var0 = var0.T
    msk = msk.T
        
    clat = np.maximum(np.cos(np.deg2rad(lat)), 0.01)
    dnx = (nx/clat).astype(int)

    var = var0.copy()
    for n in range(itmxin):
        if np.any(var.mask.astype(float).T * msk.T == 1):
            ntgt = np.array(np.where((var.mask.astype(float).T * msk.T).T == 1)).T            
            iflg = np.shape(ntgt)[0]
            for nn in range(iflg):    
                i0 = ntgt[nn][0]
                j0 = ntgt[nn][1]
                i1 = i0 - dnx[j0]
                i2 = i0 + dnx[j0]+1
                if icyc == 0:
                    i1 = np.maximum(0, i1)
                    i2 = np.minimum(i2, im-1) + 1
                j1 = np.maximum(0, j0-ny)
                j2 = np.minimum(j0+ny, jm-1) + 1

                vtmp = var2vtmp(var, i1, i2, j1, j2, ntgt[nn])                

                if np.any(vtmp.mask == False):
                    rr = (i0-np.arange(i1,i2))[:,np.newaxis]**2*clat[j0] + (j0-np.arange(j1,j2))**2
                    wgt = aa/(1.0+rr*bbi)*(1-vtmp.mask.astype(float))
                    # var[i0,j0] = np.sum(vtmp*wgt)/np.sum(wgt)
                    var = vtmp2var(var, np.sum(vtmp*wgt)/np.sum(wgt), ntgt[nn])
                    
        else:
            iflg = 0
            break

    return var.T
            
    
def var2vtmp(var, i1, i2, j1, j2, ntgt0):

    if np.size(np.shape(var)) == 2:    
        vtmp = var.copy()
    elif np.size(np.shape(var)) == 3: 
        vtmp = var[:,:,ntgt0[2]]
    elif np.size(np.shape(var)) == 4: 
        vtmp = var[:,:,ntgt0[2],ntgt0[3]]
    elif np.size(np.shape(var)) == 5: 
        vtmp = var[:,:,ntgt0[2],ntgt0[3],ntgt0[4]]           

    im = np.shape(var)[0]
        
    if i1 < 0:
        vtmp = np.ma.vstack((vtmp[i1:,j1:j2], vtmp[:i2,j1:j2]))
    elif i2 > im:
        vtmp = np.ma.vstack((vtmp[i1:,j1:j2], vtmp[:i2-im,j1:j2]))
    else:
        vtmp = vtmp[i1:i2,j1:j2]    

    return vtmp

def vtmp2var(var, vwgt, ntgt0):
    
    i0 = ntgt0[0]
    j0 = ntgt0[1]
    
    if np.size(np.shape(var)) == 2:    
        var[i0,j0] = vwgt
    elif np.size(np.shape(var)) == 3:
        var[i0,j0,ntgt0[2]] = vwgt
    elif np.size(np.shape(var)) == 4:
        var[i0,j0,ntgt0[2],ntgt0[3]] = vwgt
    elif np.size(np.shape(var)) == 5:
        var[i0,j0,ntgt0[2],ntgt0[3],ntgt0[4]] = vwgt
        
    return var 

