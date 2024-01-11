#!/bin/bash

NCFILE=${1}

rm_org=1 # remove original files
NCDUMP=ncdump
NCCOPY=nccopy
NCCOPY_OPTIONS='-s -d 1'

if ! which $NCDUMP > /dev/null 2>&1 ; then
    echo "Error: ncdump is not found."
    exit 1
fi
if ! which $NCCOPY > /dev/null 2>&1 ; then
    echo "Error: nccopy is not found."
    exit 1
fi

echo "  Compressing ${interval} data..."
if ! $NCDUMP -hk $NCFILE > /dev/null 2>&1 ; then
    echo "${NDFILE} is not found or not a NetCDF file"
else
    if $NCDUMP -hs $NCFILE | grep "DeflateLevel" > /dev/null 2>&1 ; then
	echo "${NCFILE} is already compressed"
    else
	$NCCOPY $NCCOPY_OPTIONS \
	    ${NCFILE} \
	    ${NCFILE}.intermediate 2> /dev/null
	if [ $rm_org -eq 0 ]; then
	    cp -f ${NCFILE} ${NCFILE}.bak
	fi
	cp -f ${NCFILE}.intermediate ${NCFILE}
	rm -f ${NCFILE}.intermediate
    fi
fi


