import os
import sys
import numpy as np
import calendar
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.cm as cm
import cmocean.cm as cmo
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.ticker as mticker
import matplotlib.path as mpath
sys.path.append("../SHARED_SCRIPT")    
import map_cartopy as mc
import seaborn as sns
sns.set_theme(style = 'whitegrid', font_scale = 1.)


def MultiPlot(models, scenario, nes, lon, lat, pcnem, cvnem, nesms, ybgn, yend, mbgn, mend, nrms = [], cnrm = '', fnadd = '', ncols = 4, hratio0 = 8, fontsize = 11, fontsizec = 11, xticks = [], yticks = [], vr = [], rt = 10, cem = False):


    nmdls = np.size(models)
    if cem:
        nmadd = 1
    else:
        nmadd = 0

    nrows = int((nmdls+nmadd+2-1)/ncols+1)
    nncols = ncols
    nnrows = nrows+1
    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    hratio = hratio0*np.ones(nnrows); hratio[-1] = 1
    gs_kw = dict(height_ratios = hratio) 
    wdt = 1/nncols

    figdir = 'fig/cmip6/EMS'+str(nmdls).zfill(2)+'/'+scenario+'/tos/EMS/'
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)

    plt.rcParams['font.size'] = fontsize   
    lntyp, cols = LineDefault(nmdls, linecolor = cm.viridis, cem = cem)

    for mon in range(mbgn, mend+1):
        # m = mon - 1
        m = mon - mbgn
        if mon == 0:
            monname = 'annmean'
        else:
            monname = str(mon).zfill(2)

        vr0 = vr.copy()
        for ne in range(nes):
            xticks, yticks, vr = FigRangeDefault(scenario, ne, ybgn, yend, xticks=xticks, yticks=yticks, vr=vr0, cnrm = cnrm)
            
            ordinal = (lambda n: "%d%s" % (n, "tsnrhtdd"[(n / 10 % 10 != 1) * (n % 10 < 4) * n % 10::4]))(ne+1)
            
            pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_tos'+fnadd+'_eof_'+ordinal+'_modes'+cnrm+'_'+yearc+'_'+monname+'.png'
            print(pngfile)
            # fig = plt.figure(figsize = (13, 7))
            fig = plt.figure(figsize = (11, 2*nrows))
            ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
            for nmdl in range(nmdls):
                # cformy = True
                if nesms[nmdl] < 1:
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].remove()
                    continue
                # cformy = True
                cformx = True
                if np.mod(nmdl, ncols) == 0:
                    cformy = True
                else:
                    cformy = False
                    # # if int(nmdl/ncols) == nrows-1:
                    # if int(nmdl/ncols) > nrows-3:
                    #     cformx = True
                    # else:
                #     cformx = False
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].add_feature(cfeature.LAND, color = 'w')
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].coastlines(lw=0.5)
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
                ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,ne], vr=vr, cmap = cmo.balance)
                ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
                
                # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
                # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
                # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
                # if np.size(nrms) == 0:
                if len(nrms) == 0:
                    ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl])
                else:
                    ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl]+' ('+'{:.2f}'.format(nrms[nmdl,m,ne])+')')
                    # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl]+'\n ('+'{:.2f}'.format(nrms[nmdl,m,ne])+')')                    
            cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
            cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
                
            # if nrows == 3:
            #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            # elif nrows == 4:
            #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])

            axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+(0.9-0.15*nrows)*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            
            # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])

            for nmdl in range(nmdls):
                if nesms[nmdl] > 0:
                    axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl])
            axadd.set_xlim(xticks[0], xticks[-1])
            axadd.set_ylim(yticks[0], yticks[-1]) 
            # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
            axadd.set_xticks(xticks) 
            axadd.set_yticks(yticks) 
            axadd.set_title('time series of PCs')
            if np.mod(nmdls, ncols)  > 1:
                axadd.legend(loc='lower left', bbox_to_anchor=(1.15, -0.3, 0.7, 1.4), ncol = 1, fontsize=fontsizec)
            else:
                axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)

        
            for nc in range(ncols):
                ax[-1,nc].remove()
                if nc > np.mod(nmdl,ncols):
                    ax[-2,nc].remove()

            # plt.tight_layout()
            plt.savefig(pngfile)    
            plt.close()


def MultiPlotTime(pngfile0, models, varga, ybgn, yend, mbgn, mend, varga0 = [], ncols = 4, hratio0 = 8, fontsize = 11, fontsizec = 11, xticks = [], yticks = [], fsizex0 = 13, fsizey0 = 2, cem = True, color = 'k', color0 = 'k', line0 = 'dashed'):

    nmdls = np.size(models)
    if cem:
        nmadd = 1
    else:
        nmadd = 0

    nrows = int((nmdls+nmadd+2-1)/ncols+1)
    print(nrows)
    nncols = ncols
    nnrows = nrows

    # figdir = 'fig/cmip6/EMS'+str(nmdls).zfill(2)+'/'+scenario+'/'+varname+'/EMS/'
    figdir = os.path.dirname(pngfile0)
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)

    yearc = str(ybgn) +'-'+ str(yend)

    plt.rcParams['font.size'] = fontsize   
    lntyp, cols = LineDefault(nmdls, linecolor = cm.viridis, cem = cem)

    for mon in range(mbgn, mend+1):
        # m = mon - 1
        m = mon - mbgn
        if mon == 0:
            monname = 'annmean'
        else:
            monname = str(mon).zfill(2)
        pngfile = pngfile0.replace('.', '_'+monname+'.')
        print(pngfile)
        fig = plt.figure(figsize = (fsizex0, fsizey0*nrows))
        ax = fig.subplots(nnrows, nncols).reshape(nnrows, nncols)    

        for nmdl in range(nmdls):
            # if np.size(models[nmdl]) == 1:
            #     model = models[nmdl]
            # else:
            #     model = models[nmdl][m]

            if np.size(np.shape(models)) == 1:
                model = models[nmdl]
            else:
                model = models[nmdl][m]

            if np.size(ybgn) == 1:
                ybgn0 = ybgn
            else:
                ybgn0 = ybgn[nmdl]

            if np.size(yend) == 1:
                yend0 = yend
            else:
                yend0 = yend[nmdl]

            if np.size(xticks[0]) == 1:
                xticks0 = xticks
            else:
                xticks0 = xticks[nmdl]

            if np.size(yticks[0]) == 1:
                yticks0 = yticks
            else:
                yticks0 = yticks[nmdl]
            

            ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(model)
            if np.size(varga0) > 0:
                ax[int(nmdl/ncols),np.mod(nmdl, ncols)].plot(np.arange(ybgn0,yend0+1), varga[nmdl][:,m], color = color, label = model)
                ax[int(nmdl/ncols),np.mod(nmdl, ncols)].plot(np.arange(ybgn0,yend0+1), varga0[nmdl][:,m], color = color0, linestyle = line0)
            else:
                ax[int(nmdl/ncols),np.mod(nmdl, ncols)].plot(np.arange(ybgn0,yend0+1), varga[nmdl][:,m], color = color)

            ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_xlim(xticks0[0], xticks0[-1])
            ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_ylim(yticks0[0], yticks0[-1]) 
            ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_xticks(xticks0) 
            ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_yticks(yticks0) 
            
        for nc in range(ncols):
            if nc > np.mod(nmdl,ncols):
                ax[-1,nc].remove()
                
        plt.tight_layout()
        plt.savefig(pngfile)    
        plt.close()

        
