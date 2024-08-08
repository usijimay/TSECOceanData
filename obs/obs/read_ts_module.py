import os
import sys
import numpy as np
import calendar
import re
import pygrib
obsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(obsdir+"./")
import obs.dirbaseobs as dbo
import obs.download_datas as dd    
sys.path.append(obsdir+"../io_interface")
import io_interface.nc_write as ncw


def ReadFORAWNP30(ybgn, yend, filename = '', varname = 'thetao', dtype = 'nc', version=73, cptn = False, cann = False):
    pass

def ReadFORAWNP30ClimData(ybgn, yend, filename = dbo.DirbaseDefault() + '/Temperature/FORA-WNP30/hst/climatology/climYB-YE.mMM', varname = 'thetao', cann = False, ctlfile = dbo.DirbaseDefault() + '/Temperature/FORA-WNP30/hst/climatology/clim_mon.ctl', ERR = -9.99e33):

    filename = filename.replace('YB-YE', str(ybgn)[-2:] + '-' + str(yend)[-2:])
    lon, lat, depth = ReadXYZCtl(ctlfile)
    im = np.size(lon); jm = np.size(lat); km = np.size(depth)
    dtype = np.dtype([('uo','>'+str(im*jm*km)+'f'), ('vo','>'+str(im*jm*km)+'f'),
                      ('thetao','>'+str(im*jm*km)+'f'), ('so','>'+str(im*jm*km)+'f'),
                      ('zos','>'+str(im*jm)+'f')])
    for mon in range(1,13):
        vs = np.fromfile(filename.replace('MM', str(mon).zfill(2)), dtype = dtype)
        var = vs[varname].reshape(1,km,jm,im)
        if mon == 1:
            varc = var.copy()
        else:
            varc = np.vstack((varc, var))

    if cann:
        varc = np.average(varc, axis=0, weights = calendar.mdays[1:])            
    varc[varc == 0.] = ERR
    varc = np.ma.array(varc, mask = (varc == ERR), fill_value = ERR)

    return lon, lat, depth, varc



            
def ReadXYZCtl(ctlfile):

    file = open(ctlfile)
    lines = file.readlines()
    file.close()

    nl = np.size(lines)
    for n in range(nl):
        line = lines[n]
        line0 = re.split(" +", line)[0]
        if line0 == 'XDEF':
            nxdef = n
        if line0 == 'YDEF':
            nydef = n            
        if line0 == 'ZDEF':
            nzdef = n
        if line0 == 'TDEF':
            ntdef = n
            
    for nn in range(3):
        if nn == 0:
            nbgn = nxdef; nend = nydef
        elif nn == 1:
            nbgn = nydef; nend = nzdef
        elif nn == 2:
            nbgn = nzdef; nend = ntdef

        x = np.array([])
        for n in range(nbgn, nend):
            line = lines[n]
            line0 = np.array(re.split(" +", line))
            line0[-1] = line0[-1][:-1]
            line0 = line0[line0 != '']
            if n == nbgn:
                nclev = np.where(np.array(line0) == 'LEVELS')[0][0]
                if np.size(line0) > nclev + 1:
                    x = np.r_[x, line0[nclev+1:].astype(float)]
            else:
                line0 = line0[line0 != ''].astype(float)
                x = np.r_[x, line0]
        if nn == 0:
            lon = x.copy()
        elif nn == 1:
            lat = x.copy()
        elif nn == 2:
            depth = x.copy()

    return lon, lat, depth
    
def ReadProj(ybgn, yend, filename = '', varname = 'thetao', dtype = 'nc', version=73, cptn = False, cann = False, cmg = False, ERR = -9.99e33):

    filename = FileProj(filename, varname, dtype = dtype, version=version, cptn = cptn, cmg = cmg)
    # if filename == ''    :
    #     dirbase =  dbo.DirbaseDefault()
    #     if version == 73:
    #         prjdir = 'ProjDv7.3.1_CLIMSRV'
    #     elif version == 75:
    #         prjdir = 'ProjD75'

    #     if cmg:
    #         mgn = 'mg'
    #     else:
    #         mgn = ''

    #     if cptn * (varname == 'thetao'):
    #         pn = 'p'
    #     else:
    #         pn = ''
        
    #     if dtype == 'nc':
    #         suff = '.nc'
    #         dtdir = '/netCDF/'
    #     else:
    #         suff = ''
    #         dtdir = '/grads/'

    #     if varname == 'thetao':
    #         filename = dirbase + '/Temperature/'+prjdir+dtdir+pn+'temp'+mgn+'.YYYY'+suff
    #     elif varname == 'so':
    #         filename = dirbase + '/Salinity/'+prjdir+dtdir+'sal'+mgn+'.YYYY'+suff

    if 'fb' in dtype:
        depth = depth_gondola_100(grid = 'T')[:52]
        lon = np.arange(0.5, 360.5)
        lat = np.arange(-89.5, 90.5)
    elif 'grb' in dtype:
        depth = depth_Proj()
        lon = np.arange(0.5, 360.5)
        lat = np.arange(-89.5, 90.5)        

    for year in range(ybgn, yend+1):
        print(filename.replace('YYYY', str(year)))
        if dtype == 'nc':
            lon, lat, depth, var = ReadNc(filename.replace('YYYY', str(year)), varname)
        elif 'grb' in dtype:
            nv = 3
            ntgt = 1
            km = np.size(depth)            
            grbf = pygrib.open(filename.replace('YYYY', str(year)))
            for mon in range(12):
                for k in range(km):
                    var0 = grbf.message(mon*nv*km+k+ntgt).data()[0][np.newaxis]
                    if k == 0:
                        vark = var0.copy()
                    else:
                        vark = np.ma.vstack((vark, var0.copy()))

                if mon == 0:
                    var = vark[np.newaxis]
                else:
                    var = np.ma.vstack((var, vark[np.newaxis]))

        elif 'fb' in dtype:
            var = np.fromfile(filename.replace('YYYY', str(year)), '>f').reshape(12,52,180,360)
            var[np.abs(var) > 1.e29] = ERR
            var = np.ma.array(var, mask = (var==ERR), fill_value = ERR)

        if cann:
            var = np.average(var, axis=0, weights = calendar.mdays[1:])

        if year == ybgn:
            vary = var[np.newaxis]
        else:
            vary = np.ma.vstack((vary, var[np.newaxis]))

    return lon, lat, depth, vary


