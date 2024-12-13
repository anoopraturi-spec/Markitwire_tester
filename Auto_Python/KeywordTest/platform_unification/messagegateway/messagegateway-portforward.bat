@echo off
setlocal
set OC_EXE_PATH=%~dp0
rem Select a random free port
set LOCAL_PORT=0
set AWS_CLUSTER_ID=%1
set KUBERNETES_MASTER=https://%AWS_CLUSTER_ID%.mdevlab.com:8443
set DOCKER_HOST=tcp://build.mdevlab.com:2375
set DOCKER_REGISTRY=repo.mdevlab.com
set DOCKER_TLS_VERIFY=
set DOCKER_CERT_PATH=
set _OC_USERNAME=Stephen.Swannell
set _OC_PASSWORD=Welcome1
set _OC_NAMESPACE=qaagents
set _MESSAGEGATEWAY_PORT=5050
set PATH=%PATH%;%OC_EXE_PATH%

rem Login to openshift
oc login --server=%KUBERNETES_MASTER% --username=%_OC_USERNAME% --password=%_OC_PASSWORD% --insecure-skip-tls-verify=true

oc project %_OC_NAMESPACE%

for /f "delims= " %%A in ('oc get pods ^| grep messagegateway') do set pod=%%A

echo Got MessageGateway Pod Name as %pod%

echo Forwarding MessageGateway messages to %_MESSAGEGATEWAY_PORT%
oc port-forward %pod% %LOCAL_PORT%:%_MESSAGEGATEWAY_PORT%
endlocal
