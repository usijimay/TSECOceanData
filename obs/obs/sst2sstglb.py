import os
import sys
import subprocess
import numpy as np
obsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(obsdir+"./")
import obs.read_sst_module as rs
sys.path.append(obsdir+"../machine")
import varsrv

dsrv = ''; res = ''
# dataname = 'COBESST2'; dsrv = 'CLIM'
# ybgn = 1850; yend = 2021
# dataname = 'COBESST2'; dsrv = 'JMA'
# ybgn = 1850; yend = 2022
# dataname = 'ERSSTv5'
# ybgn = 1854; yend = 2022
dataname = 'HadISST1'
ybgn = 1870; yend = 2022
dataname = 'HadSST4'
ybgn = 1850; yend = 2022
# # dataname = 'ICOADS'
# # ybgn = 1800; yend = 2022
# dataname = 'MGD-SST'; res = 'mon1x1'
# ybgn = 1982; yend = 2019
# dataname = 'noaa.oisst.v2'
# ybgn = 1981; yend = 2022


def main(ybgn, yend, dataname = 'COBESST2', dsrv = 'CLIM', res = '', renew = False, clnk = False, ccp0 = False, user0 = 'usijimay'):

    if dsrv == 'CLIM':
        srvname = '_CLIMSRV'
    elif dsrv == 'JMA':
        srvname = '_JMANEARGOOS'
    else:
        srvname = ''

        
    fobase = varsrv.datadirname()+'/obs/SST/'+dataname+srvname+'/global_mean/sstgm.'
    fodir = os.path.dirname(fobase)
    if os.path.isdir(fodir) == False:
        os.makedirs(fodir)

    # lon, lat, var = rs.read_sst(ybgn, yend, dataname, dsrv = dsrv, res = res)
    # dlon = lon[1]-lon[0]; dlat = lat[1]-lat[0]

    # if ('Had' in dataname) or (dataname == 'ICOADS'):
    #     var = np.ma.masked_array(var.data, mask = (var.mask | (var.data < -5.)))
    #     area = (1-var.mask.astype(np.float)) * np.deg2rad(dlon) * ((np.sin(np.deg2rad(lat+0.5*dlat)) - np.sin(np.deg2rad(lat-0.5*dlat)))[np.newaxis]).T
    # else:
    #     area = (1-var[0,0].mask.astype(np.float)) * np.deg2rad(dlon) * ((np.sin(np.deg2rad(lat+0.5*dlat)) - np.sin(np.deg2rad(lat-0.5*dlat)))[np.newaxis]).T

    # vglb = np.sum(var.data*area.data, axis=(-2,-1))/np.sum(area.data, axis=(-2,-1))
    for year in range(ybgn, yend+1):
        # print(year)
        outputfile = fobase+str(year)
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
                    lon, lat, var = rs.read_sst(year, year, dataname, dsrv = dsrv, res = res)
                    dlon = lon[1]-lon[0]; dlat = lat[1]-lat[0]
                    if ('Had' in dataname) or (dataname == 'ICOADS'):
                        var = np.ma.masked_array(var.data, mask = (var.mask | (var.data < -5.)))
                        area = (1-var.mask.astype(np.float)) * np.deg2rad(dlon) * ((np.sin(np.deg2rad(lat+0.5*dlat)) - np.sin(np.deg2rad(lat-0.5*dlat)))[np.newaxis]).T
                    else:
                        area = (1-var[0,0].mask.astype(np.float)) * np.deg2rad(dlon) * ((np.sin(np.deg2rad(lat+0.5*dlat)) - np.sin(np.deg2rad(lat-0.5*dlat)))[np.newaxis]).T
                    vglb = np.sum(var.data*area.data, axis=(-2,-1))/np.sum(area.data, axis=(-2,-1))        
                    vglb[0].astype('<f').tofile(fobase+str(year))
                    
                
        

if __name__ == '__main__':
    main(ybgn, yend, dataname = dataname, dsrv = dsrv, res = res)
