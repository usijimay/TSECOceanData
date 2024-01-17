#!/bin/bash

set -e

exe=grboutptb.exe
wkgdir=`pwd`
exedir=$(cd $(dirname $0) && pwd)

cd ${exedir}
if [ ! -L ${exe} ]; then
    ln -sfn ../fsrc/${exe} .
fi
./${exe}<<EOF
&nml_grboutptb
    flvar   = "/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj_6120_5525_dy1_test/cobe-sst2_ptb_1x1_1990.nc",
    flout   = "/data38/theme-C/usijimay/TSE-C/input/PAST_BIAS/FORA-Proj_6120_5525_dy1_test/cobe-sst2_ptb_1x1_1990.grb2",
    im      = 360,
    jm      = 180,
    km      = 50,
    nm      = 14,
    iyr     = 1990,
    mbgn    = 0,
    mend    = 13,
    kpara   = 91,
    dms     = 1.e20,
    prec    = 0.01,
/
EOF
cd ${wkgdir}


exit 0

