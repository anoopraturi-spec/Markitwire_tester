"""mark pascal performance benchmark

Test constant folding for integers

When initially written:    0m24.632s
After constant folding:    0m08.096s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: testIntFolding(): numeric(0)
{
    numeric(0) ret := 0;
    numeric(0) n := 100000000;
    for numeric(0) i := 0; i <= n; i := i + 1 do
    begin
        ret := 1 + 1 + 1 + 1
    end;
    0
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testIntFolding()')
