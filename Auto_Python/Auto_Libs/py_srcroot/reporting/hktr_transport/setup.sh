#!/bin/bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$ORACLE_HOME/lib
export PYTHONDONTWRITEBYTECODE=
set -e

usage()
{
    cat <<EOF
Usage: `basename $0` [-s socket_dir]
                     [-d database] [-u oracle_user] [-p oracle_password]
                     [-k client_key] [-w client_key_password]
    -s          Full directory path to supervisord socket file.
    -d          Database used. Either 'sqlite3' or an Oracle schema.
    -u, -p      Oracle login details.
    -n          Number of upload processes.
    -k          Client certificate and key file (PKCS12 format)
    -w          Client PKCS12 decryption password
EOF
    exit 1
}


function setup_virtualenv {
    virtualenv .
    source ./bin/activate

    mkdir -p logs packages nextint nextup

    export PIP_DOWNLOAD_CACHE=`readlink -f ./packages`
    pip install --ignore-installed  \
        --no-deps $PIP_DOWNLOAD_CACHE/*
        # supervisor==3.0a12
}


function setup_conf {
    for conf in supervisord.conf upload.ini hktr_users.csv
    do
        echo "Writing $conf..."
        sed -e "s:{{VIRTUALENV_DIR}}:$virtualenv_dir:g" \
            -e "s:{{SOCKET_FILE}}:$socket_file:g" \
            -e "s:{{DATABASE}}:$database:g" \
            -e "s:{{ORACLE_USER}}:$oracle_user:g" \
            -e "s:{{ORACLE_PASSWORD}}:$oracle_password:g" \
            -e "s:{{NUM_OF_UPLOAD_PROCS}}:$num_of_upload_procs:g" \
            -e "s:{{NUM_OF_CHECK_STATUS_PROCS}}:$num_of_check_status_procs:g" \
            $conf.example > $conf
    done
    if [[ "$socket_dir" != "$virtualenv_dir/logs" ]]
    then
        ln -sfn $socket_file logs/
    fi
}


database=
oracle_user=hktr_direct_owner
oracle_password=
num_of_upload_procs=1
num_of_check_status_procs=1
virtualenv_dir=`dirname $0`
virtualenv_dir=`readlink -f $virtualenv_dir`
socket_dir="$virtualenv_dir/logs"
client_cert_file=
client_key_file=


while getopts "ht:a:d:u:p:n:s:k:w:" flag
do
    case $flag in
        h)  usage ;;
        d)  database=$OPTARG ;;
        u)  oracle_user=$OPTARG ;;
        p)  oracle_password=$OPTARG ;;
        n)  num_of_upload_procs=$OPTARG ;;
        s)  socket_dir=$OPTARG ;;
        k)  client_pkcs12_file=$OPTARG ;;
        w)  client_pkcs12_pass=$OPTARG ;;
    esac
done

if [ "$client_pkcs12_file" != "" ]; then
    openssl pkcs12 -in "$client_pkcs12_file" -passin pass:$client_pkcs12_pass \
        -out decrypted_pkcs12.pem -passout pass:pass
    openssl rsa -passin pass:pass -in decrypted_pkcs12.pem -out client.private.key
    openssl x509 -passin pass:pass -in decrypted_pkcs12.pem -out client.cert.pem
    rm decrypted_pkcs12.pem
else
    echo "You must provide a PKCS12 certificate file path."
    exit 1
fi

socket_file=`readlink -f $socket_dir`/supervisord.sock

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
                echo "Database '$database' found."
            else
                echo "Database '$database' not found."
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
echo "Using database $database."