def ReadProjClim(ybgn, yend, filename = '', filename0 = '', varname = 'thetao', dtype = 'nc', dtype0 = 'nc', version=73, cptn = False, cann = False, cmg = False, ERR = -9.99e33, cout = False, clnk = False, lnkfile = '', renew = False, ccp0 = False, user0 = 'usijimay'):

    if filename == '':
        filename = FileProjClim(ybgn, yend, filename, varname, dtype = dtype, version=version, cptn = cptn, cmg = cmg)    
    if lnkfile == '':
        lnkfile = filename.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))

    if (renew==False)*os.path.isfile(filename):
        lon, lat, depth, varc = ReadNc(filename, varname)        
    else:
        if ccp0*os.path.isfile(lnkfile):
            dd.CpData(lnkfile, filename)
            lon, lat, depth, varc = ReadNc(filename, varname)
        else:
            if clnk*os.path.isfile(lnkfile):
                dd.LinkData(lnkfile, filename)
                lon, lat, depth, varc = ReadNc(filename, varname)            
            else:
                lon, lat, depth, vary = ReadProj(ybgn, yend, filename = filename0, varname = varname, dtype = dtype0, version = version, cptn = cptn, cann = cann, cmg = cmg, ERR = ERR)
                varc = np.mean(vary, axis=0)
                if cout:
                    if ('nc' in dtype) == False:
                        filename = filename + '.nc'
                    fodir = os.path.dirname(filename)
                    if os.path.isdir(fodir) == False:
                        os.makedirs(fodir)
                    ncw.write_woa1x1_4d(filename, np.arange(1,13), depth, lon, lat, varc, varname)

    return lon, lat, depth, varc

def ReadProjA(ybgn, yend, filename = '', varname = 'thetao', dtype = 'nc', cann = False):

    if filename == '':
        if varname == 'thetao':
            dirbase =  dbo.DirbaseDefault()
            filename = dirbase + '/Temperature/ProjD75/netCDF/tammon.yrYYYY.nc'
        elif varname == 'so':
            dirbase =  dbo.DirbaseDefault()
            filename = dirbase + '/Salinity/ProjD75/netCDF/tammon.yrYYYY.nc'


    for year in range(ybgn, yend+1):
        if dtype == 'nc':
            lon, lat, depth, var = ReadNc(filename.replace('YYYY', str(year)), varname)

            if cann:
                var = np.average(var, axis=0, weights = calendar.mdays[1:])
        if year == ybgn:
            vary = var[np.newaxis]
        else:
            vary = np.ma.vstack((vary, var[np.newaxis]))

    return lon, lat, depth, vary


def ReadProjAClim(ybgn, yend, filename = '', varname = 'thetao', dtype = 'nc', cann = False):
    
    lon, lat, depth, vary = ReadProjA(ybgn, yend, filename = filename, varname = varname, dtype = dtype, cann = cann)

    return lon, lat, depth, np.mean(vary, axis=0)



