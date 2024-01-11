import os
import sys
import subprocess
import numpy as np
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(tsdir+"../machine")
import varsrv
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw
# import vfills.cpython-vfills.cpython-37m-x86_64-linux-gnu

def vfill(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True):

    if np.size(np.shape(var0)) == 2:
        var = vfill2(var0, lon, lat, msk, ERR = ERR, mskfill = mskfill)
    elif np.size(np.shape(var0)) == 3:
        var = vfill3(var0, lon, lat, msk, ERR = ERR, mskfill = mskfill)
    elif np.size(np.shape(var0)) == 4:
        var = vfill4(var0, lon, lat, msk, ERR = ERR, mskfill = mskfill)
    elif np.size(np.shape(var0)) == 5:
        var = vfill5(var0, lon, lat, msk, ERR = ERR, mskfill = mskfill)

    return var


def vfill2(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True):

    im = np.size(lon)
    jm = np.size(lat)    
    msk0 = var0.mask
    var0 = var0.data
    var0[msk0] = 1.e20

    # if mskfill:
    #     var0[msk0*(msk==0)] = 1.e20

    ncw.write_woa1x1_3d('vartmp.nc', 1+np.arange(1), lon, lat, var0[np.newaxis], 'var')  
    ncw.write_woa1x1_3d('msktmp.nc', 1+np.arange(1), lon, lat, msk[np.newaxis], 'msk')  

    subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/vfill2py.F90_template > '+tsdir+'fsrc/vfill2py.F90', shell=True)
    
    dinclib = varsrv.dinclibname()
    subprocess.run('ifort '+tsdir+'fsrc/vfill2py.F90 '+dinclib+' -o vfill.exe', shell=True)
    subprocess.run('./vfill.exe', shell=True)
    
    var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(jm,im)
    var[var > 0.1*1.e20] = ERR
    if mskfill:
        var[msk==0] = ERR
    var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)    

    subprocess.run('rm ./vartmp.nc', shell=True)
    subprocess.run('rm ./msktmp.nc', shell=True)
    subprocess.run('rm '+tsdir+'fsrc/vfill2py.F90', shell=True)
    subprocess.run('rm ./vartmp.dat', shell=True)
    subprocess.run('rm ./vfill.exe', shell=True)    

    

    return var

def vfill3(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True):

    im = np.size(lon)
    jm = np.size(lat)    
    km = np.shape(var0)[0]
    cmk = (np.shape(msk)[0] == km)
    if cmk == False:
        msk = np.tile(msk, (km,1,1))

    msk0 = var0.mask
    var0 = var0.data
    var0[msk0] = 1.e20
    # if mskfill:
    #     var0[msk0*(msk==0)] = 1.e20

    ncw.write_woa1x1_3d('vartmp.nc', np.arange(km), lon, lat, var0, 'var')  
    ncw.write_woa1x1_3d('msktmp.nc', np.arange(km), lon, lat, msk, 'msk')  


    subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/vfill3py.F90_template > '+tsdir+'fsrc/vfill3py.F90', shell=True)
    
    dinclib = varsrv.dinclibname()
    subprocess.run('ifort '+tsdir+'fsrc/vfill3py.F90 '+dinclib+' -o vfill.exe', shell=True)
    subprocess.run('./vfill.exe', shell=True)
    
    var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(km,jm,im)
    var[var > 0.1*1.e20] = ERR
    if mskfill:
        var[msk==0] = ERR
    var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

    subprocess.run('rm ./vartmp.nc', shell=True)
    subprocess.run('rm ./msktmp.nc', shell=True)
    subprocess.run('rm '+tsdir+'fsrc/vfill3py.F90', shell=True)
    subprocess.run('rm ./vartmp.dat', shell=True)
    subprocess.run('rm ./vfill.exe', shell=True)    

    return var


