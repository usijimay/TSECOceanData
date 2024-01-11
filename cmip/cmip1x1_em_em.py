import cmip.cmip_data as cd
import cmip1x1_em_em_2D as em2
import cmip1x1_em_em_3D as em3



def main(model, scenario, varname, esms = [], nesm = -1, nbgn = 1, order = 2, ybgn = -9999, yend = -9999):
    # global var, varM, model, nesm, nbgn, nend
    global var, varM

    if order == 2:
        em2.main(model, scenario, varname, esms = esms, nesm = nesm, nbgn = nbgn, ybgn = ybgn, yend = yend)
    elif order == 3:
        em3.main(model, scenario, varname, esms = esms, nesm = nesm, nbgn = nbgn, ybgn = ybgn, yend = yend)    

def MultiModel(models, scenarios, varnames, esmsem, order = 2, ybgn = -9999, yend = -9999):
    for model in models:
        esms = esmsem[model]
        for scenario in scenarios:
            for varname in varnames:
                main(model, scenario, varname, esms = esms, order = order, ybgn = ybgn, yend = yend)
                


if __name__ == '__main__':
    # main()
    import esms_user as em    
    models = ['ACCESS-CM2', 'CanESM5', 'CESM2','CNRM-CM6-1', 
              'EC-Earth3', 'IPSL-CM6A-LR', 'MIROC6', 
              'MPI-ESM1-2-LR', 'MRI-ESM2-0', 'UKESM1-0-LL']
    scenarios = ['historical', 'ssp126', 'ssp245', 'ssp585']
    # varnames = ['tos']
    varnames = ['thetao', 'so']
    # varnames = ['siconc', 'sithick']
    for model in models:        
        for scenario in scenarios:
            for varname in varnames:
                order = cd.varname2order(varname)
                esms = em.esms_user(scenario, model, 1850, 2100)    
                main(model, scenario, varname, esms = esms, order = order)

            

        



