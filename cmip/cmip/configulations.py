import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__))+"/.")

def TSECCMIPTrndDir(user = ''):
    sys.path.append(os.path.dirname(os.path.abspath(__file__))+"/../../machine")
    import varsrv

    dirname = varsrv.datadirname(user = user)+'/TSE-C/CMIP_trend'

    return dirname

def IntvalName(varname, cann = False):
    import cmip_data as cd
    if cann:
        intname = '_' + cd.TableID(varname, 'ann') + '_'
    else:
        intname = '_' + cd.TableID(varname, 'mon') + '_'
        
    return intname

def fnameadd(ctd = False, ctda = False, clp = False, clpa = False, tdt = 'linear', lpt = 'butter', order=1, coy = 10, ycedg = 0):

    fnadd = ''
    if ctd:
        fnadd = fnadd+'_'+tdt+'_trend'
        if ctda:
            fnadd = fnadd+'_after'            

    if clp:
        ordinal = (lambda n: "%d%s" % (n, "tsnrhtdd"[(n / 10 % 10 != 1) * (n % 10 < 4) * n % 10::4]))(order) + '_'
        fnadd = fnadd+'_'+str(int(coy))+'ycutoff_'+ordinal+lpt+'_LP'     
        if clpa:
            fnadd = fnadd+'_after'            
        if ycedg > 0.:
            fnadd = fnadd + '_' + str(ycedg) + 'edge'

    return fnadd

# def configulation(model_name, varname, scenario, ybgn, yend, ctd = False, tdt = 'linear', clp = False, lpt = 'butter', order=1, coy = 10., cann = False):

#     global ifdir, esms, ofbase, ofscr, ofptn, mdir, yearc
#     global nesm

#     yearc = str(ybgn) +'-'+ str(yend)

#     ifdir = varsrv.datadirname()+'/CMIP/regrid/woa1x1/CMIP6/'
#     scdir = ifc.scnr2scnrdir(scenario)
#     TID = ifc.TableID(varname)
#     mdir = ifdir+scdir+scenario+'/'+TID+'/'+varname+'/'+model_name
#     esms = np.sort(os.listdir(mdir)).astype(object)
#     esma = np.array([], 'object')
#     esmb = np.array([], 'object')
#     esmc = np.array([], 'object')
#     for esm in esms:
#         fnameins = ifc.input_file_cmip(varname, model_name, scenario, ybgn = ybgn, yend = yend, regrid = True, dirbase = ifdir, pforcingdir = esm, spf = True, showcomment=False)
#         if int(np.sort(fnameins)[-1][-9:-5]) < yend:
#             continue
#         if int(np.sort(fnameins)[0][-16:-12]) > ybgn:
#             continue
#         if ('CanESM5' in model_name)*('p1f' in esm):
#             continue
#         if ('CNRM-ESM2-1' in model_name)*('126' in scenario)*('r4' in esm):
#             continue
#         if esm[2] == 'i':
#             if (esm[3:5] == '1p'):
#                 esma = np.append(esma, esm)        
#             # esma = np.append(esma, esm)        
#         if esm[3] == 'i':
#             esmb = np.append(esmb, esm)
#         if esm[4] == 'i':
#             esmc = np.append(esmc, esm)
#     esms = np.r_[esma, esmb, esmc]
#     # print(esms)        

#     nesm = np.size(esms)
#     # titles = (1+np.arange(nes)).astype(int).astype('str').astype(object) + 'th mode'
#     # titles[0] = titles[0].replace('th', 'st')
#     # titles[1] = titles[1].replace('th', 'nd')
#     # titles[2] = titles[2].replace('th', 'rd')

#     fnadd = ''
#     if ctd:
#         fnadd = fnadd+'_'+tdt+'_trend'
#         if ctda:
#             fnadd = fnadd+'_after'            
#         titles[1:] = titles[:-1]
#         titles[0] = tdt + ' trend'

#     if clp:
#         if order == 1:
#             oth = 'st_'
#         elif order == 2:
#             oth = 'nd_'
#         elif order == 3:
#             oth = 'rd_'
#         else:
#             oth = 'th_'
#         fnadd = fnadd+'_'+str(int(coy))+'ycutoff_'+str(order)+oth+lpt 
#         if clpa:
#             fnadd = fnadd+'_after'            
    
#     ofdir = varsrv.datadirname()+'/TSE-C/CMIP_trend/'+model_name+'/'+scenario+'/'
#     if os.path.isdir(ofdir) == False:
#         os.makedirs(ofdir)
        
#     if cann:
#         intname = '_Oann_'
#     else:
#         intname = '_Omon_'

#     # ofbase = ofdir + varname + '_eofXX' + fnadd
#     ofbase = ofdir + varname + '_eofs' + fnadd
#     ofsuff = intname + model_name + '_' + scenario + '_001-' + str(nesm).zfill(3)+'EM_1x1_'+yearc

#     ofscr = ofbase + '_scr' + ofsuff + '.dat'
#     ofptn = ofbase + '_ptn' + ofsuff + '.nc'

            
