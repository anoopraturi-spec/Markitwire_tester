"""mark pascal performance benchmark

Test $USER ==/!= "<system>" checks being elided at compile time.

When initially written:   0m10.874s
After optimisation:       0m01.818s
run by run_benchmarks.sh: 0m03.139s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: testClientAtLeast(string s): string
{
    for numeric(0) i := 0; i <= 10000000; i := i + 1 do
    begin
        $USER == "<system>" or $USER <> "<system>"
    end;
    "nothing"
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testClientAtLeast("foobar")')
