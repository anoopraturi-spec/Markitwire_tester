#!/bin/bash

export LOCAL_PORT=0
SCRIPTDIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
echo ${SCRIPTDIR}

export _OC_NAMESPACE=mcp-u1-qainfra
export KUBERNETES_MASTER=https://ose-lon6-master.markit.partners
export _OC_USERNAME=***USERNAME***
export _OC_PASSWORD=***PASSWORD***
export DOCKER_HOST=tcp://build.mdevlab.com:2375
export DOCKER_REGISTRY=repo.mdevlab.com
export DOCKER_TLS_VERIFY=
export DOCKER_CERT_PATH=
export _REDIS_PORT=6379

# Login to openshift
${SCRIPTDIR}/oc login --server=${KUBERNETES_MASTER} --username=${_OC_USERNAME} --password=${_OC_PASSWORD} --insecure-skip-tls-verify=true

echo Connecting to oc namespace ${_OC_NAMESPACE}
${SCRIPTDIR}/oc project ${_OC_NAMESPACE}

POD=$(${SCRIPTDIR}/oc get pods | grep qa-redis | cut -d" " -f1)

echo Got QARedis Pod Name as ${POD}

echo Forwarding Redis communications to %_REDIS_PORT%
${SCRIPTDIR}/oc port-forward ${POD} ${LOCAL_PORT}:${_REDIS_PORT}

