import os
import sys
import urllib
# import numpy as np
# import glob
import subprocess
# import request
obsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(obsdir+"./")
import obs.dirbaseobs as dbo
# sys.path.append(obsdir+"../machine")
# import varsrv

def COBESST2(ybgn, yend, url = '', fnameo = '', clnk = False, lnkfile = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    if url == '':
        url='https://climate.mri-jma.go.jp/pub/ocean//cobe-sst2/cobe-sst2.YYYY.grb2'
    if fnameo == '':
        fnameo = dbo.DirbaseDefault()+'/SST/COBESST2_CLIMSRV/grib2/cobe-sst2.YYYY.grb2'
    if lnkfile == '':
        lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))

    DownloadRequestYear(url, fnameo, ybgn, yend, clnk = clnk, lnkfile = lnkfile, renew = renew, ccp0 = ccp0)
    DownloadRequest(url.replace('.YYYY.grb2', '.ctl'), fnameo.replace('.YYYY.grb2', '.ctl'), clnk = clnk, lnkfile = lnkfile.replace('.YYYY.grb2', '.ctl'), renew = renew, ccp0 = ccp0)
    DownloadRequest(url.replace('.YYYY.grb2', '.idx'), fnameo.replace('.YYYY.grb2', '.idx'), clnk = clnk, lnkfile = lnkfile.replace('.YYYY.grb2', '.idx'), renew = renew, ccp0 = ccp0)


def ProjD73(ybgn, yend, varnames = ['temp', 'sal'], url0 = '', fnameo0 = '', clnk = False, lnkfile0 = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    for varname in varnames:
        url = url0
        fnameo = fnameo0
        if varname == 'temp':            
            if url == '':
                url='https://climate.mri-jma.go.jp/pub/ocean/ts/v7.3.1/temp/grib2/temp.YYYY.grb2'                
            if fnameo == '':
                fnameo = dbo.DirbaseDefault()+'/Temperature/ProjDv7.3.1_CLIMSRV/grib2/temp.YYYY.grb2'
        elif varname == 'sal':
            if url == '':
                url='https://climate.mri-jma.go.jp/pub/ocean/ts/v7.3.1/sal/grib2/sal.YYYY.grb2'                
            if fnameo == '':
                fnameo = dbo.DirbaseDefault()+'/Salinity/ProjDv7.3.1_CLIMSRV/grib2/sal.YYYY.grb2'

        lnkfile = lnkfile0
        if lnkfile0 == '':
            lnkfile = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))  

        DownloadRequestYear(url, fnameo, ybgn, yend, clnk = clnk, lnkfile = lnkfile, renew = renew, ccp0 = ccp0)
        DownloadRequest(url.replace('.YYYY.grb2', '.ctl'), fnameo.replace('.YYYY.grb2', '.ctl'), clnk = clnk, lnkfile = lnkfile.replace('.YYYY.grb2', '.ctl'), renew = renew, ccp0 = ccp0)
        DownloadRequest(url.replace('.YYYY.grb2', '.idx'), fnameo.replace('.YYYY.grb2', '.idx'), clnk = clnk, lnkfile = lnkfile.replace('.YYYY.grb2', '.idx'), renew = renew, ccp0 = ccp0)
    
        
def DownloadRequest(url, fnameo, clnk = False, lnkfile = '', renew = False, ccp0 = False):

    fodir = os.path.dirname(fnameo)
    if os.path.isdir(fodir) == False:
        os.makedirs(fodir)

    if (renew==False)*(os.path.isfile(fnameo)):
        print(fnameo + ' already exists')
    else:
        if ccp0*(os.path.isfile(lnkfile)):
            CpData(lnkfile, fnameo)
        else:
            if clnk*(os.path.isfile(lnkfile)):
                LinkData(lnkfile, fnameo)
            else:
                data = urllib.request.urlopen(url).read()
                with open(fnameo, mode = "wb") as f:
                    f.write(data)    


def DownloadRequestYear(url, fnameo, ybgn, yend, clnk = False, lnkfile = '', renew = False, ccp0 = False):

    for year in range(ybgn, yend+1):
        DownloadRequest(url.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)), clnk = clnk, lnkfile = lnkfile.replace('YYYY', str(year).zfill(4)), renew = renew, ccp0 = ccp0)


def LinkData(fnamei, fnameo, renew = False):

    fodir = os.path.dirname(fnameo)
    if os.path.isdir(fodir) == False:
        os.makedirs(fodir)
    
    if os.path.isfile(fnamei):
        if (renew==False)*os.path.isfile(fnameo):
            # print(fnameo + ' already exists')
            pass
        elif os.path.isfile(fnameo)*(os.path.islink(fnameo)==False):
            # print(fnameo + ' already exists and is not linked file')
            pass
        else:
            subprocess.run('ln -sfn '+fnamei+' '+fnameo, shell=True)   
    else:
        # print(fnamei + ' does not exist')
        pass

def LinkDataYear(fnamei, fnameo, ybgn, yend, renew = False):

    for year in range(ybgn, yend+1):
        if os.path.isfile(fnamei.replace('YYYY', str(year).zfill(4))):
            LinkData(fnamei.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)), renew = renew)
        else:
            # print(fnamei.replace('YYYY', str(year).zfill(4)) + ' does not exist')
            pass

def CpData(fnamei, fnameo, renew = False):

    fodir = os.path.dirname(fnameo)
    if os.path.isdir(fodir) == False:
        os.makedirs(fodir)
    
    if os.path.isfile(fnamei):
        if (renew==False)*os.path.isfile(fnameo):
            # print(fnameo + ' already exists')
            pass
        else:
            if os.path.isfile(fnameo)*os.path.islink(fnameo):
                subprocess.run('rm '+fnameo, shell=True)
            subprocess.run('cp '+fnamei+' '+fnameo, shell=True)   
    else:
        # print(fnamei + ' does not exist')
        pass

def CpDataYear(fnamei, fnameo, ybgn, yend, renew = False):

    for year in range(ybgn, yend+1):
        if os.path.isfile(fnamei.replace('YYYY', str(year).zfill(4))):
            CpData(fnamei.replace('YYYY', str(year).zfill(4)), fnameo.replace('YYYY', str(year).zfill(4)), renew = renew)
        else:
            # print(fnamei.replace('YYYY', str(year).zfill(4)) + ' does not exist')
            pass

            
