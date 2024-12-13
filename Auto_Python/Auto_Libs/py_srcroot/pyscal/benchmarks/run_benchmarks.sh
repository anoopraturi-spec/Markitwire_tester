#!/bin/sh

# Run all benchmarks ${execcount} times each and print timings. Run from {srcroot}.
# Usage: py_srcroot/pyscal/benchmarks/run_benchmarks.sh /path/to/runpy.sh
#
# Timings seems to be a little slower when run this way, but more consistent.
# For updating timings, use the best time printed for each benchmark.

execcount=5
runpy=$1

TIMEFORMAT="%U"
export TIMEFORMAT

run(){
    script=$1
    usertime=$({ time $runpy $script; } 2>&1)
    echo "$1: ${usertime}s"
}

ls py_srcroot/pyscal/benchmarks/*.py | egrep -v '__init__.py|benchmark.py' | while read pyfile
do
    for i in `seq $execcount`; do
        run $pyfile
    done
done