# def MultiPlot2DESSD(pngfile, models, nesem, lon, lat, pcnem, cvnem, ybgn, yend, nrms = [], cnrm = '', fnadd = '', ncols = 4, hratio0 = 8, fontsize = 10, fontsizec = 10, xmin = 1850, xmax = 2025, xticks = [], yticks = [], vr = [], rt = 10, cem = False, ctime = True, lonticks = np.linspace(0, 360, 3), latticks = np.linspace(-90, 90, 3), fsizex0 = 8, fsizey0 = 1.5):
def MultiPlot2DSD(pngfile, models, nesem, lon, lat, pcnem, cvnem, ybgn, yend, nrms = [], cnrm = '', fnadd = '', ncols = 4, hratio0 = 8, fontsize = 10, fontsizec = 10, xmin = 1850, xmax = 2025, xticks = [], yticks = [], vr = [], rt = 10, cem = False, ctime = True, lonticks = np.linspace(0, 360, 3), latticks = np.linspace(-90, 90, 3), fsizex0 = 8, fsizey0 = 1.5, dpi = None, unit = ''):    

    print(pngfile)
    nmdls = np.size(models)
    if cem:
        nmadd = 1
    else:
        nmadd = 0

    if ctime:
        nt = 1
    else:
        nt = 0
        
    model9 = ['ACCESS-CM2', 'CESM2', 'CNRM-CM6-1', 'CanESM5', 
              'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']

    mn = 'MMM'    
    model10 = np.r_[np.array(model9).astype(object), np.array([mn]).astype(object)]
    cols = {}    
    for nm in range(np.size(model10)):
        model = model10[nm]
        cols[model] = cm.viridis(nm/9)
        
    nrows = int((nmdls+nmadd+2-1)/ncols+1)
    nncols = ncols
    nnrows = 2*(nrows+1)
    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    # hratio = hratio0*np.ones(nnrows); hratio[-1] = 1
    hratio = hratio0*np.ones(nnrows); hratio[nrows] = 1; hratio[-1] = 1    
    gs_kw = dict(height_ratios = hratio) 
    wdt = 1/nncols

    nes = np.max(nesem)
    figdir = os.path.dirname(pngfile)
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)

    plt.rcParams['font.size'] = fontsize
    plt.rcParams["axes.titlesize"]  = plt.rcParams["font.size"]
    plt.rcParams["legend.fontsize"] = plt.rcParams["font.size"]
    plt.rcParams["axes.labelsize"]  = plt.rcParams["font.size"]
    plt.rcParams["xtick.labelsize"] = plt.rcParams["font.size"]
    plt.rcParams["ytick.labelsize"] = plt.rcParams["font.size"]    
    
    # lntyp, cols = LineDefault(nmdls, linecolor = cm.viridis, cem = cem)

    fig = plt.figure(figsize = (fsizex0, 2*fsizey0*nrows))
    ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)        
    for ne in range(nes):
        if np.size(np.shape(vr)) > 1:
            vr0 = vr[ne]
        else:
            vr0 = vr.copy()

        for nmdl in range(nmdls):
            if nesem[nmdl] < ne+1:
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].remove()
                continue
            # cformy = True
            cformx = True
            if np.mod(nmdl, ncols) == 0:
                cformy = True
            else:
                cformy = False

            nr = (nrows+1)*ne+int(nmdl/ncols)
            nc = np.mod(nmdl,ncols)
            ax[nr, nc].add_feature(cfeature.LAND, color = 'w')
            ax[nr, nc].coastlines(lw=0.5)
            ax[nr, nc] = mc.ax_setgrd(ax[nr,nc], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
            ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[nr,nc], lon, lat, cvnem[nmdl][ne], vr=vr0, cmap = cmo.balance)
            ax[nr,nc] = ax0
                
            if len(nrms) == 0:
                ax[nr,nc].set_title('('+chr(ord('a')+ne*(nmdls+nt)+nmdl)+') ' + models[nmdl])
            else:
                # ax[nr,nc].set_title('('+chr(ord('a')+ne*(nmdls+nt)+nmdl)+') ' + models[nmdl]+' ('+'{:.2f}'.format(nrms[nmdl][ne])+')')
                if np.abs(nrms[nmdl][ne]) >= 1.e1:
                    ax[nr,nc].set_title('('+chr(ord('a')+ne*(nmdls+nt)+nmdl)+')' + models[nmdl]+' ('+'{:.0f}'.format(nrms[nmdl][ne])+unit+')')
                elif np.abs(nrms[nmdl][ne]) >= 1.e0:
                    ax[nr,nc].set_title('('+chr(ord('a')+ne*(nmdls+nt)+nmdl)+')' + models[nmdl]+' ('+'{:.1f}'.format(nrms[nmdl][ne])+unit+')') 
                # elif np.abs(nrms[nmdl][ne]) >= 1.e-1:
                elif np.abs(np.round(nrms[nmdl][ne],2)) >= 1.e-1:                          
                    ax[nr,nc].set_title('('+chr(ord('a')+ne*(nmdls+nt)+nmdl)+')' + models[nmdl]+' ('+'{:.2f}'.format(nrms[nmdl][ne])+unit+')')
                # elif np.abs(nrms[nmdl][ne]) >= 1.e-2:
                elif np.abs(np.round(nrms[nmdl][ne],3)) >= 1.e-2:                    
                    ax[nr,nc].set_title('('+chr(ord('a')+ne*(nmdls+nt)+nmdl)+')' + models[nmdl]+' ('+'{:.3f}'.format(nrms[nmdl][ne])+unit+')')
                elif np.abs(nrms[nmdl][ne]) >= 1.e-3:
                    ax[nr,nc].set_title('('+chr(ord('a')+ne*(nmdls+nt)+nmdl)+')' + models[nmdl]+' ('+'{:.4f}'.format(nrms[nmdl][ne])+unit+')')
                else:
                    ax[nr,nc].set_title('('+chr(ord('a')+ne*(nmdls+nt)+nmdl)+')' + models[nmdl]+' ('+'{:.5f}'.format(nrms[nmdl][ne])+unit+')')
                    
        # print(0.5*(ne+1)*(0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1)))
        # cax = fig.add_axes([0.05+0.1*wdt, 0.5*(1-ne)+(0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1)), 0.9*(ncols-0.2)*wdt, 0.5*0.9*0.3*hratio[-1]/np.sum(hratio)])
        if nrows == 3:
            # y0 = 0.5*(1-ne)+(0.9*(1-(np.sum(hratio[:nrows])+0.9*hratio[-1])/np.sum(hratio[:nrows+1])+0.04))
            # dy = 0.5*0.9*0.3*hratio[-1]/np.sum(hratio)
            y0 = 0.5*(1-ne) + 0.04
            dy = 0.01*3/nrows
        else:
            y0 = 0.5*(1-ne) + 0.045
            dy = 0.01*3/nrows
            
        cax = fig.add_axes([0.05+0.1*wdt, y0, 0.9*(ncols-0.2)*wdt, dy])        
        cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)

        if nrows == 3:
            # y0 = 0.5*(1-ne)+(0.9*(1-(np.sum(hratio[:nrows-1])+(0.9-0.15*nrows)*hratio[nrows-1])/np.sum(hratio[:nrows+1])))
            # dy = 0.5*0.9*0.55*hratio[-2]/np.sum(hratio)
            y0 = 0.5*(1-ne) + 0.082
            dy = 0.27*hratio[-2]/np.sum(hratio[:nrows+1])            
        else:
            y0 = 0.5*(1-ne) + 0.11
            dy = 0.285*hratio[-2]/np.sum(hratio[:nrows+1])  
        # dx = 0.9*0.7*wdt
        dx = 0.8*wdt        
        if ctime:
            axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), y0, dx, dy])            

            for nmdl in range(nmdls):
                # if nesms[nmdl] > 0:
                if nesem[nmdl] > ne:
                    # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl][ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl][:2])
                    axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl][ne], color = cols[models[nmdl]], label = models[nmdl][:2])                    
            # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl])
            # axadd.set_xlim(xticks[0], xticks[-1])
            axadd.set_xlim(xmin, xmax)            
            axadd.set_ylim(yticks[0], yticks[-1]) 
            # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
            axadd.set_xticks(xticks) 
            axadd.set_yticks(yticks) 
            axadd.set_title('('+chr(ord('a')+(ne+1)*(nmdls+nt)-1)+') ' + 'time series of PCs')
            if np.mod(nmdls, ncols)  > 1:
                axadd.legend(loc='lower left', bbox_to_anchor=(1.15, -0.3, 0.7, 1.4), ncol = 1, fontsize=fontsizec, labelspacing = 0.25)
            else:
                # axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
                axadd.legend(loc='lower left', bbox_to_anchor=(1.15, -0.3, 0.9, 1), ncol = 2, fontsize=fontsizec, labelspacing = 0.25)                
        
        for nc in range(ncols):
            ax[(ne+1)*(nrows+1)-1,nc].remove()
            if nc > np.mod(nmdl,ncols):
                ax[(ne+1)*(nrows+1)-2,nc].remove()

    plt.tight_layout()
    # plt.savefig(pngfile)
    if dpi is None:
        plt.savefig(pngfile)
    else:
        plt.savefig(pngfile, dpi = dpi)    
    plt.close()
        

