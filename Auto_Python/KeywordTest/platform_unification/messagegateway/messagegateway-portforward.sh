#!/bin/bash

export LOCAL_PORT=0
SCRIPTDIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
echo ${SCRIPTDIR}

export AWS_CLUSTER_ID=$1
export KUBERNETES_MASTER=https://${AWS_CLUSTER_ID}.mdevlab.com:8443
export DOCKER_HOST=tcp://build.mdevlab.com:2375
export DOCKER_REGISTRY=repo.mdevlab.com
export DOCKER_TLS_VERIFY=
export DOCKER_CERT_PATH=
export _OC_USERNAME=Stephen.Swannell
export _OC_PASSWORD=Welcome1
export _OC_NAMESPACE=qaagents
export _MESSAGEGATEWAY_PORT=5050

# Login to openshift
${SCRIPTDIR}/oc login --server=${KUBERNETES_MASTER} --username=${_OC_USERNAME} --password=${_OC_PASSWORD} --insecure-skip-tls-verify=true

${SCRIPTDIR}/oc project ${_OC_NAMESPACE}

POD=$(${SCRIPTDIR}/oc get pods | grep messagegateway | cut -d" " -f1)

echo Got MessageGateway Pod Name as ${POD}

echo Forwarding MessageGateway messages to ${_MESSAGEGATEWAY_PORT}
${SCRIPTDIR}/oc port-forward ${POD} ${LOCAL_PORT}:${_MESSAGEGATEWAY_PORT}

