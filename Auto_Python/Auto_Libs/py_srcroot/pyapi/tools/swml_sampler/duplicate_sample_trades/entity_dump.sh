#!/bin/bash
DIR=`dirname $1 | sed s./bld/jkozera/git/dev/sample_trades/valid/.dumps/.`
FILE=`echo $1 | sed s./bld/jkozera/git/dev/sample_trades/valid/.dumps/.`.dump
mkdir -p $DIR
echo $FILE
$SW_UNIT_TEST_BLDROOT/run/bin/runpy.sh $SW_UNIT_TEST_SRCROOT/py_srcroot/pyscal/tools/rtapi.py --dump-attributes $1 > $FILE
