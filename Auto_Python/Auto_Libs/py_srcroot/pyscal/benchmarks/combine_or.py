"""mark pascal performance benchmark

Test for combining logical-or'd comparisons

When initially written: 0m22.060s
After combining:        0m12.297s

The equivilent case of logical and and not equals is improved identically.
"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

string: Dummy
{
    prompt: Unused
}

function: testCombineOr(): numeric(0)
{
    numeric(0) n := 50000000;
    for numeric(0) i := 0; i <= n; i := i + 1 do
    begin
        {Dummy} == "Bar" or {Dummy} == "Baz"
    end;
    0
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testCombineOr()')
