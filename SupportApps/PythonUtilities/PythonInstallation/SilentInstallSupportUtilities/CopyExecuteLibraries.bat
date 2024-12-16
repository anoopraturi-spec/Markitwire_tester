@echo off
::copying ply-3.4 and executing setup.py
::###############################################################################################
echo.
echo +++++++++++++++++++++++++++++++++++++++++++++++++++
echo Step 3. Copying ply-3.4 file and executing setup.py
echo +++++++++++++++++++++++++++++++++++++++++++++++++++
echo.
mkdir C:\Python27\ply-3.4 
xcopy /s/e/y X:\_Applications\PyCOM\ply-3.4 C:\Python27\ply-3.4 /I 
echo copied ply-3.4 successfully
@ping 127.0.0.1 -n 1 -w %1000 > nul
@ping 127.0.0.1 -n 1 -w %1000 > nul
C: && cd C:\Python27\ply-3.4\ && C:\Python27\python.exe C:\Python27\ply-3.4\setup.py install
echo ply3.4 successfully installed
::###############################################################################################



::copying pycparser and executing setup.py
::###############################################################################################
echo.
echo ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
echo Step 4. Copying pycparser-2.04 file and executing setup.py
echo ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
echo.
mkdir C:\Python27\pycparser-2.04
xcopy /s/e/y X:\_Applications\PyCOM\pycparser-2.04 C:\Python27\pycparser-2.04 /I
ECHO copied pycparser-2.04 successfully
@ping 127.0.0.1 -n 1 -w %1000 > nul
@ping 127.0.0.1 -n 1 -w %1000 > nul
C: && cd C:\Python27\pycparser-2.04\ && C:\Python27\python.exe C:\Python27\pycparser-2.04\setup.py install
echo pyparser successfully installed
::###############################################################################################