def MultiPlot2D(pngfile0, models, nesem, lon, lat, pcnem, cvnem, ybgn, yend, mbgn, mend, nrms = [], cnrm = '', fnadd = '', ncols = 4, hratio0 = 8, fontsize = 11, fontsizec = 11, xticks = [], yticks = [], vr = [], rt = 10, cem = False, ctime = True, lonticks = np.linspace(0, 360, 3), latticks = np.linspace(-90, 90, 3), fsizex0 = 13, fsizey0 = 2.5, monnames = ['']):

    nmdls = np.size(models)
    if cem:
        nmadd = 1
    else:
        nmadd = 0

    nrows = int((nmdls+nmadd+2-1)/ncols+1)
    nncols = ncols
    nnrows = nrows+1
    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    hratio = hratio0*np.ones(nnrows); hratio[-1] = 1
    gs_kw = dict(height_ratios = hratio) 
    wdt = 1/nncols

    nes = np.max(nesem)
    # figdir = 'fig/cmip6/EMS'+str(nmdls).zfill(2)+'/'+scenario+'/'+varname+'/EMS/'
    figdir = os.path.dirname(pngfile0)
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)

    yearc = str(ybgn) +'-'+ str(yend)

    plt.rcParams['font.size'] = fontsize   
    lntyp, cols = LineDefault(nmdls, linecolor = cm.viridis, cem = cem)

    for mon in range(mbgn, mend+1):
        # m = mon - 1
        m = mon - mbgn
        # if mon == 0:
        #     monname = 'annmean'
        # else:
        #     monname = str(mon).zfill(2)

        for ne in range(nes):
            if np.size(np.shape(vr)) > 1:
                vr0 = vr[ne]
            else:
                vr0 = vr.copy()

            # xticks, yticks, vr = FigRangeDefault(scenario, ne, ybgn, yend, xticks=xticks, yticks=yticks, vr=vr0, cnrm = cnrm)
            
            ordinal = (lambda n: "%d%s" % (n, "tsnrhtdd"[(n / 10 % 10 != 1) * (n % 10 < 4) * n % 10::4]))(ne+1)
            
            # pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_'+fnadd+'_eof_'+ordinal+'_modes'+cnrm+'_'+yearc+'_'+monname+'.png'
            
            pngfile = pngfile0.replace('_eofs', '_eof_'+ordinal+'_mode')
            if mbgn > 0:
                pngfile = pngfile0.replace('_eofs', '_eof_'+ordinal+'_mode').replace(os.path.splitext(pngfile)[-1], '_'+monnames[m]+os.path.splitext(pngfile)[-1])
                
            print(pngfile)
            # fig = plt.figure(figsize = (13, 7))
            fig = plt.figure(figsize = (fsizex0, fsizey0*nrows))
            ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
            # ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = '3d'), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
            for nmdl in range(nmdls):
                if nesem[nmdl] < ne+1:
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].remove()
                    continue
                # cformy = True
                cformx = True
                if np.mod(nmdl, ncols) == 0:
                    cformy = True
                else:
                    cformy = False
                    # # if int(nmdl/ncols) == nrows-1:
                    # if int(nmdl/ncols) > nrows-3:
                    #     cformx = True
                    # else:
                #     cformx = False
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].add_feature(cfeature.LAND, color = 'w')
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].coastlines(lw=0.5)
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
                ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl][m,ne], vr=vr0, cmap = cmo.balance)
                ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
                
                # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
                # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
                # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
                # if np.size(nrms) == 0:
                if len(nrms) == 0:
                    ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl])
                else:
                    ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl]+' ('+'{:.2f}'.format(nrms[nmdl][m,ne])+')')
            cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
            cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)

            if ctime:
                axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+(0.9-0.15*nrows)*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            
                # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])

                for nmdl in range(nmdls):
                    # if nesms[nmdl] > 0:
                    if nesem[nmdl] > ne:
                        axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl][m,ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl])
                # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl])
                axadd.set_xlim(xticks[0], xticks[-1])
                axadd.set_ylim(yticks[0], yticks[-1]) 
                # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
                axadd.set_xticks(xticks) 
                axadd.set_yticks(yticks) 
                axadd.set_title('time series of PCs')
                if np.mod(nmdls, ncols)  > 1:
                    axadd.legend(loc='lower left', bbox_to_anchor=(1.15, -0.3, 0.7, 1.4), ncol = 1, fontsize=fontsizec)
                else:
                    axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)

        
            for nc in range(ncols):
                ax[-1,nc].remove()
                if nc > np.mod(nmdl,ncols):
                    ax[-2,nc].remove()

            # plt.tight_layout()
            plt.savefig(pngfile)    
            plt.close()


            

