#!/bin/bash

# QA_TEST_SRC points to /test_fw/Auto_Python/KeywordTest
# PYTHONPATH points to /test_fw/Auto_Python/KeywordTest
export AUTOPYTHON_NOSTDOUT=True
export QA_XML_VALIDATION_ON=False
export QA_DB_RAW_PERSISTENCE_ON=False

#Arguments
# t - Python tests that need to be executed as per the desired filter
# a - type of filter to be applied on the test source.
# r - Report type. Can be TraceabilityMatrix, ComponentCoverage, TestCoverage, ComponentFunctionalCoverage
# f - output file path for the reports
include_filter='--filter-tests'
blank=""

while getopts ":t:a:r:f:" opt; do
  case $opt in
    t) test_src="$OPTARG"
	;;
	a) filter="$OPTARG"
	;;
	r) report_type=${OPTARG:-$report}
	;;
	f) report_file="$OPTARG"
	;;
	*) echo "Invalid option -$OPTARG" >&2
	;;
  esac
done

# default report_type to TestCoverage
if [ "${report_type}" = "${blank}" ]
then
	report_type='TestCoverage'
fi

# apply filter selector if a filter is supplied
if [ "${filter}" != "${blank}" ]
then 
	filter2="${include_filter} ${filter}"
fi

#debug
#bamboo_agentWorkingDirectory=/tmp
#bamboo_buildKey=ALPHA-CMP
#bamboo_buildNumber=0
#bamboo_agentId=111111
#test_src=/platform_unification/reports/test_component_details.py
#echo "using test src: $test_src"

# The nose_driver script allows nose to be run within a python script so we can add extra arguments and plugins
nose_driver_script=${QA_TEST_SRC}/drivers/nose_driver_script.py

# Configure test result dir on agent
timestamp=$(date -d "today" +"%d_%m_%Y-%H_%M_%S")
export QA_TEST_RESULTS=${bamboo_agentWorkingDirectory}/${bamboo_buildKey}/${bamboo_buildNumber}/results
export QA_TEST_REPORTS=${bamboo_agentWorkingDirectory}/${bamboo_buildKey}/${bamboo_buildNumber}/reports
export QA_DEBUG_LOG_PATH=${bamboo_agentWorkingDirectory}/${bamboo_buildKey}/${bamboo_buildNumber}/logs

mkdir -p $QA_TEST_RESULTS
mkdir -p $QA_TEST_REPORTS
mkdir -p $QA_DEBUG_LOG_PATH

test_result_file=${timestamp}"_testresults.xml"
test_coverage_file=${timestamp}"_testattributes.pickle"

echo "logging test results to: ${QA_TEST_RESULTS}/$test_result_file"
echo "logging test reports to: ${QA_TEST_REPORTS}/$test_coverage_file"
echo "logging test debug logs to: ${QA_DEBUG_LOG_PATH}"

# Debug stuff
mkdir -p ${BAMBOO_AGENT_HOME}/tmp

# Execute tests
add_xunit="--with-xunit --xunit-file=${QA_TEST_RESULTS}/$test_result_file"

if [ "${report_type}" != "${blank}" ]; then
	add_testcoverage="--report-type=$report_type --report-file=${QA_TEST_REPORTS}/${test_coverage_file}"
else
	add_testcoverage=""
fi

exec_args="${add_xunit} "
echo "Adding test coverage report"
exec_args="${exec_args} ${add_testcoverage}"

python $nose_driver_script ${QA_TEST_SRC}${test_src} ${filter2} $exec_args