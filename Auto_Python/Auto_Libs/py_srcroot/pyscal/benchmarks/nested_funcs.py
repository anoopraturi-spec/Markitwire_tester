"""mark pascal performance benchmark

This test is designed to call nested functions repeatedly to determine the
real world behaviour of creating and destroying stack frames.

We use both string and numeric arguments, as strings are more common
and locals with string values require memory allocations while numeric/bool
do not (due to previous PDF::Value optimisations).

Finally we use local variables in each nested function as without them we
are pushing/popping empty stack frames which hides the effect of local copying.

We observe for fib.py that pushing many stack frames causes frames and their
locals to be copied, however in real world pooscal expressions the stack is
rarely more than 8 function calls deep so this copying is usually avoided.

Testing of the maximum stack size on an api test run shows a maximum of 12
stack frames and 29 locals used by expressions. The resizing and copying
avoidance code in expression context is now tuned to these values, i.e. the
stack will never resize and locals only once at most.

When initially written:   0m14.815s
After alloc reduction:    0m08.808s
run by run_benchmarks.sh: 0m10.612s

"""

from benchmark import Run

def gen_func(n):
    return """
function: base%d(numeric(0) n; string value): string
{
    boolean x3;
    string x2;
    numeric(0) x := n = 1;
    x2 := base%d(n, value);
    x2 := base%d(n, value);
    x3 := (if x == 3 then true else false);
    x2
}
""" % (n, n-1, n-1)

entityTypeName = 'Benchmarks;1'
entityTypeDef="""\
name: Benchmarks;1
type: Product Type

function: base1(numeric(0) n; string value): string
{
    boolean x3;
    string x2;
    numeric(0) x := n = 1;
    x2 := value + "1";
    x3 := (if x == 3 then true else false);
    x2
}

function: base2(numeric(0) n; string value): string
{
    boolean x3;
    string x2;
    numeric(0) x := n = 1;
    x2 := base1(n, value) + base1(n, value);
    boolean x3 := (if x == 3 then true else false);
    x2
}
""" + gen_func(3) + gen_func(4) + gen_func(5) + gen_func(6) + gen_func(7) + """

function: call_it(numeric(0) n; string value): string
{
    boolean x3;
    string x2;
    numeric(0) x := n = 1;

    for numeric(0) i := 2; i <= n; i := i + 1
    do
    begin
        base6(i, "foo")
    end;
    ""
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'call_it(100000, "foo")')
