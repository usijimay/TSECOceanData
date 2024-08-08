import os
import sys
import subprocess
import numpy as np
import netCDF4 
tsdir = os.path.dirname(os.path.abspath(__file__)) + '/'
# # import tsec.vfill as vf
# import tsec.vfillf90 as vf
# import tsec.obsd2mrid as o2m
import tsec.read_msks as rm
sys.path.append(tsdir+"../io_interface")
import io_interface.nc_write as ncw
sys.path.append(tsdir+"../obs")
import obs.read_ts_module as rts
import obs.read_sst_module as rt
sys.path.append(tsdir+"../machine")
import varsrv

ybgn = 1950; yend = 2022
varnames = ['thetao', 'so']

def main(varname, ybgn, yend, fbase0 = varsrv.datadirname()+'/TSE-C/CMIP_trend/EMS09/ssp245/varname_tospcsprj_10ycutoff_1st_butter_LP_5edge_Omon_EMS09_ssp245_101EM_1x1_1855-2025_r1961-2020.', fodir = varsrv.datadirname()+'/TSE-C/IntVrb/EMS09_1855-2025/', renew = False, ccp0 = False, clnk = False, user0 = 'usijimay'):

    if os.path.isdir(fodir) == False:
        os.makedirs(fodir)
    
    # msk = rm.read_mskB()[:52]
    for year in range(ybgn, yend+1):
        print(year)

        if varname == 'thetao':
            outputfile = fodir + 'ptempa.'+str(year)
        else:
            outputfile = fodir + 'sala.'+str(year)

        inputfile = outputfile.replace(varsrv.datausername(), user0)

        if renew or (os.path.isfile(outputfile) == False):
            if os.path.isfile(outputfile):
                subprocess.run('rm '+outputfile, shell=True)        
                        
            if os.path.isfile(inputfile) * ccp0:
                subprocess.run('cp '+inputfile+' '+outputfile, shell=True)
            else:
                if os.path.isfile(inputfile) * clnk:
                    subprocess.run('ln -sfn '+inputfile+' '+outputfile, shell=True)
                else:                                                    
                    varc = ReadDataHst(fbase0.replace('varname', varname), varname, year)
                    # lon, lat, depth, varo = rts.ReadProj(year, year, varname = varname, version=75, cptn = True)
                    # varo = varo[0]
                    # varo = o2m.o2md(varo)
                    
                    # if varname == 'thetao':
                    #     if year < 2022:
                    #         lono, lato, ssto = rt.read_COBESST2(year, year)
                    #     else:
                    #         lono, lato, ssto = rt.read_COBESST2(year, year, dsrv = 'JMA')
                    #     ssto = ssto[0]
                    #     varo[:,0] = ssto
                    
                    # varo = vfill.vfill4(varo, lon, lat, msk)   
                    # var = varo - varc

                    lon, lat, depth, varo = rts.ReadProj(year, year, varname = varname, version=73, cmg = True, cptn = True)
                    var = varo[0] - varc
                    # depth = o2m.depthm()

                    ncw.write_woa1x1_4d(outputfile, np.arange(1,13), depth, lon, lat, var, varname)  


def ReadDataHst(fbase0, varname, year):

    nc = netCDF4.Dataset(fbase0+str(year), 'r')
    var0 = nc.variables[varname][:]
    nc.close()

    return var0
    
