#!/bin/bash

./stop.sh
(
    set -x
    rm -rf bin build include lib lib64 logs/* supervisord.conf upload.ini hktr_users.csv client.private.key client.cert.pem
)