def MultiPlot2DClim(pngfile, models, lon, lat, varM, nrms = [], ncols = 4, hratio0 = 8, fontsize = 11, fontsizec = 11, vr = [], rt = 10, lonticks = np.linspace(0, 360, 3), latticks = np.linspace(-90, 90, 3), fsizex0 = 13, fsizey0 = 2.5, cmap = cmo.balance):

    nmdls = np.size(models)

    nrows = int((nmdls+1)/ncols+1)
    nncols = ncols
    nnrows = nrows+1
    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    hratio = hratio0*np.ones(nnrows); hratio[-1] = 1
    gs_kw = dict(height_ratios = hratio) 
    wdt = 1/nncols

    figdir = os.path.dirname(pngfile)
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)

    plt.rcParams['font.size'] = fontsize   
    print(pngfile)
    # fig = plt.figure(figsize = (13, 7))
    fig = plt.figure(figsize = (fsizex0, fsizey0*nrows))
    ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
    for nmdl in range(nmdls):
        # if nesem[nmdl] < ne+1:
        #     ax[int(nmdl/ncols), np.mod(nmdl,ncols)].remove()
        #     continue
        # cformy = True
        cformx = True
        if np.mod(nmdl, ncols) == 0:
            cformy = True
        else:
            cformy = False
            # # if int(nmdl/ncols) == nrows-1:
            # if int(nmdl/ncols) > nrows-3:
            #     cformx = True
            # else:
            #     cformx = False
        ax[int(nmdl/ncols), np.mod(nmdl,ncols)].add_feature(cfeature.LAND, color = 'w')
        ax[int(nmdl/ncols), np.mod(nmdl,ncols)].coastlines(lw=0.5)
        ax[int(nmdl/ncols), np.mod(nmdl,ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
        ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, varM[nmdl], vr=vr, cmap = cmap)
        ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
                
        if len(nrms) == 0:
            ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl])
        else:
            ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl]+' ('+'{:.2f}'.format(nrms[nmdl][m,ne])+')')
    cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
    cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)

    for nc in range(ncols):
        ax[-1,nc].remove()
        if nc >= np.mod(nmdls,ncols):
            ax[-2,nc].remove()
    
    # plt.tight_layout()
    plt.savefig(pngfile)    
    plt.close()


