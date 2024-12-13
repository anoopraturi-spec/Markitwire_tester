#!/bin/bash

timestamp=$(date -d "today" +"%d_%m_%Y-%H_%M_%S")
QA_TEST_SUMMARY=${bamboo_agentWorkingDirectory}/${bamboo_buildKey}/${bamboo_buildNumber}/summary
echo "Making report summary store at: ${QA_TEST_SUMMARY}"
mkdir -p $QA_TEST_SUMMARY
test_summary_file=${timestamp}"_componentfunctioncoverage.html"
echo "Report summary file set to: ${test_summary_file}"
chmod 777 ${QA_TEST_SUMMARY}
touch ${QA_TEST_SUMMARY}/${test_summary_file}

report_generator=${QA_TEST_SRC}/platform_unification/reports/gen_report_from_pickles.py
echo "Report generator script set to: ${report_generator}"
report_args="--report_type=ComponentFunctionCoverage --report_file=${QA_TEST_SUMMARY}/${test_summary_file}"
echo "python $report_generator $report_args"
python $report_generator $report_args