# ybgn = 1955; yend = 2017
ybgn = 1961; yend = 2021
def PlotSSTGM(ybgn, yend, fodir = '/data38/theme-C/usijimay/TSE-C/IntVrb/EMS09_1855-2030/ptempa.', ar = 'gm', cann = True, cloop = True, dy = 1, mtrns = 1, xr=[1960, 2022]):        
    import calendar
    import matplotlib.pyplot as plt
    import seaborn as sns
    sns.set_theme(style = 'whitegrid', font_scale = 1.)

    day = calendar.mdays[1:]
    lon = np.arange(0.5, 360.5)
    lat = np.arange(-89.5, 90.5)
    msk = rm.read_mskB()[0]
    area = msk * np.cos(np.deg2rad(lat))[:,np.newaxis]
    for year in range(ybgn, yend+1):
        nc = netCDF4.Dataset(fodir+str(year))
        sst0 = nc.variables['thetao'][:,:1]
        if ar == 'gm':
            sstgm0 = np.sum(sst0.data*area, axis=(-2,-1))/np.sum(area, axis=(-2,-1))
        elif ar == 'nino34':
            sstgm0 = np.sum(sst0.data.T[190:240,85:95].T*area[85:95,190:240], axis=(-2,-1))/np.sum(area[85:95,190:240], axis=(-2,-1))
        elif ar == 'nino3':
            sstgm0 = np.sum(sst0.data.T[210:270,85:95].T*area[85:95,210:270], axis=(-2,-1))/np.sum(area[85:95,210:270], axis=(-2,-1))

        if cann:
            sstgm0 = np.average(sstgm0, axis=0, weights=day)
        if year == ybgn:
            sstgm = sstgm0.copy()
        else:
            sstgm = np.r_[sstgm, sstgm0]
    
    sstgm = sstgm.reshape(-1)
    print(np.shape(sstgm))
    col = 'r'
    col = 'b'
    # pngfile = 'fig/IntVrb/EMS09_1855-2030/sstgma-time_'+str(ybgn)+'-'+str(yend)+'_annmean.png'
    fig = plt.figure()
    ax = fig.subplots(1)

    if cann:
        pngfile = 'fig/IntVrb/EMS09_1855-2030/sst'+ar+'a-time_'+col+'_'+str(ybgn)+'-'+str(yend)+'_annmean.png'
        # ax.plot(np.arange(ybgn, yend+1), sstgm, 'k')
        ax.plot(np.arange(ybgn, (yend+1)), sstgm, col)
    else:
        pngfile = 'fig/IntVrb/EMS09_1855-2030/sst'+ar+'a-time_'+col+'_'+str(ybgn)+'-'+str(yend)+'_monthly.png'
        # ax.plot(np.arange(ybgn, yend+1), sstgm, 'k')
        ax.plot(0.5/12+np.arange(12*ybgn, 12*(yend+1))/12, sstgm, col)
        if cloop:
            a = (0.5+np.arange(12*dy))/12/dy
            ax.plot(0.5/12+np.arange(12*ybgn, 12*(yend+1))/12-(yend-ybgn-dy+1), sstgm, 'r')
            # ax.plot(ybgn-1+(mtrns-0.5)/12+np.arange(12*(dy+1))/12, sstgm[12*(yend-dy-1)+mtrns-1:12*yend+mtrns-1], 'r')
            ax.plot(ybgn+(mtrns-0.5)/12+np.arange(12*dy)/12, a*sstgm[mtrns-1:mtrns-1+12*dy]+(1-a)*sstgm[12*(yend+1-ybgn-dy)+mtrns-1:12*(yend+1-ybgn)+mtrns-1], 'g')
            # ax.plot(yend+(mtrns-0.5)/12-dy+np.arange(12*(dy+1))/12, sstgm[mtrns-1:mtrns-1+12*(dy+1)], 'r')
            ax.plot(0.5/12+np.arange(12*ybgn, 12*(yend+1))/12+(yend-ybgn-dy+1), sstgm, 'r')
            ax.plot(yend+1+(mtrns-0.5)/12-dy+np.arange(12*dy)/12, a*sstgm[mtrns-1:mtrns-1+12*dy]+(1-a)*sstgm[12*(yend+1-ybgn-dy)+mtrns-1:12*(yend+1-ybgn)+mtrns-1], 'g')

    # ax.set_xlim(ybgn, yend)
    ax.set_xlim(xr[0], xr[1])
    plt.tight_layout()
    plt.savefig(pngfile)
    print(pngfile)


# if __name__ == '__main__':
#     for varname in varnames:
#         main(varname, ybgn, yend)


