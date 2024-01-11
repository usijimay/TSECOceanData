import os
import numpy as np
import read_sst_module as rs
import matplotlib.pyplot as plt
import matplotlib.cm as cm

cobec = rs.read_sst_gm(1850, 2021, dataname = 'COBESST2', dsrv = 'CLIM', cann = True)
cobej = rs.read_sst_gm(1850, 2022, dataname = 'COBESST2', dsrv = 'JMA', cann = True)
ersst = rs.read_sst_gm(1854, 2022, dataname = 'ERSSTv5', cann = True)
had4m = rs.read_HadSST4_GM_csv(1850, 2022, cann = True)
had4l = rs.read_HadSST4_GM_csv(1850, 2022, cann = True, varname = 'lower_bound_95pct_bias_uncertainty_range')
had4u = rs.read_HadSST4_GM_csv(1850, 2022, cann = True, varname = 'upper_bound_95pct_bias_uncertainty_range')
hadis = rs.read_sst_gm(1870, 2022, dataname = 'HadISST1', cann = True)


ybgnr = 1961; yendr = 2020
yearcr = '_r'+str(ybgnr)+'-'+str(yendr)

figdir = 'fig/SSTGMs/'
if os.path.isdir(figdir) == False:
    os.makedirs(figdir)


pngfile = figdir + 'SSTGMANO4-time'+yearcr+'_annmean.png'    
print(pngfile)
fig = plt.figure()
ax = fig.subplots()
ax.plot(np.arange(1850, 2021+1), cobec - np.mean(cobec[ybgnr-1850:yendr+1-1850]), 'r', label = 'COBE-SST (CLM)')
ax.plot(np.arange(1850, 2022+1), cobej - np.mean(cobej[ybgnr-1850:yendr+1-1850]), '--r', label = 'COBE-SST (JMA)')
ax.plot(np.arange(1854, 2022+1), ersst - np.mean(ersst[ybgnr-1854:yendr+1-1854]), 'g', label = 'ERSSTv5')
ax.plot(np.arange(1850, 2022+1), had4m - np.mean(had4m[ybgnr-1850:yendr+1-1850]), 'b', label = 'HadSST4')
ax.fill_between(np.arange(1850, 2022+1), had4l - np.mean(had4l[ybgnr-1850:yendr+1-1850]), had4u - np.mean(had4u[ybgnr-1850:yendr+1-1850]), fc = 'b', alpha = 0.25)
ax.plot(np.arange(1870, 2022+1), hadis - np.mean(hadis[ybgnr-1870:yendr+1-1870]), 'c', label = 'HadISST1')
ax.set_xlim(1850, 2022)
ax.set_xticks(np.arange(1850, 2050, 50))
ax.set_ylim(-.9, .6)
ax.set_yticks(np.arange(-.9, .6+0.1, 0.3))
ax.legend()
fig.savefig(pngfile)

print('cobe-sst2 (CLM)', )
print(np.mean(cobec[ybgnr-1850:yendr+1-1850]), 'COBE-SST (CLM)')
print(np.mean(cobej[ybgnr-1850:yendr+1-1850]), 'COBE-SST (JMA)')
print(np.mean(ersst[ybgnr-1854:yendr+1-1854]), 'ERSSTv5')
print(np.mean(had4m[ybgnr-1850:yendr+1-1850]), 'HadSST4')
print(np.mean(hadis[ybgnr-1870:yendr+1-1870]), 'HadISST1')
