import numpy as np
import netCDF4
import matplotlib.pyplot as plt
from matplotlib import cm

dataname = 'COBESIC2'
varname = 'siareas'

# ybgn = 1955
# yend = 2020

# ybgn = 1956
# yend = 2018
ybgn = 1950
yend = 2016
# yend = 2020

ybgn = 1850
yend = 2020

# ynbgn = 1979; ynend = 2018
ynbgn = 2004; ynend = 2014
rmy = 11
# cftr = True
cftr = False


def main():
    global varS, sclS, varN, sclN
    configulation()
    varS = data(ifbases, ybgn, yend)
    varS = varS.reshape(-1,12)
    if cftr:
        sclS = data_scl(fscls)    
        varS = np.concatenate([varS, np.mean(varS[ynbgn-ybgn:ynend-ybgn+1],axis=0)*sclS[yend-ybgn+1:]], axis=0)
    # rt = np.zeros(3*12)
    # rt[4:4+2*12] = 0.5/24. + np.arange(24)/24.
    # rt[4+2*12:] = 1.    
    # rt = rt.reshape(3,12)
    
    # varS[2018-ybgn:2021-ybgn] = (1-rt) * varS[2018-ybgn:2021-ybgn] + rt * np.mean(varS[ynbgn-ybgn:ynend-ybgn+1],axis=0)*sclS[2018-ybgn:2021-ybgn]

    if cftr:    
        plot(ybgn, 2100, varS)
    else:
        plot(ybgn, yend, varS)    
    # plot1(ybgn, yend, var)

    varN = data(ifbasen, ybgn, yend, varname = 'siarean')
    varN = varN.reshape(-1,12)
    if cftr:    
        sclN = data_scl(fscln)
        varN = np.concatenate([varN, np.mean(varN[ynbgn-ybgn:ynend-ybgn+1],axis=0)*sclN[yend-ybgn+1:]], axis=0)

    
    # varN[2018-ybgn:2021-ybgn] = (1-rt) * varN[2018-ybgn:2021-ybgn] + rt * np.mean(varN[ynbgn-ybgn:ynend-ybgn+1],axis=0)*sclN[2018-ybgn:2021-ybgn]

    if cftr:    
        plot(ybgn, 2100, varN, vname = 'siarean')
    else:
        plot(ybgn, yend, varN, vname = 'siarean')        
    
def configulation():
    global ifbases, fscls, ifbasen, fscln

    # ifbases = '/nas/personal/usijimay/obs/SeaIce/COBESIC2/netCDF/siareas.'
    ifbases = '/nas/personal/usijimay/obs/SeaIce/COBESIC2/netCDF/siareas_input.'    
    fscls = 'siareas_n'+str(ynbgn)+'-'+str(ynend)+'_34mmm_'+str(rmy)+'yrm.dat'
    # ifbasen = '/nas/personal/usijimay/obs/SeaIce/COBESIC2/netCDF/siarean.'
    ifbasen = '/nas/personal/usijimay/obs/SeaIce/COBESIC2/netCDF/siarean_input.'    
    fscln = 'siarean_n'+str(ynbgn)+'-'+str(ynend)+'_29mmm_'+str(rmy)+'yrm.dat'       
    # ifbase = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_pub/netCDF/siareas.'
    # ifbase = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_pub_Ishii/netCDF/siareas.'
    # ifbase = '/nas/personal/usijimay/obs/SeaIce/COBESIC2_tsec_Ishii/netCDF/siareas.'        

def data(ifbase, ybgn, yend, varname = 'siareas'):
    print(ifbase)
    var = np.array([])
    for year in range(ybgn, yend+1):
        nc = netCDF4.Dataset(ifbase + str(year) + '.nc', 'r')
        var = np.concatenate([var, nc.variables[varname][:]], axis=0)        

    return var

def data_scl(fscl):

    scl = np.fromfile(fscl, '<f').reshape(-1,12)
    # scl = running_mean(scl, rmy)
    scl = np.concatenate([np.tile(scl[0], (int(0.5*(rmy-1)),1)), scl, np.tile(scl[-1], (int(0.5*(rmy-1)),1))], axis=0)
    scl = scl[ybgn-1850:]    

    return scl 

def plot(ybgn, yend, siareas, vname = 'siareas', ymin = 0., ymax = 20.):

    figdir = 'fig/trend_ssp585/'

    yearc = str(ybgn) + '-' + str(yend)

    # ynbgn = 2001; ynend = 2020
    # ynbgn = 1979; ynend = 2018
    yearcn = str(ynbgn) + '-' + str(ynend)        

    year = np.arange(ybgn, yend+1)
    month = 1.5 + np.arange(12)    
    # plt.rcParams['font.size'] = 6
    plt.rcParams['font.size'] = 5
    # plt.rcParams['font.size'] = 11
    # plt.rcParams['font.size'] = 20    

    pngfile = figdir + vname+'-t_input_proj_f'+yearcn+'_'+yearc+'_'+str(rmy)+'yrm.png'
    plt.figure()
    ax = plt.subplot(1,1,1)
    for m in range(12):
        ax.plot(year, siareas[:,m], color = cm.jet(m/(12-1)), label = str(m+1))
        
    ax.plot(year, np.mean(siareas, axis = 1), color = 'k', linewidth = 4, label = 'annual mean')

    # ax.set_ylim(0, 1.5e13)
    # ax.set_ylim(0, 3.e1)
    ax.set_ylim(ymin, ymax)    
    ax.set_xlim(ybgn, yend)
    ax.legend()

    plt.tight_layout()
    plt.savefig(pngfile)
    
