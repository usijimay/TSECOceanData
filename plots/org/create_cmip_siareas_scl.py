import os
import numpy as np
import netCDF4
import tsec.input_file_cmip as ifc
import matplotlib.pyplot as plt
from matplotlib import cm

ybgn = 1850
yend = 2100

# ynbgn = 2001; ynend = 2020
# ynbgn = 1979; ynend = 2018
ynbgn = 2004; ynend = 2014
    
varname = 'siareas'
# varname = 'siarean'


rmy = 11

def main():
    # global model, varmms
    global var, scl    
    print(model)
    configulation()
    var = data(filenames, varname).data

    # (running_mean(var, rmy)/np.mean(var[ynbgn-ybgn:ynend-ybgn+1], axis=0)).reshape(-1).astype('<f').tofile(fnameout)
    scl = (running_mean(var, rmy)/np.mean(var[ynbgn-ybgn:ynend-ybgn+1], axis=0))
    scl.reshape(-1).astype('<f').tofile(fnameout)
    plot()    
        
def configulation():
    global filenames, fnameout
    
    filenames = ifc.input_file_cmip_nasb2019(varname, model, 'historical', ybgn = ybgn, yend = 2014, pforcingdir = 'r1i', spf = False, dirbase = '/nas/personal/usijimay/CMIP/integ/CMIP6/')
    filenames = np.r_[filenames, ifc.input_file_cmip_nasb2019(varname, model, 'ssp585', ybgn = 2015, yend = yend, pforcingdir = 'r1i', spf = False, dirbase = '/nas/personal/usijimay/CMIP/integ/CMIP6/')]

    # fnameout = 'siareas_' + str(np.size(models)) + 'mmm.dat'
    # fnameout = 'siareas_n1979-2018_' + str(np.size(models)) + 'mmm.dat'
    # fnameout = 'siareas_n1979-2018_' + str(np.size(models)) + 'mmm_'+str(rmy)+'yrm.dat'
    
    fnameout = '/nas/personal/usijimay/TSE-C/CMIP_trend/'+model+'/'+model+'_'+varname+'_n'+str(ynbgn)+'-'+str(ynend)+'_'+str(rmy)+'yrm.dat'
    if 'MIROC' in model:
        fnameout = '/nas/personal/usijimay/TSE-C/CMIP_trend/'+model+'/'+model+'_'+varname+'_n'+str(ynbgn)+'-'+str(ynend)+'_'+str(rmy)+'yrm_org.dat'

    if os.path.isdir(os.path.dirname(fnameout)) == False:
        os.makedirs(os.path.dirname(fnameout))        


def data(filenames, varname):

    var = np.array([])
    for filename in filenames:
        nc = netCDF4.Dataset(filename, 'r')
        var = np.concatenate([var, nc.variables[varname]], axis=0)

    var = var.reshape(-1, 12)

    return var

            
        
def plot():

    nmn = np.size(models)
    ybgnf = 1950; yendf = 2100
    figdir = 'fig/trend_ssp585/'+model+'/'
    yearc = str(ybgnf) + '-' + str(yend)

    # ynbgn = 2001; ynend = 2020
    # ynbgn = 1979; ynend = 2018
    yearcn = str(ynbgn) + '-' + str(ynend)        

    year = np.arange(ybgn, yend+1)
    month = 1.5 + np.arange(12)    
    # plt.rcParams['font.size'] = 6
    plt.rcParams['font.size'] = 5
    # plt.rcParams['font.size'] = 11
    # plt.rcParams['font.size'] = 20    

    hrmy = int(0.5*(rmy-1))

    
    pngfile = figdir + model+'_'+varname+'-t_'+yearc+'_'+str(rmy)+'yrm.png'
    plt.figure()
    ax = plt.subplot(1,1,1)
    for m in range(12):
        varf = np.r_[np.tile(np.mean(var[:rmy,m]), hrmy), running_mean(var[:,m], rmy), np.tile(np.mean(var[-rmy:-1,m]), hrmy)]        
        ax.plot(year, varf, color = cm.jet(m/(12-1)), label = str(m+1))

    varf = np.r_[np.tile(np.mean(var[:rmy]), hrmy), running_mean(np.mean(var, axis=1), rmy), np.tile(np.mean(var[-rmy:-1]), hrmy)]                
    ax.plot(year, varf, color = 'k', linewidth = 4, label = 'annual mean')

    # ax.set_ylim(0, 1.5e13)
    ax.set_ylim(0, 3.e1)
    # ax.set_xlim(ybgn, yend)
    ax.set_xlim(ybgnf, yend)    
    # ax.set_xticks(1+np.arange(12))
    ax.legend()
    # plt.suptitle()
    # plt.tight_layout(rect=[0,0,1,0.96])
    plt.tight_layout()
    plt.savefig(pngfile)

    pngfile = figdir + model+'_'+varname+'_n'+yearcn+'-t_'+yearc+'_'+str(rmy)+'yrm.png'
    plt.figure()
    ax = plt.subplot(1,1,1)    
    for m in range(12):
        varf = np.r_[np.tile(scl[0,m], hrmy), scl[:,m], np.tile(scl[-1,m], hrmy)]
        
        ax.plot(year, varf, color = cm.jet(m/(12-1)), label = str(m+1))
        
    varf = np.r_[np.tile(np.mean(scl[0]), hrmy), np.mean(scl, axis=1), np.tile(np.mean(scl[-1]), hrmy)]
    ax.plot(year, varf, color = 'k', linewidth = 4, label = 'annual mean')

    # ax.set_ylim(0, 1.5e13)
    # ax.set_ylim(0, 2.5)
    # ax.set_xlim(ybgn, yend)
    ax.set_ylim(0, 1.5)
    ax.set_xlim(ybgnf, yendf)    
    # ax.set_xlim(1979, yend)            
    # ax.set_xticks(1+np.arange(12))
    ax.legend()
    # plt.suptitle()
    # plt.tight_layout(rect=[0,0,1,0.96])
    plt.tight_layout()
    plt.savefig(pngfile)



def running_mean(var, rmy):

    varrm = np.zeros_like(var)
    varrm[0] = np.mean(var[:rmy], axis=0)
    for n in range(np.shape(var)[0]-rmy):
        varrm[n+1] = varrm[n] + (var[n+rmy]-var[n])/rmy

    return varrm[:-rmy+1]
        


# models = np.sort(os.listdir('/nas/personal/usijimay/CMIP/integ/CMIP6/CMIP/historical/SImon/'+varname+''))
# models = np.sort(os.listdir('/nas/personal/usijimay/CMIP/integ/CMIP6/ScenarioMIP/ssp585/SImon/'+varname+''))
# models = ['MRI-ESM2-0', 'MIROC6', 'GFDL-CM4', 'IPSL-CM6A-LR']
# models = ['NorESM2-LM', 'NorESM2-MM']
# models = ['ACCESS-CM2', 'MPI-ESM1-2-HR']

models = np.array(['BCC-CSM2-MR', 'CESM2', 'CESM2-WACCM', 'CIESM', 'CMCC-CM2-SR5',
                   'CNRM-CM6-1','CNRM-CM6-1-HR', 'CanESM5', 'CanESM5-CanOE',
                   'E3SM-1-1', 'FGOALS-f3-L', 'FGOALS-g3',
                   'FIO-ESM-2-0', 'GFDL-ESM4', 
                   'HadGEM3-GC31-MM', 'INM-CM4-8', 'INM-CM5-0',
                   'MPI-ESM1-2-LR', 'NESM3',
                   'NorESM2-LM', 'NorESM2-MM'])

for model in models:
    main()
