#!/bin/bash

set -e

exe=vfill4.exe
wkgdir=`pwd`
exedir=$(cd $(dirname $0) && pwd)

cd ${exedir}
if [ ! -L ${exe} ]; then
    ln -sfn ../fsrc/${exe} .
fi
./${exe}<<EOF
&nml_vfill4
    flvar   = "/data38/theme-C/usijimay/TSE-C/Work/PAST_BIAS/FORA-Proj_6120_5525_dy1_test_vfill4_vartmp.nc",
    flmsk   = "/data38/theme-C/usijimay/TSE-C/Work/PAST_BIAS/FORA-Proj_6120_5525_dy1_test_vfill4_msktmp.nc",
    flout   = "/data38/theme-C/usijimay/TSE-C/Work/PAST_BIAS/FORA-Proj_6120_5525_dy1_test_vfill4_vartmp.dat",
    im      = 360,
    jm      = 180,
    km      = 50,
    nm      = 14,
    dms     = 1.e20,
/
EOF
cd ${wkgdir}


exit 0

