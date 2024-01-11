import numpy as np
from scipy import signal

def lowpass(varin, cutoff, filttyp = 'butter', axis = 0, method = 'gust', order=1, fs = None, padtyp = 'same'):
    
    if 'but' in filttyp:
        varflt = butter(varin, cutoff, axis = axis, method = method, order=order, fs = fs)
    elif 'run' in filttyp:
        varflt = RunningMean(varin, cutoff, axis = axis, padtyp = padtyp)

    return varflt

def butter(varin, cutoff, axis = 0, method = 'gust', order=1, fs = None):
    b, a = signal.butter(order, 1/cutoff, btype='low', fs = fs)
    
    varflt = signal.filtfilt(b, a, varin, axis=axis, method = method)
    varflt = filtmask(varin, varflt)

    return varflt

def RunningMean(varin, cutoff, axis = 0, padtyp = 'same'):
    
    varflt = np.apply_along_axis(lambda x: RunningMean1d(x, cutoff, padtyp = padtyp), axis, varin)
    varflt = filtmask(varin, varflt)

    return varflt

def RunningMean1d(varin, cutoff, padtyp = 'same'):

    a = np.ones(cutoff)/cutoff
    if nopad:
        varout = np.convolve(a, varin, mode = 'valid')
    else:
        if np.mod(cutoff, 2) == 0:
            a = np.ones(cutoff+1)/cutoff
            a[0] = 0.5*a[0]
            a[-1] = 0.5*a[-1]
            varout = np.convolve(a, varin, mode = 'same')
        else:
            varout = np.convolve(a, varin, mode = 'same')

        npad = int(0.5*cutoff)
        varout[:npad] = varout[npad]
        varout[-npad:] = varout[-npad-1]    

    return varflt

def filtmask(varin, varflt):

    if 'Masked' in str(type(varin)):        
        msk = varin.mask
        if np.size(msk) > 1:
            fvl = varin.fill_value
            varmsk = np.ma.masked_array(varflt, mask = msk, fill_value = fvl)
    else:
        varmsk = varflt

    return varmsk







            


    
