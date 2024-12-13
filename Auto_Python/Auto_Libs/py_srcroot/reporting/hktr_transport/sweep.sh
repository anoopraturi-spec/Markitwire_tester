#!/bin/bash

if [ "$1" != "" ]; then
    hktr_transportdir=`readlink -f $1`  # get the absolute path
else
    hktr_transportdir=`pwd`
fi
rootdir=`dirname $hktr_transportdir`

source $hktr_transportdir/bin/activate

mkdir -p $hktr_transportdir/nextint

suffix=`date '+%Y%m%d%H%M'`
intdir=$hktr_transportdir/int$suffix
updir=$rootdir/manual$suffix


if [ "$(ls -A $hktr_transportdir/nextint)" ]; then
    echo "Nextint not empty - processing"
    set -x
    # make a new $updir for manually downloaded responses
    if [ -d $hktr_transportdir/nextup ] && [ \! -L $hktr_transportdir/nextup ]; then
        # nextup directory exists and is not a symlink - move it to nextup
        mv $hktr_transportdir/nextup $updir
    else
        mkdir -p $updir
    fi

    # move old requests into new $intdir
    mv $hktr_transportdir/nextint $intdir

    # next reports will go here
    mkdir -p $hktr_transportdir/nextint

    # allow check_status.py to see new responses
    rm $hktr_transportdir/nextup
    ln -sf $updir $hktr_transportdir/nextup

    # put enveloped old requests in to the new updir
    python $hktr_transportdir/envelope.py -e -o $updir $intdir
    chmod -R g+w $updir
else
    echo "No reports found in nextint."
fi