def MultiPlot3D(pngfile0, models, nesem, lon, lat, depth, pcnem, cvnem, ybgn, yend, mbgn, mend, nrms = [], cnrm = '', fnadd = '', ncols = 4, hratio0 = 8, fontsize = 11, fontsizec = 11, xticks = [], yticks = [], zticks = [], vr = [], rt = 10, cem = False, ctime = False, lonticks = np.linspace(0, 360, 3), latticks = np.linspace(-90, 90, 3), fsizex0 = 13, fsizey0 = 3.5, elev=20, azim=-70, extend = 'both', monnames = [], cformx = True, cformy = True, cformz = True, cabbr = False, nabbr = 2):

    nmdls = np.size(models)
    if cem:
        nmadd = 1
    else:
        nmadd = 0
    if ctime:
        nmadd += 2        
        
    km = np.size(depth)

    nrows = int((nmdls+nmadd-1)/ncols+1)
    nncols = ncols
    nnrows = nrows+1
    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    hratio = hratio0*np.ones(nnrows); hratio[-1] = 1
    gs_kw = dict(height_ratios = hratio) 
    wdt = 1/nncols

    nes = np.max(nesem)
    # figdir = 'fig/cmip6/EMS'+str(nmdls).zfill(2)+'/'+scenario+'/'+varname+'/EMS/'
    figdir = os.path.dirname(pngfile0)
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)

    yearc = str(ybgn) +'-'+ str(yend)

    plt.rcParams['font.size'] = fontsize
    plt.rcParams['font.family'] = 'sans-serif'    
    plt.rcParams['font.sans-serif'] = ['Arial']  
    lntyp, cols = LineDefault(nmdls, linecolor = cm.viridis, cem = cem)

    for mon in range(mbgn, mend+1):
        # m = mon - 1
        m = mon - mbgn
        # if mon == 0:
        #     monname = 'annmean'
        # else:
        #     monname = str(mon).zfill(2)

        for ne in range(nes):
            if np.size(np.shape(vr)) > 1:
                vr0 = vr[ne]
            else:
                vr0 = vr.copy()

            # xticks, yticks, vr = FigRangeDefault(scenario, ne, ybgn, yend, xticks=xticks, yticks=yticks, vr=vr0, cnrm = cnrm)
            
            ordinal = (lambda n: "%d%s" % (n, "tsnrhtdd"[(n / 10 % 10 != 1) * (n % 10 < 4) * n % 10::4]))(ne+1)
            
            # pngfile = figdir+'EMS'+str(nmdls).zfill(2)+'_'+fnadd+'_eof_'+ordinal+'_modes'+cnrm+'_'+yearc+'_'+monname+'.png'
            pngfile = pngfile0.replace('_eofs', '_eof_'+ordinal+'_mode')
            if mbgn > 0:
                pngfile = pngfile0.replace('_eofs', '_eof_'+ordinal+'_mode').replace(os.path.splitext(pngfile)[-1], '_'+monnames[m+mbgn-1]+os.path.splitext(pngfile)[-1])
            print(pngfile)
            # fig = plt.figure(figsize = (13, 7))
            fig = plt.figure(figsize = (fsizex0, fsizey0*nrows))
            # ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
            ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = '3d'), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
            for nmdl in range(nmdls):
                # cformy = True
                # if nesms[nmdl] < 1:                
                if nesem[nmdl] < ne+1:
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].remove()
                    continue
                # cformy = True
                # cformx = True
                # if np.mod(nmdl, ncols) == 0:
                #     cformy = True
                # else:
                #     cformy = False
                # cformx = False
                # cformy = False
                    # # if int(nmdl/ncols) == nrows-1:
                    # if int(nmdl/ncols) > nrows-3:
                    #     cformx = True
                    # else:
                #     cformx = False
                
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].view_init(elev=elev, azim=azim)
                # ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_xlim(lonticks[0], lonticks[-1])
                # ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_xticks(lonticks)
                # ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_ylim(latticks[0], latticks[-1])
                # ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_yticks(latticks)
                # ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_zlim(zticks[0], zticks[-1])  
                # ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_zticks(zticks)
                # if cformx == False:
                #     ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_xticklabels(np.tile([' '], np.size(lonticks)))
                # if cformy == False:
                #     ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_yticklabels(np.tile([' '], np.size(latticks)))
                # if cformz == False:
                #     ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_zticklabels(np.tile([' '], np.size(zticks)))                    

                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_xlim(lonticks[0], lonticks[-1])
                if cformx:                    
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_xticks(lonticks)
                else:
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_xticks(lonticks, labels = np.tile([' '], np.size(lonticks)), fontsize = 0)            
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_ylim(latticks[0], latticks[-1])
                if cformy:                                    
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_yticks(latticks)
                else:
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_yticks(latticks, labels = np.tile([' '], np.size(lonticks)), fontsize = 0)
                ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_zlim(zticks[0], zticks[-1])
                if cformz:                                    
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_zticks(zticks)
                else:
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].set_zticks(zticks, labels = np.tile([' '], np.size(lonticks)), fontsize = 0)
                
                for k in range(km):
                    ax[int(nmdl/ncols), np.mod(nmdl,ncols)].contourf(lon, lat, np.zeros_like(cvnem[nmdl][m,ne,k].data), [-1.5, -0.5, 0.5, 1.5], cmap = cm.bwr, zdir = 'z', offset = depth[k])
                    image0 = ax[int(nmdl/ncols), np.mod(nmdl,ncols)].contourf(lon, lat, np.minimum(np.maximum(cvnem[nmdl][m,ne,k], vr0[0]), vr0[1]), np.linspace(vr0[0], vr0[1], (vr0[2]-1)*rt+1), cmap = cmo.balance, zdir = 'z', offset = depth[k], extend = extend)

                # map0 = 
                # axadd = fig.add_axes([])
                # ax[int(nmdl/ncols), np.mod(nmdl,ncols)].add_feature(cfeature.LAND, color = 'w')
                # ax[int(nmdl/ncols), np.mod(nmdl,ncols)].coastlines(lw=0.5)
                # ax[int(nmdl/ncols), np.mod(nmdl,ncols)] = mc.ax_setgrd(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], cformx = cformx, cformy = cformy, lw_ax=0.25, lon_interval=90)
                # ax0, image0, vtick0, vticklabel0 = mc.imcf(ax[int(nmdl/ncols),np.mod(nmdl, ncols)], lon, lat, cvnem[nmdl,m,ne], vr=vr, cmap = cmo.balance)
                # ax[int(nmdl/ncols),np.mod(nmdl, ncols)] = ax0
                
                # ax[int(ne/ncols),np.mod(ne,ncols)].set_position([0.05+0.9*(np.mod(nmdl,ncols)/nncols+0.1*wdt), 0.9*(1-(np.sum(hratio[:int(nmdl/ncols)])+0.9*hratio[int(nmdl/ncols)])/np.sum(hratio)), 0.9*0.8*wdt, 0.9*0.8*hratio[int(nmdl/ncols)]/np.sum(hratio)])
                # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +' mem)')
                # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(modelfs[nmdl]+' ('+str(nesms[nmdl]) +')')
                nlen = len(models[nmdl])                
                if cabbr:
                    nlen = np.minimum(nabbr, nlen).astype(int)

                if len(nrms) == 0:
                    ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl][:nlen], fontsize = fontsize)
                else:
                    # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl][:nlen]+' ('+'{:.2f}'.format(nrms[nmdl][m,ne])+')', fontsize = fontsize)
                    # ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl][:nlen]+'\n ('+'{:.2f}'.format(nrms[nmdl][m,ne])+')', fontsize = fontsize, va = 'bottom')
                    ax[int(nmdl/ncols),np.mod(nmdl, ncols)].set_title(models[nmdl][:nlen]+'\n ('+'{:.2f}'.format(nrms[nmdl][m,ne])+')', fontsize = fontsize, va = 'center')                                        
            cax = fig.add_axes([0.05+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1])+0.9*hratio[-1])/np.sum(hratio)+0.1), 0.9*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1]/np.sum(hratio)])
            # cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
            vticks = np.linspace(vr0[0], vr0[1], vr0[2])
            cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vticks)
                
            # if nrows == 3:
            #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            # elif nrows == 4:
            #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            if ctime:
                axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+(0.9-0.15*nrows)*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            
                # axadd = fig.add_axes([0.05+0.9*(np.mod(nmdls+nmadd,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])

                for nmdl in range(nmdls):
                    # if nesms[nmdl] > 0:
                    if nesem[nmdl] > ne:
                        axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl][m,ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl])
                # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl])
                axadd.set_xlim(xticks[0], xticks[-1])
                axadd.set_ylim(yticks[0], yticks[-1]) 
                # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
                axadd.set_xticks(xticks) 
                axadd.set_yticks(yticks) 
                axadd.set_title('time series of PCs')
                if np.mod(nmdls, ncols)  > 1:
                    axadd.legend(loc='lower left', bbox_to_anchor=(1.15, -0.3, 0.7, 1.4), ncol = 1, fontsize=fontsizec)
                else:
                    axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)

        
            for nc in range(ncols):
                ax[-1,nc].remove()
                if nc > np.mod(nmdl,ncols):
                    ax[-2,nc].remove()

            # plt.tight_layout()
            plt.savefig(pngfile)    
            plt.close()


