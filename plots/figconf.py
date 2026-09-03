import os

def date():

    # date = '20260108'
    # date = '20260225'
    # date = '20260311'
    # date = '20260718'
    date = '20260721'               
    
    return date

def figdir(cres = True, dpi = None):
    
    if cres:
        if dpi is None:
            figdir = 'fig/'+date()+'/ORG/'
        elif dpi >= 600:
            figdir = 'fig/'+date()+'/High/'
    else:
        figdir = 'fig/'+date()+'/'
        
    if os.path.isdir(figdir) == False:
        os.makedirs(figdir)
        
    return figdir
