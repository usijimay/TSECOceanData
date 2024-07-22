import os
import sys
import subprocess
import random
import string
import numpy as np
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(tsdir+"../machine")
import varsrv
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw
# import vfills.cpython-vfills.cpython-37m-x86_64-linux-gnu

def vfill(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True, expid = '', wrkdir = varsrv.datadirname()+'/TSE-C/Work/', csh = False):

    if np.size(np.shape(var0)) == 2:
        var = vfill2(var0, lon, lat, msk, ERR = ERR, mskfill = mskfill, expid = expid, wrkdir = wrkdir, csh = csh)
    elif np.size(np.shape(var0)) == 3:
        var = vfill3(var0, lon, lat, msk, ERR = ERR, mskfill = mskfill, expid = expid, wrkdir = wrkdir, csh = csh)
    elif np.size(np.shape(var0)) == 4:
        var = vfill4(var0, lon, lat, msk, ERR = ERR, mskfill = mskfill, expid = expid, wrkdir = wrkdir, csh = csh)
    elif np.size(np.shape(var0)) == 5:
        var = vfill5(var0, lon, lat, msk, ERR = ERR, mskfill = mskfill, expid = expid, wrkdir = wrkdir, csh = csh)

    return var


def vfill2(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True, expid = '', wrkdir = varsrv.datadirname()+'/TSE-C/Work/', csh = False):

    var = vfill4(var0[np.newaxis, np.newaxis], lon, lat, msk, ERR = ERR, mskfill = mskfill, expid = expid, wrkdir = wrkdir, csh = csh)
    var = var[0,0]

    return var

def vfill3(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True, expid = '', wrkdir = varsrv.datadirname()+'/TSE-C/Work/', csh = False):

    var = vfill4(var0[np.newaxis], lon, lat, msk, ERR = ERR, mskfill = mskfill, expid = expid, wrkdir = wrkdir, csh = csh)
    var = var[0]

    return var


def vfill4(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True, expid = '', wrkdir = varsrv.datadirname()+'/TSE-C/Work/', csh = False):

    if os.path.isdir(wrkdir) == False:
        os.makedirs(wrkdir)

    im = np.size(lon)
    jm = np.size(lat)    
    nm = np.shape(var0)[0]
    km = np.shape(var0)[1]
    cmk = (np.shape(msk)[0] == km)
    if cmk == False:
        msk = np.tile(msk, (km,1,1))

    msk0 = var0.mask
    var0 = var0.data
    var0[msk0] = 1.e20
    # if mskfill:
    #     var0[msk0*(msk==0)] = 1.e20

    rndmn = u''.join(random.choice(string.ascii_letters + string.digits)
                         for c in range(30))    
    
    flvar = wrkdir + expid + '_vfill4_'+rndmn+'.nc'
    flmsk = wrkdir + expid + '_vfill4_msk_'+rndmn+'.nc'
    flout = wrkdir + expid + '_vfill4_'+rndmn+'.dat'
    if os.path.isdir(os.path.dirname(flvar)) == False:
        os.makedirs(os.path.dirname(flvar))

    while os.path.isfile(flvar):
        rndmn = u''.join(random.choice(string.ascii_letters + string.digits)
                         for c in range(30))    
        flvar = wrkdir + expid + '_vfill4_'+rndmn+'.nc'
        flmsk = wrkdir + expid + '_vfill4_msk_'+rndmn+'.nc'
        flout = wrkdir + expid + '_vfill4_'+rndmn+'.dat'        
                
    ncw.write_woa1x1_4d(flvar, np.arange(nm), np.arange(km), lon, lat, var0, 'var')  
    ncw.write_woa1x1_3d(flmsk, np.arange(km), lon, lat, msk, 'msk')  

    if os.path.isfile(tsdir+'fsrc/vfill4.exe') == False:
        wkgdir = os.getcwd()
        os.chdir(tsdir+'fsrc/')
        subprocess.run(['make', 'vfill4'])
        os.chdir(wkgdir)
        
    if csh:
        seds = 'sed -e s%@flvar@%'+flvar+'% -e s%@flmsk@%'+flmsk+'% -e s%@flout@%'+flout \
            +'% -e s%@im@%'+str(im)+'% -e s%@jm@%'+str(jm)+'% -e s%@km@%'+str(km)+'% -e s%@nm@%'+str(nm) + '% -e s%@dms@%1.e20% ' \
            +tsdir+'exec/template/vfill4.sh_template > '+tsdir+'exec/vfill4.sh'
        
        subprocess.run(seds, shell=True)
        subprocess.run('chmod a+x '+tsdir+'exec/vfill4.sh', shell=True)
        subprocess.run(tsdir+'exec/vfill4.sh', shell=True)
        subprocess.run('rm '+ tsdir+'exec/vfill4.sh', shell=True)           
    else:
        nmlst = \
            "&nml_vfill4 \n " \
            + "flvar   = \""+flvar+"\", \n " \
            + "flmsk   = \""+flmsk+"\", \n " \
            + "flout   = \""+flout+"\", \n " \
            + "im      = "+str(im)+", \n " \
            + "jm      = "+str(jm)+", \n " \
            + "km      = "+str(km)+", \n " \
            + "nm      = "+str(nm)+", \n " \
            + "dms     = 1.e20, \n" \
            + "/"
        subprocess.run('./vfill4.exe', input=nmlst, text=True, cwd = tsdir+'fsrc')        
                
    var = np.fromfile(flout, '>f')[1:-1].reshape(nm,km,jm,im)
    var[var > 0.1*1.e20] = ERR
    if mskfill:
        var[((np.abs(var)>0.1*np.abs(ERR))+(msk==0))>=1] = ERR
    var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

    subprocess.run('rm '+ flvar, shell=True)
    subprocess.run('rm '+ flmsk, shell=True)
    subprocess.run('rm '+ flout, shell=True)


    return var