def MultiPlot3Ds(pngfile0, models, nesem, lon, lat, depth, pcnem, cvnems, ybgn, yend, mbgn, mend, nrms = [], cnrm = '', fnadd = '', ncols = 3, hratio0 = 8, fontsize = 10, fontsizec = 10, xticks = [], yticks = [], zticks = [], vr = [], rt = 10, cem = False, ctime = True, lonticks = np.linspace(0, 360, 3), latticks = np.linspace(-90, 90, 3), fsizex0 = 8.26772, fsizey0 = 1.5, elev=20, azim=-70, extend = 'both', monnames = [], cformx = True, cformy = True, cformz = True, cabbr = False, nabbr = 2, nes0 = 2, cedge = False, dyf = 0.4, dyc = .8, dyl = 0.05, fsizeyt0 = 1.):
    
    nmdls = np.size(models)
    nmadd = 0    
    if ctime:
        nmadd += 2        
        
    km = np.size(depth)

    nrows = int((nmdls-1)/ncols+1)
    nncols = nes0*ncols
    nnrows = 2*nrows+1+nmadd
    projection = mc.projection_type_ctp('PlateCarree', 180, 0)
    hratio = hratio0*np.ones(nnrows); hratio[-1-nmadd] = 1
    gs_kw = dict(height_ratios = hratio) 
    wdt = 1/nncols

    nes = np.max(nesem)
    figdir = os.path.dirname(pngfile0)
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)


    plt.rcParams['font.size'] = fontsize
    # plt.rcParams['font.family'] = 'sans-serif'    
    # plt.rcParams['font.sans-serif'] = ['Arial']
    plt.rcParams['font.family'] = 'ArialCE'    
    lntyp, cols = LineDefault(nmdls, linecolor = cm.viridis, cem = cem)

    for mon in range(mbgn, mend+1):
        # m = mon - 1
        m = mon - mbgn
        # if mon == 0:
        #     monname = 'annmean'
        # else:
        #     monname = str(mon).zfill(2)

        pngfile = pngfile0        
        if mbgn > 0:
            pngfile = pngfile0.replace(os.path.splitext(pngfile)[-1], '_'+monnames[m+mbgn-1]+os.path.splitext(pngfile)[-1])
            print(pngfile)

        # xticks, yticks, vr = FigRangeDefault(scenario, ne, ybgn, yend, xticks=xticks, yticks=yticks, vr=vr0, cnrm = cnrm)            
        # fig = plt.figure(figsize = (13, 7))
        # fig = plt.figure(figsize = (fsizex0, fsizey0*(nrows*nes0+nmadd)))
        fsizex = fsizex0
        fsizey = (fsizey0*(nrows*nes0)+3*dyf+dyc+nmadd/2*(fsizeyt0+dyl*(int((nmdls-1)/3)+1)))/0.9
        fig = plt.figure(figsize = (fsizex, fsizey))
        # ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = projection), gridspec_kw=gs_kw).reshape(nnrows, nncols)    
        # ax = fig.subplots(nnrows, nncols, subplot_kw = dict(projection = '3d'), gridspec_kw=gs_kw).reshape(nnrows, nncols)

        for ne in range(nes):
            if np.size(np.shape(vr)) > 1:
                vr0 = vr[ne]
            else:
                vr0 = vr.copy()

            for nv in range(2):                
                for nmdl in range(nmdls):
                    nx = ne*ncols + np.mod(nmdl,ncols)                    
                    ny = nv*nrows + int(nmdl/ncols)
                    # if nesem[nmdl] < ne+1:
                    #     ax[ny, nx].remove()
                    #     continue
                    
                    
                    # axadd = fig.add_axes([0.05+caxl.x0, caxv.y0, 0.8*(caxr.x1-caxl.x0), caxv.y1-caxv.y0])
                    # axtmp = ax[ny,nx]
                    x0 = 0.05+0.9*nx*wdt
                    y0 = 0.95-0.9*((nv+1)*dyf+(ny+1)*fsizey0)/fsizey
                    dx0 = 0.9*wdt
                    dy0 = fsizey0/fsizey
                    axtmp = fig.add_axes([x0, y0, dx0, dy0], projection = '3d')          
                    axtmp.view_init(elev=elev, azim=azim)                    
                    axtmp.set_xlim(lonticks[0], lonticks[-1])
                    if cformx:                    
                        axtmp.set_xticks(lonticks, labelsize = fontsize)
                    else:
                        axtmp.set_xticks(lonticks, labels = np.tile([' '], np.size(lonticks)), fontsize = 0)            
                    axtmp.set_ylim(latticks[0], latticks[-1])
                    if cformy:                                    
                        axtmp.set_yticks(latticks, labelsize = fontsize)
                    else:
                        axtmp.set_yticks(latticks, labels = np.tile([' '], np.size(lonticks)), fontsize = 0)
                    axtmp.set_zlim(zticks[0], zticks[-1])
                    if cformz:                                    
                        axtmp.set_zticks(zticks, labelsize = fontsize)
                    else:
                        axtmp.set_zticks(zticks, labels = np.tile([' '], np.size(lonticks)), fontsize = 0)
                
                    for k in range(km):
                        axtmp.contourf(lon, lat, np.zeros_like(cvnems[nv][nmdl][m,ne,k].data), [-1.5, -0.5, 0.5, 1.5], cmap = cm.bwr, zdir = 'z', offset = depth[k])
                        image0 = axtmp.contourf(lon, lat, np.minimum(np.maximum(cvnems[nv][nmdl][m,ne,k], vr0[0]), vr0[1]), np.linspace(vr0[0], vr0[1], (vr0[2]-1)*rt+1), cmap = cmo.balance, zdir = 'z', offset = depth[k], extend = extend)

                    # ax[ny,nx].view_init(elev=elev, azim=azim)                    
                    # ax[ny,nx].set_xlim(lonticks[0], lonticks[-1])
                    # if cformx:                    
                    #     ax[ny,nx].set_xticks(lonticks, labelsize = fontsize)
                    # else:
                    #     ax[ny,nx].set_xticks(lonticks, labels = np.tile([' '], np.size(lonticks)), fontsize = 0)            
                    # ax[ny,nx].set_ylim(latticks[0], latticks[-1])
                    # if cformy:                                    
                    #     ax[ny,nx].set_yticks(latticks, labelsize = fontsize)
                    # else:
                    #     ax[ny,nx].set_yticks(latticks, labels = np.tile([' '], np.size(lonticks)), fontsize = 0)
                    # ax[ny,nx].set_zlim(zticks[0], zticks[-1])
                    # if cformz:                                    
                    #     ax[ny,nx].set_zticks(zticks, labelsize = fontsize)
                    # else:
                    #     ax[ny,nx].set_zticks(zticks, labels = np.tile([' '], np.size(lonticks)), fontsize = 0)
                
                    # for k in range(km):
                    #     ax[ny,nx].contourf(lon, lat, np.zeros_like(cvnems[nv][nmdl][m,ne,k].data), [-1.5, -0.5, 0.5, 1.5], cmap = cm.bwr, zdir = 'z', offset = depth[k])
                    #     image0 = ax[ny,nx].contourf(lon, lat, np.minimum(np.maximum(cvnems[nv][nmdl][m,ne,k], vr0[0]), vr0[1]), np.linspace(vr0[0], vr0[1], (vr0[2]-1)*rt+1), cmap = cmo.balance, zdir = 'z', offset = depth[k], extend = extend)

                        
                    nlen = len(models[nmdl])                
                    if cabbr:
                        nlen = np.minimum(nabbr, nlen).astype(int)

                    if len(nrms) == 0:
                        axtmp.set_title(models[nmdl][:nlen], fontsize = fontsize)
                    else:
                        # axtmp.set_title(models[nmdl][:nlen]+' ('+'{:.2f}'.format(nrms[nmdl][m,ne])+')', fontsize = fontsize)
                        # axtmp.set_title(models[nmdl][:nlen]+'\n ('+'{:.2f}'.format(nrms[nmdl][m,ne])+')', fontsize = fontsize, va = 'bottom')
                        axtmp.set_title(models[nmdl][:nlen]+'\n ('+'{:.3f}'.format(nrms[nv][nmdl][m][ne])+')', fontsize = fontsize, va = 'center')

                    # if len(nrms) == 0:
                    #     ax[ny,nx].set_title(models[nmdl][:nlen], fontsize = fontsize)
                    # else:
                    #     # ax[ny,nx].set_title(models[nmdl][:nlen]+' ('+'{:.2f}'.format(nrms[nmdl][m,ne])+')', fontsize = fontsize)
                    #     # ax[ny,nx].set_title(models[nmdl][:nlen]+'\n ('+'{:.2f}'.format(nrms[nmdl][m,ne])+')', fontsize = fontsize, va = 'bottom')
                    #     ax[ny,nx].set_title(models[nmdl][:nlen]+'\n ('+'{:.2f}'.format(nrms[nv][nmdl][m][ne])+')', fontsize = fontsize, va = 'center')          


                    x0 = 0.05+0.9*nx*wdt
                    y0 = 0.95-0.9*((nv+1)*dyf+(ny+1)*fsizey0)/fsizey
                    dx0 = 0.9*wdt
                    dy0 = fsizey0/fsizey
                    
            # cax = fig.add_axes([0.4*ne+0.1+0.1*wdt, 0.9*(1-(np.sum(hratio[:-1-nmadd])+0.9*hratio[-1-nmadd])/np.sum(hratio)+0.1), 0.8*(ncols-0.2)*wdt, 0.9*0.3*hratio[-1-nmadd]/(np.sum(hratio[:-1-nmadd])+hratio[-1+nmadd])]) 
            # x0 = 0.05+0.45*ne
            x0 = 0.1+0.45*ne            
            y0 = 0.95-0.9*((2*dyf+2*nrows*fsizey0)+0.15*dyc)/fsizey
            # dx0 = 0.9*ncols*wdt
            dx0 = 0.7*ncols*wdt            
            dy0 = 0.05*dyc/fsizey
            cax = fig.add_axes([x0, y0, dx0, dy0])                    
           
            # cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vtick0)
            vticks = np.linspace(vr0[0], vr0[1], vr0[2])
            cbar = plt.colorbar(image0, cax = cax, orientation = 'horizontal', ticks = vticks)                
            # if nrows == 3:
            #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.45*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            # elif nrows == 4:
            #     axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+0.3*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
            if ctime:
                # axadd = fig.add_axes([0.075+0.9*(np.mod(nmdls,ncols)/nncols+0.15*wdt), 0.9*(1-(np.sum(hratio[:-2])+(0.9-0.15*nrows)*hratio[-2])/np.sum(hratio)), 0.9*0.7*wdt, 0.9*0.55*hratio[-2]/np.sum(hratio)])
                # caxl = ax[-2,ne*ncols].get_position()
                # caxr = ax[-2,(ne+1)*ncols-1].get_position()
                # caxv = ax[-2,0].get_position()
                # axadd = fig.add_axes([0.05+caxl.x0, caxv.y0, 0.8*(caxr.x1-caxl.x0), caxv.y1-caxv.y0])
                x0 = 0.1+0.45*ne
                y0 = 0.95-0.9*(3*dyf+(2*nrows)*fsizey0+fsizeyt0+dyc)/fsizey
                dx0 = 0.7*ncols*wdt
                dy0 = fsizeyt0/fsizey
                axadd = fig.add_axes([x0, y0, dx0, dy0])                    
                for nmdl in range(nmdls):
                    # if nesms[nmdl] > 0:
                    if nesem[nmdl] > ne:
                        axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl][m,ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl])
                # axadd.plot(np.arange(ybgn,yend+1), pcnem[nmdl,m,ne], color = cols[nmdl], linestyle = lntyp[nmdl], label = models[nmdl])
                axadd.set_xlim(xticks[0], xticks[-1])
                axadd.set_ylim(yticks[0], yticks[-1]) 
                # axadd.set_xticks(np.linspace(xmin,xmax,xint)) 
                axadd.set_xticks(xticks) 
                axadd.set_yticks(yticks) 
                axadd.set_title('time series of PCs')
                # if np.mod(nmdls, ncols)  > 1:
                #     axadd.legend(loc='lower left', bbox_to_anchor=(1.15, -0.3, 0.7, 1.4), ncol = 1, fontsize=fontsizec)
                # else:
                #     axadd.legend(loc='lower left', bbox_to_anchor=(1.05, -0.1, 0.9, 1), ncol = 2, fontsize=fontsizec)
        if ctime:
            axadd.legend(loc='upper left', bbox_to_anchor=(-0.85, -.3), ncol = 3, fontsize=fontsize) 

        # for ne in range(nes):
        #     for nc in range(ncols):
        #         ax[-1-nmadd,ne*ncols+nc].remove()
        #         if ctime:
        #             ax[-2,ne*ncols+nc].remove()
        #             ax[-1,ne*ncols+nc].remove()                                        
        #         if nc > np.mod(nmdl,ncols):
        #             ax[-2,ne*ncols+nc].remove()

        # plt.tight_layout()
        plt.savefig(pngfile)    
        plt.close()
            

