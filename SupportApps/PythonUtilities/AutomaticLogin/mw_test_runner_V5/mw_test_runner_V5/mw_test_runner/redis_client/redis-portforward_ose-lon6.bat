@echo off
setlocal
set OC_EXE_PATH=%~dp0
rem Select a random free port
set LOCAL_PORT=0
set _OC_NAMESPACE=mcp-p1-qainfra
set KUBERNETES_MASTER=https://ose-lon6-master.markit.partners
set _OC_USERNAME=***USERNAME***
set _OC_PASSWORD=***PASSWORD***
set _REDIS_PORT=6379
set PATH=%PATH%;%OC_EXE_PATH%

rem Login to openshift
oc login --server=%KUBERNETES_MASTER% --username=%_OC_USERNAME% --password=%_OC_PASSWORD% --insecure-skip-tls-verify=true

echo Connecting to oc namespace %_OC_NAMESPACE%
oc project %_OC_NAMESPACE%

for /f "delims= " %%A in ('oc get pods ^| grep qa-redis') do set pod=%%A

echo Got Redis Pod Name as %pod%

echo Forwarding Redis communications to %_REDIS_PORT%
oc port-forward %pod% %LOCAL_PORT%:%_REDIS_PORT%
endlocal
