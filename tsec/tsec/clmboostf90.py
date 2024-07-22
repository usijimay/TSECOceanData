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


def clmbst3d(var0, ERR = -9.99e33, expid = '', wrkdir = varsrv.datadirname()+'/TSE-C/Work/', csh = False):

    var = clmbst4d(var0[:,np.newaxis], ERR = ERR, expid = expid, wrkdir = wrkdir, csh = csh)

    return var[:,0]


def clmbst4d(var0, ERR = -9.99e33, expid = '', wrkdir = varsrv.datadirname()+'/TSE-C/Work/', csh = False):

    if os.path.isdir(wrkdir) == False:
        os.makedirs(wrkdir)

    nm = np.shape(var0)[0]
    km = np.shape(var0)[1]
    jm = np.shape(var0)[2]
    im = np.shape(var0)[3]

    msk0 = var0.mask
    var0 = var0.data
    var0[msk0] = 1.e20

    rndmn = u''.join(random.choice(string.ascii_letters + string.digits)
                         for c in range(30))    
    flvar = wrkdir + expid + '_clmbst4_'+rndmn+'.nc'
    flout = wrkdir + expid + '_clmbst4_'+rndmn+'.dat'

    if os.path.isdir(os.path.dirname(flvar)) == False:
        os.makedirs(os.path.dirname(flvar))

    while os.path.isfile(flvar):
        rndmn = u''.join(random.choice(string.ascii_letters + string.digits)
                         for c in range(30))
        flvar = wrkdir + expid + '_clmbst4_'+rndmn+'.nc'
        flout = wrkdir + expid + '_clmbst4_'+rndmn+'.dat'                
        
    ncw.write_woa1x1_4d(flvar, np.arange(nm), np.arange(km), np.arange(im), np.arange(jm), var0, 'var')  
    
    if os.path.isfile(tsdir+'fsrc/clmboost4.exe') == False:
        wkgdir = os.getcwd()
        os.chdir(tsdir+'fsrc/')
        subprocess.run(['make', 'clmboost4'])
        os.chdir(wkgdir)

    if csh:
        seds = 'sed -e s%@flvar@%'+flvar+'% -e s%@flout@%'+flout \
            +'% -e s%@im@%'+str(im)+'% -e s%@jm@%'+str(jm)+'% -e s%@km@%'+str(km)+'% -e s%@nm@%'+str(nm) + '% -e s%@dms@%1.e20% ' \
            +tsdir+'exec/template/clmboost4.sh_template > '+tsdir+'exec/clmboost4.sh'
        
        subprocess.run(seds, shell=True)
        subprocess.run('chmod a+x '+tsdir+'exec/clmboost4.sh', shell=True)
        subprocess.run(tsdir+'exec/clmboost4.sh', shell=True)
        subprocess.run('rm '+ tsdir+'exec/clmboost4.sh', shell=True)
    else:
        nmlst = \
            "&nml_clmboost4 \n " \
            + "flvar   = \""+flvar+"\", \n " \
            + "flout   = \""+flout+"\", \n " \
            + "im      = "+str(im)+", \n " \
            + "jm      = "+str(jm)+", \n " \
            + "km      = "+str(km)+", \n " \
            + "nm      = "+str(nm)+", \n " \
            + "dms     = 1.e20, \n" \
            + "/"
        subprocess.run('./clmboost4.exe', input=nmlst, text=True, cwd = tsdir+'fsrc')
        
    var = np.fromfile(flout, '>f')[1:-1].reshape(nm,km,jm,im)
    var[var > 0.1*1.e20] = ERR
    var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

    subprocess.run('rm '+ flvar, shell=True)
    subprocess.run('rm '+ flout, shell=True)

    return var



# def clmbst3d(var0, ERR = -9.99e33):

#     nm = np.shape(var0)[0]
#     jm = np.shape(var0)[1]
#     im = np.shape(var0)[2]

#     msk0 = var0.mask
#     var0 = var0.data
#     var0[msk0] = 1.e20

#     ncw.write_woa1x1_3d('vartmp.nc', np.arange(nm), np.arange(im), np.arange(jm), var0, 'var')  
#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/clmboost3py.F90_template > '+tsdir+'fsrc/clmboost3py.F90', shell=True)
    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/clmboost3py.F90 '+dinclib+' -o clmboost.exe', shell=True)
#     subprocess.run('./clmboost.exe', shell=True)
    
#     var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(nm,jm,im)
#     var[var > 0.1*1.e20] = ERR
#     var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

#     subprocess.run('rm ./vartmp.nc', shell=True)
#     subprocess.run('rm ./vartmp.dat', shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/clmboost3py.F90', shell=True)
#     subprocess.run('rm ./clmboost.exe', shell=True)    

#     return var


# def clmbst4d(var0, ERR = -9.99e33):

#     nm = np.shape(var0)[0]
#     km = np.shape(var0)[1]
#     jm = np.shape(var0)[2]
#     im = np.shape(var0)[3]

#     msk0 = var0.mask
#     var0 = var0.data
#     var0[msk0] = 1.e20

#     ncw.write_woa1x1_4d('vartmp.nc', np.arange(nm), np.arange(km), np.arange(im), np.arange(jm), var0, 'var')  
#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/clmboost4py.F90_template > '+tsdir+'fsrc/clmboost4py.F90', shell=True)
    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/clmboost4py.F90 '+dinclib+' -o clmboost.exe', shell=True)
#     subprocess.run('./clmboost.exe', shell=True)
    
#     var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(nm,km,jm,im)
#     var[var > 0.1*1.e20] = ERR
#     var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

#     subprocess.run('rm ./vartmp.nc', shell=True)
#     subprocess.run('rm ./vartmp.dat', shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/clmboost4py.F90', shell=True)
#     subprocess.run('rm ./clmboost.exe', shell=True)    

#     return var

