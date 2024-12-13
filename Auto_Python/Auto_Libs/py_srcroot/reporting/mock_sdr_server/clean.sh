#!/bin/bash

set -x
./stop.sh
rm -rf bin build include lib lib64 htdocs/* logs/* supervisord.conf gunicorn.conf.py mock_sdr/settings_local.py mock_sdr/celeryconfig.py