def ReadProjClimData(varname, fclm = '', cann = False):
    if fclm == '':
        if varname == 'thetao':
            dirbase =  dbo.DirbaseDefault()
            fclm = dirbase + '/Temperature/ProjD75/CLIM/woa05tmp_mod_6.15.R8'
        elif varname == 'so':
            dirbase =  dbo.DirbaseDefault()
            fclm = dirbase + '/Salinity/ProjD75/CLIM/woa05sal_mod_6.15.R8'

    dtype = np.dtype([('head', '<i'), ('var','<'+str(33*362)+'f8'), ('foot','<i')])
    chunk = np.fromfile(fclm, dtype=dtype)
    varM0 = chunk['var'].reshape(12,180,33,362)
    varM0 = varM0.T[:360,:28].T
    varM0 = np.transpose(varM0, (0,2,1,3))
    varM0[np.abs(varM0) == np.max(np.abs(varM0))] = -9.99e33
    varM0 = np.ma.masked_array(varM0, mask = (varM0==-9.99e33), fill_value = -9.99e33)
    
    if cann:
        varM0 = np.average(varM0, axis=0, weights = calendar.mdays[1:])

    return varM0



def ReadNc(filename, varname):    
    import netCDF4

    nc = netCDF4.Dataset(filename, 'r')
    lon = nc.variables['lon'][:]
    lat = nc.variables['lat'][:]
    # lon = nc.variables['longitude'][:]
    # lat = nc.variables['latitude'][:]
    depth = nc.variables['depth'][:]        
    var = nc.variables[varname][:]        
    
    return lon, lat, depth, var


def ReadGrb3d(filename, varname):
    import pygrib

    nc = netCDF4.Dataset(filename, 'r')
    lon = nc.variables['lon'][:]
    lat = nc.variables['lat'][:]
    # lon = nc.variables['longitude'][:]
    # lat = nc.variables['latitude'][:]
    depth = nc.variables['depth'][:]        
    var = nc.variables[varname][:]        
    
    return lon, lat, depth, var


def ReadGrb4d(filename, varname, nn, km, nv, ntgt):
    import pygrib

    grbf = pygrib.open(filename)
    for n in range(nn):
        for k in range(km):
            var[n,k] = grbf.message(mon * nv * km+k+1).data()[0]
    
    var[var > 9.9e36] = ERR
    var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

    ncw.write_woa1x1_4d(fnbase+str(year)+'.nc', 1.+np.arange(12.), depth, lon, lat, var, varname)
    subprocess.run('./nccomp.sh ' + fnbase+str(year)+'.nc', shell = True)
    
    return lon, lat, depth, var

def depth_gondola_100(grid = 'T'):
    depth = np.array([1.0,    3.5,    6.5,    10.0,   15.00, \
                      22.0,   30.5,   40.0,   50.0,   60.0,  \
                      70.0,   80.0,   90.0,   100.0,  110.0,  \
                      120.0,  130.0,  140.0,  150.0,  160.0,  \
                      170.0,  180.0,  190.0,  200.0,  212.5,  \
                      230.0,  250.0,  272.5,  300.0,  330.00,  \
                      362.5,  400.0,  440.0,  485.0,  540.00,  \
                      600.0,  665.0,  740.0,  820.0,  905.00,  \
                      1000.0, 1100.0, 1212.5, 1350.0, 1500.0, \
                      1650.0, 1812.5, 2000.0, 2225.0, 2475.0, \
                      2725.0, 3000.0, 3300.0, 3600.0, 3900.0, \
                      4200.0, 4550.0, 4975.0, 5500.0, 6150.0, \
                      6525.0])

    return depth


def depth_Proj():

    depth = np.array([0., 10., 20., 30., 50., 75., 100., 125., 150., 200., 250., 
                      300., 400., 500., 600., 700., 800., 900., 1000., 1100., 
                      1200., 1300., 1400., 1500., 1750., 2000., 2500., 3000.])

    return depth


def FileProj(filename, varname, dtype = 'nc', version=73, cptn = False, cmg = False):

    if filename == ''    :
        dirbase =  dbo.DirbaseDefault()
        if version == 73:
            prjdir = 'ProjDv7.3.1_CLIMSRV'
        elif version == 75:
            prjdir = 'ProjD75'

        if cmg:
            mgn = 'mg'
        else:
            mgn = ''

        if cptn * (varname == 'thetao'):
            pn = 'p'
        else:
            pn = ''
        
        if 'nc' in dtype:
            suff = '.nc'
            dtdir = '/netCDF/'
        elif 'grb' in dtype:
            suff = '.grb2'
            dtdir = '/grib2/'
        else:
            suff = ''
            dtdir = '/grads/'

        if varname == 'thetao':
            filename = dirbase + '/Temperature/'+prjdir+dtdir+pn+'temp'+mgn+'.YYYY'+suff
        elif varname == 'so':
            filename = dirbase + '/Salinity/'+prjdir+dtdir+'sal'+mgn+'.YYYY'+suff

    return filename

def FileProjClim(ybgn, yend, filename, varname, dtype = 'nc', version=73, cptn = False, cmg = False):

    if filename == '':
        filename = FileProj(filename, varname, dtype = dtype, version=version, cptn = cptn, cmg = cmg)

        if 'nc' in dtype:
            dtdir = '/netCDF/'
        else:
            dtdir = '/grads/'

        filename = filename.replace(dtdir, '/CLIM/').replace('YYYY', str(ybgn).zfill(4) + '-' + str(yend).zfill(4))

    return filename


