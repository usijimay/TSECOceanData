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



def grbts(flout, year, lon, lat, depth, t, s, csh = False):

    nm = np.shape(t)[0]
    km = np.shape(t)[1]
    jm = np.shape(t)[2]
    im = np.shape(t)[3]

    if nm == 14:
        mbgn = 0
    elif nm == 12:
        mbgn = 1

    mend = mbgn + nm -1

    mskt = t.mask
    t = t.data
    t[mskt] = 1.e20

    msks = s.mask
    s = s.data
    s[msks] = 1.e20
    
    ftmpt = os.path.splitext(flout)[0] + '_t.nc'
    ncw.write_woa1x1_4d(ftmpt, np.arange(nm), depth, lon, lat, t, 'thetao')  
    ftmps = os.path.splitext(flout)[0] + '_s.nc'
    ncw.write_woa1x1_4d(ftmps, np.arange(nm), depth, lon, lat, s, 'so')  

    if os.path.isfile(tsdir+'fsrc/grboutts.exe') == False:
        wkgdir = os.getcwd()
        os.chdir(tsdir+'fsrc/')
        subprocess.run(['make', 'grboutts'])
        os.chdir(wkgdir)

    if csh:
        seds = 'sed -e s%@fltin@%'+ftmpt+'% -e s%@flsin@%'+ftmps+'% -e s%@flout@%'+flout \
            +'% -e s%@im@%'+str(im)+'% -e s%@jm@%'+str(jm)+'% -e s%@km@%'+str(km)+'% -e s%@nm@%'+str(nm) \
            +'% -e s%@iyr@%'+str(year)+'% -e s%@mbgn@%'+str(mbgn)+'% -e s%@mend@%'+str(mend)+'% -e s%@dms@%1.e20% ' \
            +tsdir+'exec/template/grboutts.sh_template > '+tsdir+'exec/grboutts.sh'
        subprocess.run(seds, shell=True)
        subprocess.run('chmod a+x '+tsdir+'exec/grboutts.sh', shell=True)
        subprocess.run(tsdir+'exec/grboutts.sh', shell=True)
        subprocess.run('rm '+ tsdir+'exec/grboutts.sh', shell=True)        
    else:
        nmlst = \
            "&nml_grboutts \n " \
            + "fltin   = \""+ftmpt+"\", \n " \
            + "flsin   = \""+ftmps+"\", \n " \
            + "flout   = \""+flout+"\", \n " \
            + "im      = "+str(im)+", \n " \
            + "jm      = "+str(jm)+", \n " \
            + "km      = "+str(km)+", \n " \
            + "nm      = "+str(nm)+", \n " \
            + "iyr     = "+str(year)+", \n " \
            + "mbgn    = "+str(mbgn)+", \n " \
            + "mend    = "+str(mend)+", \n " \
            + "dms     = 1.e20, \n" \
            + "/"
        subprocess.run('./grboutts.exe', input=nmlst, text=True, cwd = tsdir+'fsrc')        
                
    subprocess.run('rm '+ ftmpt, shell=True)
    subprocess.run('rm '+ ftmps, shell=True)


