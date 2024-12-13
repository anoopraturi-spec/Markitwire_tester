#!/bin/bash -x

export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$ORACLE_HOME/lib


function stop {
    echo "Stopping mock SDR server..."

    source ./bin/activate
    uid=`id -u`

    # celeryd doesn't seem to send SIGINT to long running child
    # processes, so we try to kill it nicely first
    pkill -INT -f "celeryd.*PoolWorker" -u $uid
    sleep 3

    if [[ -e ./logs/supervisord.sock ]]
    then
        supervisorctl -c supervisord.conf shutdown
    fi
    while [[ -n `pgrep -f supervisor -u $uid` && -e ./logs/supervisord.sock ]]
    do
        echo "Waiting for supervisord to shut down..."
        sleep 3
    done

    stuck_processes=`pgrep -f "supervisor|celery|gunicorn" -u $uid`
    if [[ -n $stuck_processes ]]
    then
        echo "Killing stuck processes:"
        echo $stuck_processes | \
            xargs ps -ocmd | \
            sed -e 's/-[0-9]\+//g' -e 's/^ *//g' -e 's/ *$//g' | \
            sort | uniq
        # Supervisord is dead but some processes are stuck. If killed this
        # way, the task will show up as 'STARTED' in Django admin because
        # they are not properly terminated.
        kill -9 $stuck_processes
    fi
}

stop