def vfill5(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True, expid = '', wrkdir = varsrv.datadirname()+'/TSE-C/Work/', csh = False):
    
    mm = np.shape(var0)[0]
    nm = np.shape(var0)[1]
    km = np.shape(var0)[2]
    cmk = (np.shape(msk)[0] == km)
    if cmk == False:
        msk = np.tile(msk, (km,1,1))

    for m in range(mm):
        print(m)
        varm = vfill4(var0[m], lon, lat, msk, ERR = -9.99e33, mskfill = mskfill, expid = expid, wrkdir = wrkdir, csh = csh)        

        if m == 0:
            var = varm[np.newaxis]
        else:
            var = np.ma.vstack((var, varm[np.newaxis]))

    return var




# def vfill2(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True):

#     im = np.size(lon)
#     jm = np.size(lat)    
#     msk0 = var0.mask
#     var0 = var0.data
#     var0[msk0] = 1.e20

#     # if mskfill:
#     #     var0[msk0*(msk==0)] = 1.e20

#     ncw.write_woa1x1_3d('vartmp.nc', 1+np.arange(1), lon, lat, var0[np.newaxis], 'var')  
#     ncw.write_woa1x1_3d('msktmp.nc', 1+np.arange(1), lon, lat, msk[np.newaxis], 'msk')  

#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/vfill2py.F90_template > '+tsdir+'fsrc/vfill2py.F90', shell=True)
    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/vfill2py.F90 '+dinclib+' -o vfill.exe', shell=True)
#     subprocess.run('./vfill.exe', shell=True)
    
#     var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(jm,im)
#     var[var > 0.1*1.e20] = ERR
#     if mskfill:
#         var[msk==0] = ERR
#     var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)    

#     subprocess.run('rm ./vartmp.nc', shell=True)
#     subprocess.run('rm ./msktmp.nc', shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/vfill2py.F90', shell=True)
#     subprocess.run('rm ./vartmp.dat', shell=True)
#     subprocess.run('rm ./vfill.exe', shell=True)    

    

#     return var

# def vfill3(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True):

#     im = np.size(lon)
#     jm = np.size(lat)    
#     km = np.shape(var0)[0]
#     cmk = (np.shape(msk)[0] == km)
#     if cmk == False:
#         msk = np.tile(msk, (km,1,1))

#     msk0 = var0.mask
#     var0 = var0.data
#     var0[msk0] = 1.e20
#     # if mskfill:
#     #     var0[msk0*(msk==0)] = 1.e20

#     ncw.write_woa1x1_3d('vartmp.nc', np.arange(km), lon, lat, var0, 'var')  
#     ncw.write_woa1x1_3d('msktmp.nc', np.arange(km), lon, lat, msk, 'msk')  


#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/vfill3py.F90_template > '+tsdir+'fsrc/vfill3py.F90', shell=True)
    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/vfill3py.F90 '+dinclib+' -o vfill.exe', shell=True)
#     subprocess.run('./vfill.exe', shell=True)
    
#     var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(km,jm,im)
#     var[var > 0.1*1.e20] = ERR
#     if mskfill:
#         var[msk==0] = ERR
#     var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

#     subprocess.run('rm ./vartmp.nc', shell=True)
#     subprocess.run('rm ./msktmp.nc', shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/vfill3py.F90', shell=True)
#     subprocess.run('rm ./vartmp.dat', shell=True)
#     subprocess.run('rm ./vfill.exe', shell=True)    

#     return var


# def vfill4(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True):

#     im = np.size(lon)
#     jm = np.size(lat)    
#     nm = np.shape(var0)[0]
#     km = np.shape(var0)[1]
#     cmk = (np.shape(msk)[0] == km)
#     if cmk == False:
#         msk = np.tile(msk, (km,1,1))

#     msk0 = var0.mask
#     var0 = var0.data
#     var0[msk0] = 1.e20
#     # if mskfill:
#     #     var0[msk0*(msk==0)] = 1.e20

#     ncw.write_woa1x1_4d('vartmp.nc', np.arange(nm), np.arange(km), lon, lat, var0, 'var')  
#     ncw.write_woa1x1_3d('msktmp.nc', np.arange(km), lon, lat, msk, 'msk')  


#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/vfill4py.F90_template > '+tsdir+'fsrc/vfill4py.F90', shell=True)
    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/vfill4py.F90 '+dinclib+' -o vfill.exe', shell=True)
#     subprocess.run('./vfill.exe', shell=True)
    
#     var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(nm,km,jm,im)
#     var[var > 0.1*1.e20] = ERR
#     if mskfill:
#         var[((np.abs(var)>0.1*np.abs(ERR))+(msk==0))>=1] = ERR
#     var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

#     subprocess.run('rm ./vartmp.nc', shell=True)
#     subprocess.run('rm ./msktmp.nc', shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/vfill4py.F90', shell=True)
#     subprocess.run('rm ./vartmp.dat', shell=True)
#     subprocess.run('rm ./vfill.exe', shell=True)    

#     return var


# def vfill5(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True):
    
#     mm = np.shape(var0)[0]
#     nm = np.shape(var0)[1]
#     km = np.shape(var0)[2]
#     cmk = (np.shape(msk)[0] == km)
#     if cmk == False:
#         msk = np.tile(msk, (km,1,1))

#     for m in range(mm):
#         print(m)
#         varm = vfill4(var0[m], lon, lat, msk, ERR = -9.99e33, mskfill = mskfill)        

#         if m == 0:
#             var = varm[np.newaxis]
#         else:
#             var = np.ma.vstack((var, varm[np.newaxis]))

#     return var