def grbsi(flout, year, lon, lat, si, kpara = 91, prec=0.01, csh = False):

    nm = np.shape(si)[0]
    jm = np.shape(si)[1]
    im = np.shape(si)[2]

    if nm == 14:
        mbgn = 0
    elif nm == 12:
        mbgn = 1

    mend = mbgn + nm -1

    msk = si.mask
    si = si.data
    si[msk] = 1.e20

    ftmpsi = os.path.splitext(flout)[0] + '.nc'
    ncw.write_woa1x1_3d(ftmpsi, np.arange(nm), lon, lat, si, 'siconc') 

    if os.path.isfile(tsdir+'fsrc/grboutsi.exe') == False:
        wkgdir = os.getcwd()
        os.chdir(tsdir+'fsrc/')
        subprocess.run(['make', 'grboutsi'])
        os.chdir(wkgdir)

    if csh:
        seds = 'sed -e s%@flvar@%'+ftmpsi+'% -e s%@flout@%'+flout \
            +'% -e s%@im@%'+str(im)+'% -e s%@jm@%'+str(jm)+'% -e s%@nm@%'+str(nm) \
            +'% -e s%@iyr@%'+str(year)+'% -e s%@mbgn@%'+str(mbgn)+'% -e s%@mend@%'+str(mend) \
            +'% -e s%@kpara@%'+str(kpara)+'% -e s%@prec@%'+str(prec)+'% -e s%@dms@%1.e20% ' \
            +tsdir+'exec/template/grboutsi.sh_template > '+tsdir+'exec/grboutsi.sh'

        subprocess.run(seds, shell=True)
        subprocess.run('chmod a+x '+tsdir+'exec/grboutsi.sh', shell=True)
        subprocess.run(tsdir+'exec/grboutsi.sh', shell=True)
        subprocess.run('rm '+ tsdir+'exec/grboutsi.sh', shell=True)        
    else:
        nmlst = \
            "&nml_grboutsi \n " \
            + "flvar   = \""+ftmpsi+"\", \n " \
            + "flout   = \""+flout+"\", \n " \
            + "im      = "+str(im)+", \n " \
            + "jm      = "+str(jm)+", \n " \
            + "nm      = "+str(nm)+", \n " \
            + "iyr     = "+str(year)+", \n " \
            + "mbgn    = "+str(mbgn)+", \n " \
            + "mend    = "+str(mend)+", \n " \
            + "kpara   = "+str(kpara)+", \n " \
            + "dms     = 1.e20, \n" \
            + "prec    = "+str(prec)+", \n " \
            + "/"
        subprocess.run('./grboutsi.exe', input=nmlst, text=True, cwd = tsdir+'fsrc')   
            
    subprocess.run('rm '+ ftmpsi, shell=True)



def grbptb(flout, year, lon, lat, var0, kpara = 1, prec = 0.001, csh = False):

    nm = np.shape(var0)[0]
    km = np.shape(var0)[1]
    jm = np.shape(var0)[2]
    im = np.shape(var0)[3]

    if nm == 14:
        mbgn = 0
    elif nm == 12:
        mbgn = 1

    mend = mbgn + nm -1

    msk = var0.mask
    var0 = var0.data
    var0[msk] = 1.e20


    ftmpptb = os.path.splitext(flout)[0] + '.nc'
    ncw.write_woa1x1_4d(ftmpptb, np.arange(nm), 1+np.arange(km), lon, lat, var0, 'var')  

    if os.path.isfile(tsdir+'fsrc/grboutptb.exe') == False:
        wkgdir = os.getcwd()
        os.chdir(tsdir+'fsrc/')
        subprocess.run(['make', 'grboutptb'])
        os.chdir(wkgdir)

    if csh:
        seds = 'sed -e s%@flvar@%'+ftmpptb+'% -e s%@flout@%'+flout \
            +'% -e s%@im@%'+str(im)+'% -e s%@jm@%'+str(jm)+'% -e s%@km@%'+str(km)+'% -e s%@nm@%'+str(nm) \
            +'% -e s%@iyr@%'+str(year)+'% -e s%@mbgn@%'+str(mbgn)+'% -e s%@mend@%'+str(mend) \
            +'% -e s%@kpara@%'+str(kpara)+'% -e s%@prec@%'+str(prec)+'% -e s%@dms@%1.e20% ' \
            +tsdir+'exec/template/grboutptb.sh_template > '+tsdir+'exec/grboutptb.sh'

        subprocess.run(seds, shell=True)
        subprocess.run('chmod a+x '+tsdir+'exec/grboutptb.sh', shell=True)
        subprocess.run(tsdir+'exec/grboutptb.sh', shell=True)
        subprocess.run('rm '+ tsdir+'exec/grboutptb.sh', shell=True)
    else:
        nmlst = \
            "&nml_grboutptb \n " \
            + "flvar   = \""+ftmpptb+"\", \n " \
            + "flout   = \""+flout+"\", \n " \
            + "im      = "+str(im)+", \n " \
            + "jm      = "+str(jm)+", \n " \
            + "km      = "+str(km)+", \n " \
            + "nm      = "+str(nm)+", \n " \
            + "iyr     = "+str(year)+", \n " \
            + "mbgn    = "+str(mbgn)+", \n " \
            + "mend    = "+str(mend)+", \n " \
            + "kpara   = "+str(kpara)+", \n " \
            + "dms     = 1.e20, \n" \
            + "prec    = "+str(prec)+", \n " \
            + "/"
        subprocess.run('./grboutptb.exe', input=nmlst, text=True, cwd = tsdir+'fsrc')   
        
    subprocess.run('rm '+ ftmpptb, shell=True)



