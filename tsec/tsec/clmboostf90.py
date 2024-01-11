import os
import sys
import subprocess
import numpy as np
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(tsdir+"../machine")
import varsrv
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw


def clmbst3d(var0, ERR = -9.99e33):

    nm = np.shape(var0)[0]
    jm = np.shape(var0)[1]
    im = np.shape(var0)[2]

    msk0 = var0.mask
    var0 = var0.data
    var0[msk0] = 1.e20

    ncw.write_woa1x1_3d('vartmp.nc', np.arange(nm), np.arange(im), np.arange(jm), var0, 'var')  
    subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/clmboost3py.F90_template > '+tsdir+'fsrc/clmboost3py.F90', shell=True)
    
    dinclib = varsrv.dinclibname()
    subprocess.run('ifort '+tsdir+'fsrc/clmboost3py.F90 '+dinclib+' -o clmboost.exe', shell=True)
    subprocess.run('./clmboost.exe', shell=True)
    
    var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(nm,jm,im)
    var[var > 0.1*1.e20] = ERR
    var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

    subprocess.run('rm ./vartmp.nc', shell=True)
    subprocess.run('rm ./vartmp.dat', shell=True)
    subprocess.run('rm '+tsdir+'fsrc/clmboost3py.F90', shell=True)
    subprocess.run('rm ./clmboost.exe', shell=True)    

    return var


def clmbst4d(var0, ERR = -9.99e33):

    nm = np.shape(var0)[0]
    km = np.shape(var0)[1]
    jm = np.shape(var0)[2]
    im = np.shape(var0)[3]

    msk0 = var0.mask
    var0 = var0.data
    var0[msk0] = 1.e20

    ncw.write_woa1x1_4d('vartmp.nc', np.arange(nm), np.arange(km), np.arange(im), np.arange(jm), var0, 'var')  
    subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/clmboost4py.F90_template > '+tsdir+'fsrc/clmboost4py.F90', shell=True)
    
    dinclib = varsrv.dinclibname()
    subprocess.run('ifort '+tsdir+'fsrc/clmboost4py.F90 '+dinclib+' -o clmboost.exe', shell=True)
    subprocess.run('./clmboost.exe', shell=True)
    
    var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(nm,km,jm,im)
    var[var > 0.1*1.e20] = ERR
    var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

    subprocess.run('rm ./vartmp.nc', shell=True)
    subprocess.run('rm ./vartmp.dat', shell=True)
    subprocess.run('rm '+tsdir+'fsrc/clmboost4py.F90', shell=True)
    subprocess.run('rm ./clmboost.exe', shell=True)    

    return var

