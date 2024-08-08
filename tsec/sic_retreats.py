import os
import sys
import subprocess
import numpy as np
import netCDF4
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.append(tsdir+".")
import tsec.read_msks as rm
sys.path.append(tsdir+"../obs")
import obs.read_sst_module as rs
import obs.dirbaseobs as dbo
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw


varname = 'siconc'
ybgn = 1995
yend = 2014
cmg = True

def retreat_100(ybgn, yend, fnamei = '', fnameo = '', varname = 'siconc', cmg = True, hemi = 'S', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):
    
    if fnamei == '':
        fnamei = dbo.DirbaseDefault()+'/SST/COBESST2_CLIMSRV/netCDF/cobe-sst2.YYYY.nc'
        if cmg:
            fnamei = fnamei.replace('.YYYY', 'mg.YYYY')
    if fnameo == '':
        fnameo = fnamei.replace('netCDF', 'Retreat100_'+str(ybgn)+'-'+str(yend))[:-7]
    
    fdiro = os.path.dirname(fnameo)
    if os.path.isdir(fdiro) == False:
        renew = True
        
    fnameo0 = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefault(user = user0))
    fdiro0 = os.path.dirname(fnameo0)
    if os.path.isdir(fdiro0) == False:    
        ccp0 = False
        clnk = False                
    
    if renew:
        if os.path.islink(fdiro):
            subprocess.run('rm '+fdiro, shell=True)        
        if os.path.isdir(fdiro):
            subprocess.run('rm -r '+fdiro, shell=True)
        if ccp0:
            subprocess.run('cp -r '+fdiro0+' '+fdiro, shell=True)
        else:
            if clnk:
                subprocess.run('ln -sfn '+fdiro0+' '+fdiro, shell=True)
            else:
                if os.path.isdir(fdiro) == False:
                    os.makedirs(fdiro)                

                lon, lat, vclm = rs.read_COBESST2_clim(ybgn, yend, filename = fnamei, varname = varname, cmg = cmg)
                if cmg:
                    msk = rm.read_mskB()[0]
                else:
                    msk = 1-vclm[0].mask.astype(float)

                im = np.shape(vclm)[-1]     
                jm = np.shape(vclm)[-2]     
                if hemi == 'S':
                    vclm[:,int(0.5*jm):] = 0.
                    for j in range(int(0.5*jm)):
                        if (np.sum(vclm[:,j]) > 0):
                            jmax = j + 5                        
                    for j in range(int(0.5*jm)):
                        jmin = j
                        if (np.sum(vclm[:,j]) > 0):        
                            break
                elif hemi == 'N':
                    vclm[:,:int(0.5*jm)] = 0.

                areacello = msk * np.cos(np.deg2rad(lat))[:,np.newaxis] 
                areaclm = np.sum(vclm * areacello, axis=(-2,-1))
                vmin1 = 1.5e-1; vmin2 = 1.5e-1
                vmax = 0.85

                var0 = vclm.copy()
                var0 = var0[:,jmin:jmax]        
                for pct in range(100, 0, -1):
                    var_out = np.zeros((12, jm, im))
                    for m in range(12):
                        area0 = areaclm[m] * pct/100.
                        var, area = retreat(var0[m], area0, msk[jmin:jmax], areacello[jmin:jmax], lat[jmin:jmax], vmin1 = vmin1, vmin2 = vmin2, vmax = vmax)
                        
                        var_out[m,jmin:jmax] = var
                        var0[m] = var.copy()

                        print(m, pct, area, areaclm[m])
            
                    var_out[var_out < vmin2] = 0.
                    var_out = var_out.T
                    var_out[msk.T == 0.] = -9.99e33
                    var_out = var_out.T
                    var_out = np.ma.masked_array(var_out, mask = (var_out==-9.99e33), fill_value = -9.99e33)

                    ncw.write_woa1x1_3d(fnameo+str(pct).zfill(3)+'pct.nc', 1.+np.arange(12), np.arange(0.5, 360.5), np.arange(-89.5, 90.5), var_out, varname)
                    # subprocess.run('/nas/personal/usijimay/obs/Temperature/ProjD75/nccomp.sh ' + fobase+str(pct).zfill(3)+'pct.nc', shell = True)