# def grb4d(var0, csh = False):

#     nm = np.shape(var0)[0]
#     km = np.shape(var0)[1]
#     jm = np.shape(var0)[2]
#     im = np.shape(var0)[3]

#     msk0 = var0.mask
#     var0 = var0.data
#     var0[msk0] = 1.e20

#     ncw.write_woa1x1_4d('vartmp.nc', np.arange(nm), np.arange(km), lon, lat, var0, 'var')  
#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout4py.F90_template > '+tsdir+'fsrc/grbout4py.F90', shell=True)
    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/grbout4py.F90 '+dinclib+' -o grbout.exe', shell=True)
#     subprocess.run('./grbout.exe', shell=True)
    
#     var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(nm,km,jm,im)
#     var[var > 0.1*1.e20] = ERR
#     var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

#     subprocess.run('rm ./vartmp.nc', shell=True)
#     subprocess.run('rm ./msktmp.nc', shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/grbout4py.F90', shell=True)
#     subprocess.run('rm ./grbout.exe', shell=True)    


# def grbts(flout, year, lon, lat, depth, t, s):

#     nm = np.shape(t)[0]
#     km = np.shape(t)[1]
#     jm = np.shape(t)[2]
#     im = np.shape(t)[3]

#     if nm == 14:
#         mbgn = 0
#     elif nm == 12:
#         mbgn = 1

#     mend = mbgn + nm -1

#     mskt = t.mask
#     t = t.data
#     t[mskt] = 1.e20

#     msks = s.mask
#     s = s.data
#     s[msks] = 1.e20

#     ncw.write_woa1x1_4d('ttmp.nc', np.arange(nm), depth, lon, lat, t, 'thetao')  
#     ncw.write_woa1x1_4d('stmp.nc', np.arange(nm), depth, lon, lat, s, 'so')  
    
#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@flout@/vartmp.grb2'+'/ -e s/@iyr@/'+str(year)+'/ -e s/@mbgn@/'+str(mbgn)+'/ -e s/@mend@/'+str(mend)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbouttspy.F90_template > '+tsdir+'fsrc/grbouttspy.F90', shell=True)

    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/grbouttspy.F90 '+dinclib+' -o grbout.exe', shell=True)
#     subprocess.run('./grbout.exe', shell=True)    

#     subprocess.run('rm ./ttmp.nc', shell=True)
#     subprocess.run('rm ./stmp.nc', shell=True)
#     subprocess.run('mv ./vartmp.grb2 ' + flout, shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/grbouttspy.F90', shell=True)
#     subprocess.run('rm ./grbout.exe', shell=True)    


# def grbsi(flout, year, lon, lat, si, kpara = 91, prec=0.01):

#     nm = np.shape(si)[0]
#     jm = np.shape(si)[1]
#     im = np.shape(si)[2]

#     if nm == 14:
#         mbgn = 0
#     elif nm == 12:
#         mbgn = 1

#     mend = mbgn + nm -1

#     msk = si.mask
#     si = si.data
#     si[msk] = 1.e20

#     ncw.write_woa1x1_3d('vartmp.nc', np.arange(nm), lon, lat, si, 'siconc')  
    
#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@flout@/vartmp.grb2'+'/ -e s/@iyr@/'+str(year)+'/ -e s/@mbgn@/'+str(mbgn)+'/ -e s/@mend@/'+str(mend)+'/ -e s/@kpara@/'+str(kpara)+'/ -e s/@prec@/'+str(prec)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grboutsipy.F90_template > '+tsdir+'fsrc/grboutsipy.F90', shell=True)
    
    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/grboutsipy.F90 '+dinclib+' -o grbout.exe', shell=True)
