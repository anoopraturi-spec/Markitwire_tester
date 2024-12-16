import shutil
import os
import sys
from zipfile import ZipFile

cur_dir = 'X:\Builds\\PyCOM'

# Download zip files and unzip them
bld_no = 'SW_9_9_143270'
for name in ('api', 'pyapi'):
    shutil.copy('\\\\filerc-hbx.markit.partners\\BUILDS$\\{0}\\{0}_{1}_win_32.zip'.format(bld_no, name),
                cur_dir)
zipfiles = [n for n in os.listdir(cur_dir) if n.endswith('.zip')]
for f in zipfiles:
    with ZipFile(f) as zf:
        zf.extractall()


