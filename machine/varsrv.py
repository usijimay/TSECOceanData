import os
import socket

def datausername():

    # uname = ''   # describe your user name for data output
    # uname = 'usijimay'
    uname = 'd0112'
    if uname == '':
        sys.exit('set the user name of data directory')
    
    return uname

# def datadirname(private = True):
def datadirname(private = True, user = datausername()):
    if private:
        if ('asteroid' in socket.gethostname()) or ('artemis' in socket.gethostname()):
            datadir='/data16/theme-C/'+user
        elif 'glb' in socket.gethostname():
            datadir='/nas/personal/'+user
    else:
        if ('asteroid' in socket.gethostname()) or ('artemis' in socket.gethostname()):
            datadir='/Public'
        elif 'glb' in socket.gethostname():
            datadir='/pub'

    return datadir

def todirname():
    if ('asteroid' in socket.gethostname()) or ('artemis' in socket.gethostname()):
        todir='/data36/theme-C/Glb/'
    elif 'glb' in socket.gethostname():
        todir='/nas/r2/tsec/'

    return todir


def dinclibname():
    if ('asteroid' in socket.gethostname()) or ('artemis' in socket.gethostname()):
        dinclib='-I/data16/theme-C/usijimay/config/data25/asteroid/include -L/data16/theme-C/usijimay/config/data25/asteroid/lib -lgrib -lftool -L/usr/lib64 -lnetcdff'
    elif 'glb' in socket.gethostname():
        dinclib='-I/usr/local/include -I/usr/include/ -L/usr/local/lib -lgrib -lftool -L/usr/lib64 -lnetcdff'

    return dinclib