def FigRangeDefault(scenario, ne, ybgn, yend, xticks = [], yticks = [], vr = [], cnrm = ''):

    xmin = ybgn - np.mod(ybgn,5); xmax = yend - np.mod(yend,-5); xint = 6
    if xmin==1850:
        if xmax==2015:
            xint = 4
        elif xmax == 2030:
            xint = 4
    elif xmin==1855:
        if xmax==2010:
            xmin = 1850; xmax = 2015; xint = 4
        elif xmax==2030:
            xmin = 1850; xmax = 2030; xint = 4
    elif xmin == 1995:
        if xmax == 2095:
            xint = 5
            xmax = 2100; xint = 4
        else:
            xint = 6
        # xint = 3            
    elif xmin == 2015:
        if xmax == 2100:
            xmin = 2010; xint = 4
    elif xmin == 2020:
        if xmax == 2095:
            xmax = 2100; xint = 5

    if cnrm == '_normga':
        if ne == 0:
            vr0 = [-2, 2, 5]
        else:
            vr0 = [-4.e1, 4.e1, 5]
        if scenario == 'historical':
            ymin = -.4; ymax = .8; yint = 4
        elif scenario == 'ssp126':
            ymin = -1.; ymax = 1.; yint = 5
        elif scenario == 'ssp245':
            ymin = -1.2; ymax = 1.2; yint = 5
        elif scenario == 'ssp585':            
            ymin = -2.6; ymax = 2.6; ygint = 5
    elif cnrm == '_normeig':        
        if ne == 0:
            vr0 = [-2, 2, 5]
        else:
            vr0 = [-4, 4, 5]
        ymin = -3; ymax = -ymin; yint = 7
    else:
        ymin = -3; ymax = -ymin; yint = 7
        if scenario == 'historical':
            vr0 = [-.4, .4, 5]
        elif scenario == 'ssp126':
            vr0 = [-.6, .6, 5]
        elif scenario == 'ssp245':
            vr0 = [-.9, .9, 7]
        elif scenario == 'ssp585':
            vr0 = [-1.8, 1.8, 7]

    if np.size(xticks) == 0:
        xticks = np.linspace(xmin, xmax, xint)
    if np.size(yticks) == 0:
        yticks = np.linspace(ymin, ymax, yint)
    if np.size(vr) == 0:
        vr = vr0
        
    return xticks, yticks, vr

def LineDefault(nmdls, linecolor = cm.viridis, cem = False):
    lntyp0 = ['solid', 'dashed', 'dotted']
    nln = np.size(lntyp0)
    ncol = int((nmdls-1)/nln+1)
    # cols0 = list(map(lambda n: cm.viridis(n), np.arange(ncol)/(ncol-1)))
    cols0 = list(map(lambda n: linecolor(n), np.arange(ncol)/(ncol-1)))
    if cem:
        lntyp = np.r_[np.tile(lntyp0, ncol)[:nmdls], ['solid']]
        cols = np.vstack((np.repeat(cols0, nln, axis=0)[:nmdls], cm.gray(0.)))
    else:
        lntyp = np.tile(lntyp0, ncol)[:nmdls]
        cols = np.repeat(cols0, nln, axis=0)[:nmdls]

    return lntyp, cols 