def plot1(ybgn, yend, var):
    
    figdir = 'fig/obs/'
    year = np.arange(ybgn, yend+1)
    month = 1.5 + np.arange(12)

    yearc = str(ybgn) + '-' + str(yend)
    ynbgn = 2001; ynend = 2020    
    yearcn = str(ynbgn) + '-' + str(ynend)        
    
    plt.rcParams['font.size'] = 20    

    # varf = np.mean(var, axis=1)
    # pngfile = figdir + dataname + '_siareas-t_'+yearc+'_annmean.png'
    # plt.figure()
    # ax = plt.subplot(1,1,1)
    # ax.plot(year, varf, color = 'k', linewidth = 4)

    # # ax.set_ylim(0, 3.e1)
    # ax.set_ylim(1.e1, 1.3e1)    
    # ax.set_xlim(ybgn, yend)
    # # ax.set_xticks(1+np.arange(12))
    # # ax.legend()
    # plt.tight_layout()
    # plt.savefig(pngfile)

    # for mon in range(12):
    #     varf = var[:,mon]
    #     pngfile = figdir + dataname + '_siareas-t_'+yearc+'_'+str(mon+1).zfill(2)+'.png'
    #     plt.figure()
    #     ax = plt.subplot(1,1,1)
    #     ax.plot(year, varf, color = 'k', linewidth = 4)
        
    #     # ax.set_ylim(0, 3.e1)
    #     # ax.set_ylim(1.e1, 1.3e1) 
    #     ax.set_ylim(1.e0, 2.0e1)         
    #     ax.set_xlim(ybgn, yend)
    #     # ax.set_xticks(1+np.arange(12))
    #     # ax.legend()
    #     plt.tight_layout()
    #     plt.savefig(pngfile)

    # for n in range(4):
    for n in range(10):        
        if int((n-1)/3) == 0:
            rmy = 11
        elif int((n-1)/3) == 1:
            rmy = 15
        elif int((n-1)/3) == 2:
            rmy = 21
        elif int((n-1)/3) == 3:
            rmy = 41

        if n == 0:
            varf0 = var.copy()
            pngbase = figdir + dataname + '_siareas-t_'+yearc
            ymin, ymax = 1.e1, 1.3e1
            yminm, ymaxm = 1.e0, 2.e1
        elif np.mod(n-1,3) == 0:
            hrmy = int(0.5*(rmy-1))
            varf0 = running_mean(var, rmy)
            varf0 = np.concatenate([np.tile(varf0[0], (hrmy,1)), varf0, np.tile(varf0[-1], (hrmy,1))], axis=0)
            pngbase = figdir + dataname + '_siareas-t_'+str(rmy)+'yrm_'+yearc
            ymin, ymax = 1.e1, 1.3e1
            yminm, ymaxm = 1.e0, 2.e1
        elif np.mod(n-1,3) == 1:
            hrmy = int(0.5*(rmy-1))
            varf0 = running_mean(var, rmy)
            varf0 = np.concatenate([np.tile(varf0[0], (hrmy,1)), varf0, np.tile(varf0[-1], (hrmy,1))], axis=0)
            varf0 = varf0/varf0[-1]
            pngbase = figdir + dataname + '_siareas-t_'+str(rmy)+'yrm_n'+str(yend-rmy+1)+'-'+str(yend)+'_'+yearc
            ymin, ymax = 0.8e0, 1.2e0
            yminm, ymaxm = 0.8e0, 1.2e0
        elif np.mod(n-1,3) == 2:
            hrmy = int(0.5*(rmy-1))
            varf0 = running_mean(var, rmy)
            varf0 = np.concatenate([np.tile(varf0[0], (hrmy,1)), varf0, np.tile(varf0[-1], (hrmy,1))], axis=0)
            varf0 = var - varf0
            pngbase = figdir + dataname + '_siareas-t_ex'+str(rmy)+'yrm_'+yearc
            ymin, ymax = -3.e0, 3e0
            yminm, ymaxm = -3.e0, 3.e0
        


        varf = np.mean(varf0, axis=1)        
        pngfile = pngbase+'_annmean.png'
        plt.figure()
        ax = plt.subplot(1,1,1)
        ax.plot(year, varf, color = 'k', linewidth = 4)
        
        ax.set_ylim(ymin, ymax)    
        ax.set_xlim(ybgn, yend)
        plt.tight_layout()
        plt.savefig(pngfile)
        
        for mon in range(12):
            if n == 0:
                ymin, ymax = 1.e1, 1.3e1
                

            varf = varf0[:,mon]
            pngfile = pngbase+'_'+str(mon+1).zfill(2)+'.png'
            plt.figure()
            ax = plt.subplot(1,1,1)
            ax.plot(year, varf, color = 'k', linewidth = 4)
            ax.set_ylim(yminm, ymaxm)         
            ax.set_xlim(ybgn, yend)
            plt.tight_layout()
            plt.savefig(pngfile)
            
            
def running_mean(var, rmy):

    varrm = np.zeros_like(var)
    varrm[0] = np.mean(var[:rmy], axis=0)
    for n in range(np.shape(var)[0]-rmy):
        varrm[n+1] = varrm[n] + (var[n+rmy]-var[n])/rmy

    return varrm[:-rmy+1]



main()

        
    
    
    
        
