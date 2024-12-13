#!/bin/bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$ORACLE_HOME/lib
source ./bin/activate
cd mock_sdr
python manage.py submit $*
cd ..
