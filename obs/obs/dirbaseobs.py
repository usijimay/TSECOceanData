import os
import sys
obsdir = os.path.dirname(os.path.abspath(__file__)) + '/../'
sys.path.append(obsdir+"../machine")
import varsrv    

def DirbaseDefault():

    dirbase = varsrv.datadirname() + '/obs'

    return dirbase

def DirbaseDefaultDev(user = varsrv.datausername0()):

    dirbase = varsrv.datadirname(user = user) + '/obs'

    return dirbase
