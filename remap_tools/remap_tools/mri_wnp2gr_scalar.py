import os
import sys
import numpy as np


def wnp2woa1x1(lon0, lat0, var0, grid= 'T', ERR = -9.99e33):
    im = 360; jm = 180
    lon = np.arange(0.5, 360.5)
    lonw = np.arange(0, 360)
    lone = np.arange(1, 361)    
    lat = np.arange(-89.5, 90.5)
    lats = np.arange(-90, 90)
    latn = np.arange(-89, 91)    

    
    lonc0 = 0.5*(lon0[:-1]+lon0[1:])
    lonw0 = np.r_[1.5*lon0[:1]-0.5*lon0[1], lonc0]
    lone0 = np.r_[lonc0, 1.5*lon0[-1:]-0.5*lon0[-2]]
    
    latc0 = 0.5*(lat0[:-1]+lat0[1:])
    lats0 = np.r_[1.5*lat0[:1]-0.5*lat0[1], latc0]
    latn0 = np.r_[latc0, 1.5*lat0[-1:]-0.5*lat0[-2]]    

    var0 = var0.T
    shape0 = var0.shape
    shape = np.r_[im, jm, shape0[2:]].astype(int)
    var = ERR * np.ones(shape)
    area = np.zeros(shape)
    
    for i in range(im):
        # cndi = (lonw[i] =< lone0)*(lonw0 < lone[i])
        cndi = (lonw[i] < lone0)*(lonw0 < lone[i])        
        if np.any(cndi) == False:
            continue
        ii = np.where(cndi)[0]
        for j in range(jm):
            # cndj = (lats[j] =< latn0)*(lats0 < latn[j])
            cndj = (lats[j] < latn0)*(lats0 < latn[j])      
            if np.any(cndj) == False:
                continue
            jj = np.where(cndj)[0]
            
            msk0 = 1-var0[ii[0]:ii[-1]+1,jj[0]:jj[-1]+1].mask.astype(float)
            dlon = np.deg2rad(np.minimum(lone0[ii], lone[i]) - np.maximum(lonw0[ii], lonw[i]))
            dxdy = dlon * (np.sin(np.deg2rad(np.minimum(latn0[jj],latn[j])))-np.sin(np.deg2rad(np.maximum(lats0[jj], lats[j]))))[:,np.newaxis]
        
            area0 = (msk0.T * dxdy).T
            if np.sum(area0) == 0:
                continue

            var[i,j] = np.sum(var0[ii[0]:ii[-1]+1,jj[0]:jj[-1]+1]*area0, axis=(0,1))
            area[i,j] = np.sum(area0, axis=(0,1))

    var[area == 0.] = ERR
    var[area != 0.] = var[area != 0.]/area[area != 0.]

    var = np.ma.masked_array(var.T, mask = (area.T == 0.), fill_value = ERR)
    
    return lon, lat, var
    


