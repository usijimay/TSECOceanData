import sys
import os
import numpy as np
import calendar
import netCDF4
import pygrib
from matplotlib import cm
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(tsdir+"../machine")
import varsrv

figdir = 'fig/msk/'
if os.path.isdir(figdir) == False:
    os.makedirs(figdir)

def main():
    # global mskA
    global longn, latgn, depth
    global mskB, mskC, msko
    global mskBgn, mskCgn, mskogn, mskogr

    # read_mskA()
    mskC = read_mskB(filemskB=varsrv.datadirname()+'/TSE-C/cnst/grids4enkf-1x1_JPNSEA_extend.dat')
    mskB = read_mskB()
    longn, latgn, depth, msko = read_msko()
    # mskBgn = gr2gn(mskB)
    # mskCgn = gr2gn(mskC)
    mskogr = gn2gr(msko)
    # mskogn = gr2gn(mskogr)

    longr, latgr, mskogr2 = n2r.gn2woa1x1(msko, varsrv.datadirname()+'/MRI-ESM2/CMIP6/BC/dat_o-trp1_0x0_3-0_5L61bbl-201506/data_glb/rmp_o2woa_scalar_t.d', shape = 'xyz', cmsk = False, ERR = 0.)
    
    # plot_msk()

def configulation():
    pass

def gr2gn(mskgr, filecnvt=varsrv.datadirname()+'/TSE-C/cnst/mapping_scalar_latlon1x1_tripolar.dat'):
    
    mskgn = cnvt_msk(360, 180, 61, mskgr, 364, 366, 61, filecnvt = filecnvt)

    return mskgn

def gn2gr(mskgn, filecnvt=varsrv.datadirname()+'/TSE-C/cnst/mapping_scalar_tripolar_latlon1x1.dat'):

    mskgr = cnvt_msk(364, 366, 61, mskgn, 360, 180, 61, filecnvt = filecnvt)

    return mskgr


def cnvt_msk(im0, jm0, km0, msk0, im, jm, km, filecnvt=varsrv.datadirname()+'/TSE-C/cnst/mapping_scalar_tripolar_latlon1x1.dat'):

    headers = np.fromfile(filecnvt, '>i')[:3]
    num_wgts_all = headers[1]
    nlink = headers[2]    

    dtype = np.dtype([('heads', '>4i'), ('h1','>i'), ('isrc','>'+str(nlink)+'i'), ('wgt','>'+str(nlink)+'f'), ('f1','>i'), ('h2','>i'), ('ngrd','>'+str(im*jm*km)+'i'), ('f2','>f'), ('h3','>i'), ('nptr','>'+str(im*jm*km)+'i'), ('f3','>i')])        

    chunk = np.fromfile(filecnvt, dtype = dtype)
    isrcs = chunk['isrc'][0] - 1
    wgt = chunk['wgt'][0]
    ngrd = chunk['ngrd'][0].reshape(km,jm,im)
    nptr = chunk['nptr'][0].reshape(km,jm,im)

    msk = np.zeros((km,jm,im))
    area = np.zeros((km,jm,im))
    for k in range(km):
        for j in range(jm):
            for i in range(im):
                if ngrd[k,j,i] == 0:
                    continue
                n = nptr[k,j,i]
                for m in range(ngrd[k,j,i]):
                    # L = n + m
                    L = n + m - 1
                    isrc, jsrc, ksrc = is2ijk(im0, jm0, isrcs[L])                    
                    msk[k,j,i] = msk[k,j,i] + msk0[ksrc,jsrc,isrc] * wgt[L]
                    area[k,j,i] = area[k,j,i] + wgt[L]

    msk[area > 0.] = msk[area > 0.]/area[area > 0.]

    return msk


def is2ijk(imx, jmx, ijk):
    ijmx = imx*jmx
    k = int(ijk/ijmx)
    # k = int((ijk-1)/ijmx)
    ij = int(ijk - k * ijmx)
    j = int(ij/imx)
    i = int(ij - j * imx)
    
    return i, j, k


def read_mskA():
    # global mskA
    # filemskA = varsrv.datadirname()+'/obs/Temperature/ProjD75/MASK/seanum.grb'
    filemskA = varsrv.datadirname()+'/TSE-C/cnst/seanum.grb'
    grbf = pygrib.open(filemskA)
    mskA = grbf.message(3).data()[0]
    
    return mskA

def read_mskB(filemskB=varsrv.datadirname()+'/TSE-C/cnst/grids4enkf-1x1.dat'):
    # global mskB
    dtype = np.dtype([('head', '>i'), ('i','>i'), ('j','>i'), ('lon','>'+str(360)+'d'), ('lat','>'+str(180)+'d'), ('topo','>'+str(180*360)+'d'), ('msk','>'+str(180*360*61)+'i'), ('foot','>i')])    
    chunk = np.fromfile(filemskB, dtype)
    
    mskB = chunk['msk'].reshape(61,180,360)

    return mskB

def read_msko(filemskO=varsrv.todirname()+'/MPE3_m01/d_monit_o_nc/monit_glb/monthly/198001/hs_t.198001', cfct = True):
    # global msko
    nc = netCDF4.Dataset(filemskO, 'r')
    # var = nc.variables['tos'][0]
    var = nc.variables['thetao'][0]
    lono = nc.variables['lon'][:]
    lato = nc.variables['lat'][:]
    deptho = nc.variables['depth'][:]
    msko = 1-var.mask.astype(float)

    lono = lono + 80
    lono[lono > 360] = lono[lono>360] - 360

    return lono, lato, deptho, msko

    
if __name__ == '__main__':
    main()
    # pass