#     subprocess.run('./grbout.exe', shell=True)    

#     subprocess.run('rm ./vartmp.nc', shell=True)
#     subprocess.run('mv ./vartmp.grb2 ' + flout, shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/grboutsipy.F90', shell=True)
#     subprocess.run('rm ./grbout.exe', shell=True)    


# def grbptb(flout, year, lon, lat, var0, kpara = 1, prec = 0.001):

#     nm = np.shape(var0)[0]
#     km = np.shape(var0)[1]
#     jm = np.shape(var0)[2]
#     im = np.shape(var0)[3]

#     if nm == 14:
#         mbgn = 0
#     elif nm == 12:
#         mbgn = 1

#     mend = mbgn + nm -1

#     msk = var0.mask
#     var0 = var0.data
#     var0[msk] = 1.e20

#     ncw.write_woa1x1_4d('vartmp.nc', np.arange(nm), 1+np.arange(km), lon, lat, var0, 'var')  

#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@flout@/vartmp.grb2'+'/ -e s/@iyr@/'+str(year)+'/ -e s/@mbgn@/'+str(mbgn)+'/ -e s/@mend@/'+str(mend)+'/ -e s/@kpara@/'+str(kpara)+'/ -e s/@prec@/'+str(prec)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grboutptbpy.F90_template > '+tsdir+'fsrc/grboutptbpy.F90', shell=True)    
    
    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/grboutptbpy.F90 '+dinclib+' -o grbout.exe', shell=True)
#     subprocess.run('./grbout.exe', shell=True)    

#     subprocess.run('rm ./vartmp.nc', shell=True)
#     subprocess.run('mv ./vartmp.grb2 ' + flout, shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/grboutptbpy.F90', shell=True)
#     subprocess.run('rm ./grbout.exe', shell=True)    



# def grb4d(var0):

#     nm = np.shape(var0)[0]
#     km = np.shape(var0)[1]
#     jm = np.shape(var0)[2]
#     im = np.shape(var0)[3]

#     msk0 = var0.mask
#     var0 = var0.data
#     var0[msk0] = 1.e20

#     ncw.write_woa1x1_4d('vartmp.nc', np.arange(nm), np.arange(km), lon, lat, var0, 'var')  
#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout4py.F90_template > '+tsdir+'fsrc/grbout4py.F90', shell=True)
    
#     dinclib = varsrv.dinclibname()
#     subprocess.run('ifort '+tsdir+'fsrc/grbout4py.F90 '+dinclib+' -o grbout.exe', shell=True)
#     subprocess.run('./grbout.exe', shell=True)
    
#     var = np.fromfile('vartmp.dat', '>f')[1:-1].reshape(nm,km,jm,im)
#     var[var > 0.1*1.e20] = ERR
#     var = np.ma.masked_array(var, mask = (var == ERR), fill_value = ERR)

#     subprocess.run('rm ./vartmp.nc', shell=True)
#     subprocess.run('rm ./msktmp.nc', shell=True)
#     subprocess.run('rm '+tsdir+'fsrc/grbout4py.F90', shell=True)
#     subprocess.run('rm ./grbout.exe', shell=True)    


# def grb5d(flout, year, lon, lat, depth, var0, kpara):

#     vm = np.shape(var0)[0]
#     nm = np.shape(var0)[1]
#     km = np.shape(var0)[2]
#     jm = np.shape(var0)[3]
#     im = np.shape(var0)[4]

#     if nm == 14:
#         mbgn = 0
#     elif nm == 12:
#         mbgn = 1

#     mend = mbgn + nm -1

#     msk0 = var0.mask
#     var0 = var0.data
#     var0[msk0] = 1.e20

#     # ncw.write_woa1x1_4d('vartmp.nc', np.arange(vm*nm), depth, lon, lat, var0, 'var')  
#     ncw.write_woa1x1_4d('vartmp.nc', np.arange(vm*nm), depth, lon, lat, var0.reshape(vm*nm, km, jm, im), 'var')  

