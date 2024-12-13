#!/bin/bash -x

export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$ORACLE_HOME/lib

function wait_for_processes_to_start {
    all_started=
    while [[ -z "$all_started" ]]
    do
        sleep 3
        all_started="true"
        for status in `supervisorctl status | awk '{ print $2 }'`
        do
            if [[ "$?" != 0 ]]
            then
                echo "supervisord not running"
                exit 1
            fi
            case $status in
                "EXITED"|"RUNNING") ;;
                "STARTING"|"BACKOFF"|"STOPPING")
                    all_started= ;;
                *) # e.g. "STOPPED"|"FATAL"
                    echo "Error: some processes failed to start."
                    supervisorctl status 2>/dev/null
                    ./stop.sh
                    exit 1 ;;
            esac
        done
    done
    supervisorctl status
    exit 0
}


function start {
    echo "Starting mock SDR server..."

    source ./bin/activate

    supervisord -c supervisord.conf

    wait_for_processes_to_start
}


./stop.sh
start
