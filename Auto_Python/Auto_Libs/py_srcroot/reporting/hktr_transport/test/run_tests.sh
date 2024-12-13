#!/bin/sh
set -e
set -x
http_proxy= sqlplus swref_owner/swref_owner@SND21MSV < init_db.sql
sleep 10
(
    cd ..
    pwd
    ./start.sh
)
sleep 10
python test_delivery.py
