#!/bin/bash

# QA_TEST_SRC points to /test_fw/Auto_Python/KeywordTest
echo "QA_TEST_SRC located at ${QA_TEST_SRC}"

# PYTHONPATH points to /test_fw/Auto_Python/KeywordTest
export AUTOPYTHON_NOSTDOUT=True
timestamp=$(date -d "today" +"%d_%m_%Y-%H_%M_%S")

# Test Result XUnit format
export QA_TEST_RESULTS=${bamboo_agentWorkingDirectory}/${bamboo_buildKey}/${bamboo_buildNumber}/results
mkdir -p $QA_TEST_RESULTS
test_result_file=${timestamp}"_testresults.xml"
echo "logging test results to: ${QA_TEST_RESULTS}/$test_result_file"

# Test Result Pickle format
export QA_TEST_REPORTS=${bamboo_agentWorkingDirectory}/${bamboo_buildKey}/${bamboo_buildNumber}/reports
mkdir -p $QA_TEST_REPORTS
test_coverage_file=${timestamp}"_testattributes.pickle"
echo "logging test reports to: ${QA_TEST_REPORTS}/$test_coverage_file"

# Test Debug Logs
export QA_DEBUG_LOG_PATH=${bamboo_agentWorkingDirectory}/${bamboo_buildKey}/${bamboo_buildNumber}/logs
mkdir -p $QA_DEBUG_LOG_PATH
echo "logging test debug logs to: ${QA_DEBUG_LOG_PATH}"

# Execute tests
testset=${QA_TEST_SRC}/platform_unification/system/functionality/BilateralMatchingNewTrade/testsets/messagesubmission_mcpd378_fxnondeliverablebarrieroption.py
add_xunit="--with-xunit --xunit-file=${QA_TEST_RESULTS}/$test_result_file"
add_coverage="--report-type=TestCoverage --report-file=${QA_TEST_REPORTS}/${test_coverage_file}"
echo python $testset $add_xunit $add_coverage
python $testset $add_xunit $add_coverage