def retreat_1000(ybgn, yend, fnamei = '', fnameo = '', varname = 'siconc', cmg = True, hemi = 'S', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):
    
    if fnamei == '':
        fnamei = dbo.DirbaseDefault()+'/SST/COBESST2_CLIMSRV/netCDF/cobe-sst2.YYYY.nc'
        if cmg:
            fnamei = fnamei.replace('.YYYY', 'mg.YYYY')
    if fnameo == '':
        fnameo = fnamei.replace('netCDF', 'Retreat1000_'+str(ybgn)+'-'+str(yend))[:-7]
            
    fdiro = os.path.dirname(fnameo)
    if os.path.isdir(fdiro) == False:
        renew = True
        
    fnameo0 = fnameo.replace(dbo.DirbaseDefault(), dbo.DirbaseDefaultDev(user = user0))
    fdiro0 = os.path.dirname(fnameo0)
    if os.path.isdir(fdiro0) == False:    
        ccp0 = False
        clnk = False                
    
    if renew:
        if os.path.islink(fdiro):
            subprocess.run('rm '+fdiro, shell=True)
        if os.path.isdir(fdiro):
            subprocess.run('rm -r '+fdiro, shell=True)            
        if ccp0:
            subprocess.run('cp -r '+fdiro0+' '+fdiro, shell=True)
        else:
            if clnk:
                subprocess.run('ln -sfn '+fdiro0+' '+fdiro, shell=True)
            else:
                if os.path.isdir(fdiro) == False:
                    os.makedirs(fdiro)                
                lon, lat, vclm = rs.read_COBESST2_clim(ybgn, yend, filename = fnamei, varname = varname, cmg = cmg)
                if cmg:
                    msk = rm.read_mskB()[0]
                else:
                    msk = 1-vclm[0].mask.astype(float)

                im = np.shape(vclm)[-1]     
                jm = np.shape(vclm)[-2]     
                if hemi == 'S':
                    vclm[:,int(0.5*jm):] = 0.
                    for j in range(int(0.5*jm)):
                        if (np.sum(vclm[:,j]) > 0):
                            jmax = j + 5                        
                    for j in range(int(0.5*jm)):
                        jmin = j
                        if (np.sum(vclm[:,j]) > 0):        
                            break
                elif hemi == 'N':
                    vclm[:,:int(0.5*jm)] = 0.

                areacello = msk * np.cos(np.deg2rad(lat))[:,np.newaxis] 
                areaclm = np.sum(vclm * areacello, axis=(-2,-1))
                vmin1 = 1.5e-1; vmin2 = 1.5e-1
                vmax = 0.85

                var0 = vclm.copy()
                var0 = var0[:,jmin:jmax]        
                for pml in range(1000, 0, -1):
                    var_out = np.zeros((12, jm, im))
                    for m in range(12):
                        area0 = areaclm[m] * pml/1000.
                        var, area = retreat(var0[m], area0, msk[jmin:jmax], areacello[jmin:jmax], lat[jmin:jmax], vmin1 = vmin1, vmin2 = vmin2, vmax = vmax)
                
                        var_out[m,jmin:jmax] = var
                        var0[m] = var.copy()

                        print(m, pml, area, areaclm[m])
            
                    var_out[var_out < vmin2] = 0.
                    var_out = var_out.T
                    var_out[msk.T == 0.] = -9.99e33
                    var_out = var_out.T
                    var_out = np.ma.masked_array(var_out, mask = (var_out==-9.99e33), fill_value = -9.99e33)

                    ncw.write_woa1x1_3d(fnameo+str(pml).zfill(4)+'pml.nc', 1.+np.arange(12), np.arange(0.5, 360.5), np.arange(-89.5, 90.5), var_out, varname)
                    # subprocess.run('/nas/personal/usijimay/obs/Temperature/ProjD75/nccomp.sh ' + fobase+str(pct).zfill(3)+'pct.nc', shell = True)


