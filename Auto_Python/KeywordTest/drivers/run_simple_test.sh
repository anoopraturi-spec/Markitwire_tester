#!/usr/bin/env bash

# QA_TEST_SRC points to /test_fw/testing/MarkitWire_QTP/Auto_Python/KeywordTest

while getopts ":t:" opt; do
  case $opt in
    t) test_src="$OPTARG"
	;;
	\?) echo "Invalid option -$OPTARG" >&2
	;;
  esac
done

# The nose_driver script allows nose to be run within a python script so we can add extra arguments and plugins
nose_driver_script=${QA_TEST_SRC}/drivers/nose_driver_script.py

# Configure test result dir on agent
timestamp=$(date -d "today" +"%d_%m_%Y-%H_%M_%S")
test_result_dir=${bamboo_agentWorkingDirectory}/${bamboo_buildKey}/results
test_result_file=${timestamp}"_testresults.xml"
mkdir -p $test_result_dir

# Execute tests
add_xunit="--with-xunit --xunit-file=$test_result_dir/$test_result_file"
exec_args="${add_xunit} "

python $nose_driver_script ${QA_TEST_SRC}${test_src} ${exec_args}