import numpy as np
import cmip.cmip_data as cd


# def esms_user(scenario, model, ybgn, yend, regrid = True):

#     if ((model == 'CESM2')*('ssp' in scenario)) or (model == 'CanESM5'):
#         esms = cd.EnsembleMember('thetao', model, scenario, ybgn = ybgn, yend = yend, regrid = True) 
#         if (model == 'CanESM5')*(scenario == 'historical'):
#             esms = np.r_[esms[:10], esms[26:]]
#     else:
#         esms = cd.EnsembleMember('sithick', model, scenario, ybgn = ybgn, yend = yend, regrid = True)
#         if model == 'EC-Earth3':
#             esms = esms[esms != 'r8i1p1f1']
#             esms = esms[esms != 'r9i1p1f1']
#             esms = esms[esms != 'r19i1p1f1']
#             if (scenario=='ssp585') or (scenario=='historical'):
#                 esms = np.intersect1d(esms, cd.EnsembleMember('tos', model, scenario, ybgn = ybgn, yend = yend, regrid = True))

#     if model == 'UKESM1-0-LL':
#         esms = np.vectorize(lambda x: x[:-1])(esms)            
        
#     return esms

def EsmsUserMultiModel():
        
    vlabels = esms_user_vlabel()
    # mems = esms_user_members(scenario)
    mems = esms_user_members()
    esmsem = {}
    for model in mems.keys():
        esmsem[model] = 'r'+mems[model].astype(int).astype(str).astype('object')+vlabels[model] 
                            
    return esmsem

def esms_user(scenario, model, ybgn, yend, regrid = True):

    vlabels = esms_user_vlabel()
    # mems = esms_user_members(scenario)
    mems = esms_user_members()
    # esms = (lambda x: 'r'+x.astype(int).astype(str).astype('object')+vlabels[model])(mems[model])
    esms = 'r'+mems[model].astype(int).astype(str).astype('object')+vlabels[model]               
              
    return esms

def neof_user(tgt, scenario, model):

    neofs = esms_user_neofs(tgt, scenario)
    neof = neofs[model]

    return neof

def esms_user_neofs(tgt, scenario):
    
    if 'hist' in tgt:
        neofs = {'ACCESS-CM2': 2, 
                 'CESM2': 2, 
                 'CNRM-CM6-1': 1, 
                 'CanESM5': 2, 
                 # 'EC-Earth3': 2, 
                 'IPSL-CM6A-LR': 1, 
                 'MIROC6': 2, 
                 'MPI-ESM1-2-LR': 2, 
                 'MRI-ESM2-0': 2, 
                 'UKESM1-0-LL': 2 }
    else:
        neofs = {'ACCESS-CM2': 2, 
                 'CESM2': 2, 
                 'CNRM-CM6-1': 2, 
                 'CanESM5': 2, 
                 # 'EC-Earth3': 2, 
                'IPSL-CM6A-LR': 2, 
                 'MIROC6': 2, 
                 'MPI-ESM1-2-LR': 2, 
                 'MRI-ESM2-0': 2, 
                 'UKESM1-0-LL': 2 }
        # if '126' in scenario:
        #     neofs = {'ACCESS-CM2': 2, 
        #              'CESM2': 2, 
        #              'CNRM-CM6-1': 2, 
        #              'CanESM5': 2, 
        #              # 'EC-Earth3': 1, 
        #              'IPSL-CM6A-LR': 2, 
        #              'MIROC6': 2, 
        #              'MPI-ESM1-2-LR': 2, 
        #              'MRI-ESM2-0': 2, 
        #              'UKESM1-0-LL': 2 }

        # elif '245' in scenario:
        #     neofs = {'ACCESS-CM2': 2, 
        #              'CESM2': 2, 
        #              'CNRM-CM6-1': 2, 
        #              'CanESM5': 2, 
        #              # 'EC-Earth3': 2, 
        #              'IPSL-CM6A-LR': 2, 
        #              'MIROC6': 2, 
        #              'MPI-ESM1-2-LR': 2, 
        #              # 'MRI-ESM2-0': 1, 
        #              'MRI-ESM2-0': 2, 
        #              'UKESM1-0-LL': 2 }
        # elif '585' in scenario:
        #     neofs = {'ACCESS-CM2': 1, 
        #              'CESM2': 1, 
        #              'CNRM-CM6-1': 1, 
        #              'CanESM5': 1, 
        #              # 'EC-Earth3': 1, 
        #              'IPSL-CM6A-LR': 1, 
        #              'MIROC6': 1, 
        #              'MPI-ESM1-2-LR': 1, 
        #              'MRI-ESM2-0': 1, 
        #              'UKESM1-0-LL': 1 }
    
    return neofs


def esms_user_vlabel():

    vlabels = {'ACCESS-CM2': 'i1p1f1', 
               'CESM2': 'i1p1f1', 
               'CNRM-CM6-1': 'i1p1f2', 
               'CanESM5': 'i1p2f1', 
               'EC-Earth3': 'i1p1f1', 
               'IPSL-CM6A-LR': 'i1p1f1', 
               'MIROC6': 'i1p1f1', 
               'MPI-ESM1-2-LR': 'i1p1f1', 
               'MRI-ESM2-0': 'i1p1f1', 
               'UKESM1-0-LL': 'i1p1f2' }
    
    return vlabels