def retreat(var0, area0, msk, areacellos, lat, vmin1 = 1.e-2, vmin2 = 5.e-2, vmax = 0.85):

    msk = np.concatenate([msk[0:1], msk, msk[-1:]], axis=0)
    msk = np.concatenate([msk[:,-1:], msk, msk[:,0:1]], axis=1)    
    
    # # ------weight-------------
    # #    2
    # # 3  0  1
    # #    4
    # # ------weight-------------
  
    
    msk5 = np.zeros((5, np.shape(msk)[0]-2, np.shape(msk)[1]-2))
    msk5[0] = msk[1:-1,1:-1]
    msk5[1] = msk[1:-1,2:]
    msk5[2] = msk[2:,1:-1]
    msk5[3] = msk[1:-1,0:-2]
    msk5[4] = msk[0:-2,1:-1]    
    weight = np.zeros_like(msk5)    
    # lnd = np.where((np.sum(msk5, axis=0) == 0.), 1,0)    
    ntc = np.where((np.sum(msk5[1:], axis=0) < 4.)*(msk5[0] ==1.), 1,0)
    ntc = np.concatenate([ntc[0:1], ntc, ntc[-1:]], axis=0)
    ntc = np.concatenate([ntc[:,-1:], ntc, ntc[:,0:1]], axis=1)
    ntc5=np.zeros_like(msk5)
    ntc5[0] = ntc[1:-1,1:-1]
    ntc5[1] = ntc[1:-1,2:]
    ntc5[2] = ntc[2:,1:-1]
    ntc5[3] = ntc[1:-1,0:-2]
    ntc5[4] = ntc[0:-2,1:-1]    
    # nntc = ((np.sum(nntc5[1:]) > 0)*(nntc5[0]==0)).astype(np.float)
    opo = np.where((np.sum(msk5, axis=0) == 5.), 1,0)
    # weight[0] = 4 * opo + ntc
    # # weight[2,-1] = 0.
    # weight[1:] = opo
    weight[1:] = msk5[1:] # - ntc5[1:]
    weight[0] = np.sum(weight[1:]) * msk5[0]
    weight2 = weight.copy()
    weight2[1:] = msk5[1:] - ntc5[1:]
    weight2[0] = np.sum(weight2[1:]) * msk5[0]    
    
    # weight[0] = (weight[0].T * np.cos(np.deg2rad(lat))).T
    # weight[1] = (weight[1].T * np.cos(np.deg2rad(lat))).T
    # weight[2] = (weight[2].T * np.cos(np.deg2rad(lat+1))).T
    # weight[3] = (weight[3].T * np.cos(np.deg2rad(lat))).T
    # weight[4] = (weight[4].T * np.cos(np.deg2rad(lat-1))).T
    weight0 = weight.copy()

    wgts = np.sum(weight, axis=0)
    wgts2 = np.sum(weight2, axis=0)    
    area = np.sum(areacellos)
    areaa = np.sum(areacellos)

    n=0
    vmin10 = vmin1
    # for n in range(1000):
    while area > area0:    
        vmsk = (var0 == 0.)
        var05 = np.zeros_like(msk5)            
        var0 = np.concatenate([var0[0:1], var0, var0[-1:]], axis=0)    
        var0 = np.concatenate([var0[:,-1:], var0, var0[:,0:1]], axis=1)
        var05[0] = var0[1:-1,1:-1]
        var05[1] = var0[1:-1,2:]
        var05[2] = var0[2:,1:-1]
        var05[3] = var0[1:-1,0:-2]
        var05[4] = var0[0:-2,1:-1]                 
        var = np.sum(var05 * weight, axis=0)
        var[wgts > 0.] = var[wgts > 0.]/wgts[wgts>0.]        
        var[var > vmax] = var05[0][var > vmax]

        cmx = np.where((var > var05[0])*(ntc5[0]==1.), 1, 0)
        cmx5 = np.zeros_like(msk5)            
        cmx = np.concatenate([cmx[0:1], cmx, cmx[-1:]], axis=0)    
        cmx = np.concatenate([cmx[:,-1:], cmx, cmx[:,0:1]], axis=1)
        cmx5[0] = cmx[1:-1,1:-1]
        cmx5[1] = cmx[1:-1,2:]
        cmx5[2] = cmx[2:,1:-1]
        cmx5[3] = cmx[1:-1,0:-2]
        cmx5[4] = cmx[0:-2,1:-1]                 
        var[cmx5[0]==1] = var05[0][cmx5[0]==1]
        ncmx = np.where((np.sum(cmx5[1:]) > 0)*(cmx5[0]==0)*(msk5[0]==1.), 1, 0)        
        weight[1:] = msk5[1:] # - ntc5[1:]
        var[ncmx == 1.] = np.sum(var05 * weight2, axis=0)[ncmx==1.]/wgts2[ncmx==1]
        
        # var[var < var05[0]] = var05[0]                
        var[var < vmin1] = 0.
        var[vmsk] = 0.
        vararea = var.copy()
        vararea[vararea < vmin2] = 0.
        # area = np.tensordot(vararea, areacellos) * 1.e-12        
        area = np.tensordot(vararea, areacellos)
        var0 = var.copy()
        # if areaa < 0.99 * area:
        # if areaa < area:            
        #     # vmin1 = 2 * vmin1
        #     vmin1 = vmin1 + 0.5 * vmin10             
        #     print(vmin1)
        # if np.abs(areaa-area) < 5.e-7 * np.abs(areaa+area):
        # if np.abs(areaa-area) < 5.e-10 * np.abs(areaa+area):                        
        #     # vmin1 = 2 * vmin1
        #     vmin1 = vmin1 + 0.5 * vmin10             
        #     print(vmin1)
        areaa = area
        n+=1
        # print(n, area, area0)
        if np.mod(n, 10000) == 0:
            print(n, area, area0)        
        # if area < area0:
        #     break
        # if 30000 < n:
        #     break
        
    return var, area
    
def read_retreat_1000(pml, ybgn = 1995, yend = 2014, fnamei = '', varname = 'siconc', cmg = True, hemi = 'S'):
    
    if fnamei == '':
        fnamei = dbo.DirbaseDefault()+'/SST/COBESST2_CLIMSRV/Retreat1000_'+str(ybgn)+'-'+str(yend)+'/cobe-sst2.'+str(pml).zfill(4)+'pml.nc'
        if cmg:
            fnamei = fnamei.replace('cobe-sst2.', 'cobe-sst2mg.')

    nc = netCDF4.Dataset(fnamei, 'r')
    lon = nc.variables['lon'][:]
    lat = nc.variables['lat'][:]
    sic = nc.variables[varname][:]

    return lon, lat, sic

# main()
