"""mark pascal performance benchmark

This test is designed to call functions with no arguments or local variables.
Stack creation for such function calls is now deferred until required, so
for many common calls in the templates we can avoid creating stack frames
altogether. Previously this stack deferrement was only applied to the inital
frame of the expression.

run by run_benchmarks.sh: 0m38.760s
"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef="""\
name: Benchmarks;1
type: Product Type

function: noargsbase(): boolean
{
    true
}

function: noargs(): boolean
{
    noargsbase() and noargsbase()
}

function: callFuncs(): boolean
{
    boolean ret := true;
    for numeric(0) i := 0; i <= 10000000; i := i + 1 do
        ret := noargs() and noargs() and noargs() and noargs();
    ret
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'callFuncs()')
