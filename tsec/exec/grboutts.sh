#!/bin/bash

set -e

exe=grboutts.exe
wkgdir=`pwd`
exedir=$(cd $(dirname $0) && pwd)

cd ${exedir}
if [ ! -L ${exe} ]; then
    ln -sfn ../fsrc/${exe} .
fi
./${exe}<<EOF
&nml_grboutts
    fltin   = "/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj_6120_5525_dy1_test/ProjD-7.5_1x1_1990_t.nc",
    flsin   = "/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj_6120_5525_dy1_test/ProjD-7.5_1x1_1990_s.nc",
    flout   = "/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj_6120_5525_dy1_test/ProjD-7.5_1x1_1990.grb2",
    im      = 360,
    jm      = 180,
    km      = 52,
    nm      = 14,
    iyr     = 1990,
    mbgn    = 0,
    mend    = 13,
    dms     = 1.e20,
/
EOF
cd ${wkgdir}


exit 0

