#!/bin/bash

export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$ORACLE_HOME/lib


function stop {
    echo "Stopping server..."

    source ./bin/activate

    supervisorctl -c supervisord.conf shutdown

    while [[ -e ./logs/supervisord.sock ]]
    do
        sleep 3
    done
}


if [[ -e ./logs/supervisord.sock ]]
then
    stop
else
    echo "Server not running."
fi
