@echo off
setlocal
set OC_EXE_PATH=%~dp0
rem Select a random free port
set LOCAL_PORT=0
set AWS_CLUSTER_ID=%1
set AWS_CLUSTER_DOMAIN=%2
set _OC_NAMESPACE=qa-infra
set KUBERNETES_MASTER=https://%AWS_CLUSTER_ID%.%AWS_CLUSTER_DOMAIN%:8443
set DOCKER_HOST=tcp://build.mdevlab.com:2375
set DOCKER_REGISTRY=repo.mdevlab.com
set DOCKER_TLS_VERIFY=
set DOCKER_CERT_PATH=
set _OC_USERNAME=S-DV-OPENSHIFT-Build
set _OC_PASSWORD=JULt9l*xYjCX+Zp5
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
