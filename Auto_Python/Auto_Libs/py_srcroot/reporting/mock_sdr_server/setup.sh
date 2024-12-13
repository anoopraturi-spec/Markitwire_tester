#!/bin/bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$ORACLE_HOME/lib
set -e

usage()
{
    cat <<EOF
Usage: `basename $0` -t django_port -g gtw_db_login -d database
                [-u oracle_user] [-p oracle_password]
                [-v broker_vhost] [-s socket_dir]
    -t        Http port for the Django server.
    -g        Gateway DB login in the form of 'user/passwd@db_name'.
    -d        Database used by Django. Either 'sqlite3' or an Oracle database.
    -u, -p    Oracle user / password for Django database.
    -v        RabbitMQ virtual host. If two mock server are running on the same host, they must use different virtual hosts.
    -s        Full directory path to supervisord socket file. Used when the default path \$virtualenv_dir/logs is too long.
EOF
    exit 1
}


function setup_virtualenv {
    virtualenv .
    source ./bin/activate

    # To add a new package, download the .gz/.zip file and put it in ./packages.
    # Use
    #   export PIP_DOWNLOAD_CACHE=`readlink -f ./new_packages`
    #   pip install --ignore-installed --no-install some_package
    # to download all dependency packages to ./new_packages.
    export PIP_DOWNLOAD_CACHE=`readlink -f ./packages`
    pip install --ignore-installed  \
        --no-deps $PIP_DOWNLOAD_CACHE/*
}


function setup_django {
    cd $django_project
    if [[ -f "settings_local.py" ]]
    then
        echo "settings_local.py already exists. You must check if database details in that file is correct."
    else
        echo "Creating settings_local.py using database $database."
        sed -e "s:{{ORACLE_DATABASE}}:$database:g" \
            -e "s:{{ORACLE_USER}}:$oracle_user:g" \
            -e "s:{{ORACLE_PASSWORD}}:$oracle_password:g" \
            -e "s:{{USE_DB}}:$use_db:g" \
            -e "s:{{GTW_DB_LOGIN}}:$gtw_db_login:g" \
            settings_local.py.example > settings_local.py
    fi
    echo "Running Django collectstatic and syncdb..."
    python manage.py collectstatic --noinput
    python manage.py syncdb --noinput
    cd ..
}


function setup_conf {
    for conf in supervisord.conf gunicorn.conf.py mock_sdr/celeryconfig.py
    do
        echo "Writing $conf..."
        sed -e "s:{{VIRTUALENV_DIR}}:$virtualenv_dir:g" \
            -e "s:{{SOCKET_FILE}}:$socket_file:g" \
            -e "s:{{DJANGO_PORT}}:$django_port:g" \
            -e "s:{{BROKER_VHOST}}:$broker_vhost:g" \
            $conf.example > $conf
    done
    ln -sfn $socket_file logs/
}


django_project="mock_sdr"
database="sqlite3"
virtualenv_dir=`dirname $0`
virtualenv_dir=`readlink -f $virtualenv_dir`

# This string can't be too long.
socket_dir="$virtualenv_dir/logs"

# Rabbitmq vhost - set up new ones by
# /usr/sbin/rabbitmqctl add_vhost /my_host
# /usr/sbin/rabbitmqctl set_permissions -p /my_host guest ".*" ".*" ".*" 
broker_vhost="/"

gtw_db_login=""

while getopts "ht:g:d:u:p:s:v:" flag
do
    case $flag in
        h)  usage ;;
        t)  django_port=$OPTARG ;;
        g)  gtw_db_login=$OPTARG ;;
        d)  database=$OPTARG ;;
        u)  oracle_user=$OPTARG ;;
        p)  oracle_password=$OPTARG ;;
        s)  socket_dir=$OPTARG ;;
        v)  broker_vhost=$OPTARG ;;
    esac
done

mkdir -p logs packages htdocs
socket_file=`readlink -f $socket_dir`/supervisord.sock

if [[ -z "$django_port" ]]
then
    echo "You must provide Django port."
    usage
fi
if [[ -z "$gtw_db_login" ]]
then
    echo "You must provide gateway DB login."
    usage
fi

case $database in
    sqlite3)
        use_db="sqlite3" ;;
    *)
        use_db="oracle"
        (
            set +e
            tnsping $database &>/dev/null
            if [[ $? == 0 ]]
            then
                echo "Database $database found."
            else
                echo "Database $database not found."
                exit 1
            fi
        )
        if [[ -z "$oracle_user" || -z "oracle_password" ]]
        then
            echo "You must provide Oracle login details for database $database."
            exit 1
        fi ;;
esac

if [[ ! -f "bin/activate" ]]
then
    echo "Installing Virtualenv..."
    setup_virtualenv
else
    echo "Virtualenv already installed."
fi
setup_conf
setup_django
echo "Using database $database."