#     for n in range(vm):
#         if n == 0:            
#             kparac = str(int(kpara[n]))
#         else:
#             kparac = kparac + ', ' + str(int(kpara[n])) 
    
#     print(1)
#     subprocess.run('sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@mm@/'+str(vm)+'/ -e s/@flout@/vartmp.grb2'+'/ -e s/@iyr@/'+str(year)+'/ -e s/@mbgn@/'+str(mbgn)+'/ -e s/@mend@/'+str(mend)+'/ -e s/@kpara@/'+kparac+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout5py.F90_template > '+tsdir+'fsrc/grbout5py.F90', shell=True)
#     sedcmd = 'sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@mm@/'+str(vm)+'/ -e s/@flout@/vartmp.grb2'+'/ -e s/@iyr@/'+str(year)+'/ -e s/@mbgn@/'+str(mbgn)+'/ -e s/@mend@/'+str(mend)+'/ -e s/@kpara@/'+kparac+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout5py.F90_template > '+tsdir+'fsrc/grbout5py.F90'

#     sedcmd = 'sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@mm@/'+str(vm)+'/ -e s/@flout@/vartmp.grb2'+'/ -e s/@iyr@/'+str(year)+'/ -e s/@mbgn@/'+str(mbgn)+'/ -e s/@mend@/'+str(mend)+'/ -e s/@kpara@/'+kparac+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout5py.F90_template > '+tsdir+'fsrc/grbout5py.F90'    

#     print(2)
#     sedcmd = 'sed -e s/@im@/'+str(im)+'/ -e s/@jm@/'+str(jm)+'/ -e s/@km@/'+str(km)+'/ -e s/@nm@/'+str(nm)+'/ -e s/@mm@/'+str(vm)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout5py.F90_template > '+tsdir+'fsrc/grbout5py.F90'    
#     subprocess.run(sedcmd, shell=True)

#     print(3)
#     sedcmd = 'sed -e s/@im@/'+str(im)+'/ -e s/@flout@/vartmp.grb2'+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout5py.F90_template > '+tsdir+'fsrc/grbout5py.F90'    
#     subprocess.run(sedcmd, shell=True)

#     print(4)
#     sedcmd = 'sed -e s/@im@/'+str(im)+'/ -e s/@flout@/vartmp.grb2'+'/ -e s/@iyr@/'+str(year)+'/ -e s/@mbgn@/'+str(mbgn)+'/ -e s/@mend@/'+str(mend)+'/ -e s/@kpara@/'+kparac+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout5py.F90_template > '+tsdir+'fsrc/grbout5py.F90'    
#     subprocess.run(sedcmd, shell=True)

#     print(5)
#     sedcmd = 'sed -e s/@im@/'+str(im)+'/ -e s/@iyr@/'+str(year)+'/ -e s/@mbgn@/'+str(mbgn)+'/ -e s/@mend@/'+str(mend)+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout5py.F90_template > '+tsdir+'fsrc/grbout5py.F90'    
#     subprocess.run(sedcmd, shell=True)

#     print(6)
#     sedcmd = 'sed -e s/@im@/'+str(im)+'/ -e s/@kpara@/'+kparac+'/ -e s/@dms@/1.e20/ '+tsdir+'fsrc/grbout5py.F90_template > '+tsdir+'fsrc/grbout5py.F90'    
#     subprocess.run(sedcmd, shell=True)

#     print(7)
    
#     # dinclib = varsrv.dinclibname()
#     # subprocess.run('ifort '+tsdir+'fsrc/grbout5py.F90 '+dinclib+' -o grbout.exe', shell=True)
#     # subprocess.run('./grbout.exe', shell=True)    

#     # subprocess.run('rm ./vartmp.nc', shell=True)
#     # subprocess.run('mv ./vartmp.grb2 ' + flout, shell=True)
#     # subprocess.run('rm '+tsdir+'fsrc/grbout5py.F90', shell=True)
#     # subprocess.run('rm ./grbout.exe', shell=True)    