def vfill4(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True):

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

    ncw.write_woa1x1_4d('vartmp.nc', np.arange(nm), np.arange(km), lon, lat, var0, 'var')  
    ncw.write_woa1x1_3d('msktmp.nc', np.arange(km), lon, lat, msk, 'msk')  


    subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/vfill4py.F90_template > '+tsdir+'fsrc/vfill4py.F90', shell=True)
    
    dinclib = varsrv.dinclibname()
    subprocess.run('ifort '+tsdir+'fsrc/vfill4py.F90 '+dinclib+' -o vfill.exe', shell=True)
    subprocess.run('./vfill.exe', shell=True)
    
    var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(nm,km,jm,im)
    var[var > 0.1*1.e20] = ERR
    if mskfill:
        var[((np.abs(var)>0.1*np.abs(ERR))+(msk==0))>=1] = ERR
    var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

    subprocess.run('rm ./vartmp.nc', shell=True)
    subprocess.run('rm ./msktmp.nc', shell=True)
    subprocess.run('rm '+tsdir+'fsrc/vfill4py.F90', shell=True)
    subprocess.run('rm ./vartmp.dat', shell=True)
    subprocess.run('rm ./vfill.exe', shell=True)    

    return var


def vfill5(var0, lon, lat, msk, ERR = -9.99e33, mskfill = True):
    
    mm = np.shape(var0)[0]
    nm = np.shape(var0)[1]
    km = np.shape(var0)[2]
    cmk = (np.shape(msk)[0] == km)
    if cmk == False:
        msk = np.tile(msk, (km,1,1))

    for m in range(mm):
        print(m)
        varm = vfill4(var0[m], lon, lat, msk, ERR = -9.99e33, mskfill = mskfill)        

        if m == 0:
            var = varm[np.newaxis]
        else:
            var = np.ma.vstack((var, varm[np.newaxis]))

    return var



# def vfill3(var0, lon, lat, msk, ERR = -9.99e33):

#     km = np.shape(var0)[0]
#     cmk = (np.size(np.shape(var0)) == np.size(np.shape(msk)))
#     for k in range(km):
#         if cmk:
#             vark = vfill2(var0[k], lon, lat, msk[k], ERR = -9.99e33)        
#         else:
#             vark = vfill2(var0[k], lon, lat, msk, ERR = -9.99e33)        

#         if k == 0:
#             var = vark[np.newaxis]
#         else:
#             var = np.ma.vstack((var, vark[np.newaxis]))

#     return var


# def vfill4(var0, lon, lat, msk, ERR = -9.99e33):
    
#     nm = np.shape(var0)[0]
#     km = np.shape(var0)[1]
#     cmk = (np.shape(msk)[0] == km)
#     if cmk == False:
#         msk = np.tile(msk, (km,1,1))

#     for n in range(nm):
#         print(n)
#         varn = vfill3(var0[n], lon, lat, msk, ERR = -9.99e33)        

#         if n == 0:
#             var = varn[np.newaxis]
#         else:
#             var = np.ma.vstack((var, varn[np.newaxis]))

#     return var


# def vfill5(var0, lon, lat, msk, ERR = -9.99e33):
    
#     mm = np.shape(var0)[0]
#     nm = np.shape(var0)[1]
#     km = np.shape(var0)[2]
#     cmk = (np.shape(msk)[0] == km)
#     for m in range(mm):
#         for n in range(nm):
#             for k in range(km):
#                 if cmk:
#                     vark = vfill2(var0[m,n,k], lon, lat, msk[k], ERR = -9.99e33)        
#                 else:
#                     vark = vfill2(var0[m,n,k], lon, lat, msk, ERR = -9.99e33)        

#                 if k == 0:
#                     varn = vark[np.newaxis]
#                 else:
#                     varn = np.ma.vstack((varn, vark[np.newaxis]))
#             if n == 0:
#                 varm = varn[np.newaxis]
#             else:
#                 varm = np.ma.vstack((varm, varn[np.newaxis]))
#         if m == 0:
#             var = varm[np.newaxis]
#         else:
#             var = np.ma.vstack((var, varm[np.newaxis]))

#     return var