def esms_user_members_each(scenario):

    if 'hist' in scenario:
        mems = {'ACCESS-CM2': np.arange(1, 11, dtype = int), 
                'CESM2': np.arange(1, 12, dtype = int), 
                'CNRM-CM6-1': np.arange(1, 11, dtype = int), 
                'CanESM5': np.arange(1, 11, dtype = int), 
                'EC-Earth3': np.r_[np.arange(1, 8, dtype = int), np.arange(10, 12, dtype = int), np.arange(13, 14, dtype = int), np.arange(15, 19, dtype = int), np.arange(20, 21, dtype = int)], 
                'IPSL-CM6A-LR': np.arange(1, 15, dtype = int), 
                'MIROC6': np.arange(1, 31, dtype = int), 
                'MPI-ESM1-2-LR': np.arange(1, 31, dtype = int), 
                'MRI-ESM2-0': np.arange(1, 11, dtype = int), 
                'UKESM1-0-LL': np.r_[np.arange(1, 5, dtype = int), np.arange(8, 13, dtype = int), np.arange(16, 20, dtype = int)]}

    elif '126' in scenario:              
        mems = {'ACCESS-CM2': np.arange(1, 6, dtype = int), 
                'CESM2': np.r_[np.arange(1, 2, dtype = int), np.arange(4, 5, dtype = int), np.arange(10, 12, dtype = int)], 
                'CNRM-CM6-1': np.arange(1, 7, dtype = int), 
                'CanESM5': np.arange(1, 11, dtype = int), 
                'EC-Earth3': np.r_[np.arange(1, 2, dtype = int), np.arange(4, 7, dtype = int), np.arange(8, 9, dtype = int), np.arange(11, 12, dtype = int)], 
                'IPSL-CM6A-LR': np.r_[np.arange(1, 5, dtype = int), np.arange(6, 7, dtype = int), np.arange(14, 15, dtype = int)], 
                'MIROC6': np.arange(1, 31, dtype = int), 
                'MPI-ESM1-2-LR': np.arange(1, 31, dtype = int), 
                'MRI-ESM2-0': np.arange(1, 6, dtype = int), 
                'UKESM1-0-LL': np.r_[np.arange(1, 5, dtype = int), np.arange(8, 13, dtype = int), np.arange(16, 20, dtype = int)]}
        
    elif '245' in scenario:              
        mems = {'ACCESS-CM2': np.arange(1, 6, dtype = int), 
                'CESM2': np.r_[np.arange(1, 2, dtype = int), np.arange(4, 5, dtype = int), np.arange(10, 12, dtype = int)], 
                'CNRM-CM6-1': np.arange(1, 7, dtype = int), 
                'CanESM5': np.arange(1, 11, dtype = int), 
                'EC-Earth3': np.r_[np.arange(1, 3, dtype = int), np.arange(4, 8, dtype = int), np.arange(10, 12, dtype = int), np.arange(13, 14, dtype = int), np.arange(15, 19, dtype = int), np.arange(20, 21, dtype = int)], 
                'IPSL-CM6A-LR': np.r_[np.arange(1, 7, dtype = int), np.arange(10, 12, dtype = int), np.arange(14, 15, dtype = int)], 
                'MIROC6': np.arange(1, 31, dtype = int), 
                'MPI-ESM1-2-LR': np.arange(1, 31, dtype = int), 
                'MRI-ESM2-0': np.arange(1, 6, dtype = int), 
                'UKESM1-0-LL': np.r_[np.arange(1, 5, dtype = int), np.arange(8, 9, dtype = int)]}

    elif '585' in scenario:              
        mems = {# 'ACCESS-CM2': np.arange(1, 11, dtype = int), 
                'ACCESS-CM2': np.arange(1, 6, dtype = int), 
                'CESM2': np.r_[np.arange(1, 2, dtype = int), np.arange(4, 5, dtype = int), np.arange(10, 12, dtype = int)], 
                'CNRM-CM6-1': np.arange(1, 7, dtype = int), 
                'CanESM5': np.arange(1, 11, dtype = int), 
                'EC-Earth3': np.r_[np.arange(1, 2, dtype = int), np.arange(3, 5, dtype = int), np.arange(6, 7, dtype = int), np.arange(11, 12, dtype = int), np.arange(15, 16, dtype = int)], 
                'IPSL-CM6A-LR': np.r_[np.arange(1, 5, dtype = int), np.arange(6, 7, dtype = int), np.arange(14, 15, dtype = int)], 
                'MIROC6': np.arange(1, 31, dtype = int), 
                'MPI-ESM1-2-LR': np.arange(1, 31, dtype = int), 
                'MRI-ESM2-0': np.arange(1, 6, dtype = int), 
                'UKESM1-0-LL': np.r_[np.arange(1, 5, dtype = int), np.arange(8, 9, dtype = int)]}
    
    return mems


def esms_user_members():

    mems = {'ACCESS-CM2': np.arange(1, 6, dtype = int), 
            'CESM2': np.r_[np.arange(1, 2, dtype = int), np.arange(4, 5, dtype = int), np.arange(10, 12, dtype = int)], 
            'CNRM-CM6-1': np.arange(1, 7, dtype = int), 
            'CanESM5': np.arange(1, 11, dtype = int), 
            'EC-Earth3': np.r_[np.arange(1, 2, dtype = int), np.arange(4, 5, dtype = int), np.arange(6, 7, dtype = int), np.arange(11, 12, dtype = int)], 
            'IPSL-CM6A-LR': np.r_[np.arange(1, 5, dtype = int), np.arange(6, 7, dtype = int), np.arange(14, 15, dtype = int)], 
            'MIROC6': np.arange(1, 31, dtype = int), 
            'MPI-ESM1-2-LR': np.arange(1, 31, dtype = int), 
            'MRI-ESM2-0': np.arange(1, 6, dtype = int), 
            'UKESM1-0-LL': np.r_[np.arange(1, 5, dtype = int), np.arange(8, 9, dtype = int)]}
    
    return mems

