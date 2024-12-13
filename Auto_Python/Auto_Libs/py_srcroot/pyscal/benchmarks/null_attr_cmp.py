"""mark pascal performance benchmark

Test for comparing attrs to null

When initially written: 0m11.971s
After combining:        0m05.535s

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

function: testCompareToNull(): numeric(0)
{
    numeric(0) n := 50000000;
    for numeric(0) i := 0; i <= n; i := i + 1 do
    begin
        {Dummy} == null
    end;
    0
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testCompareToNull()')
