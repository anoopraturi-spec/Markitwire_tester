"""mark pascal performance benchmark

Test for functions returning bool

When initially written:             0m24.029s
After function return optimisation: 0m16.003s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: returnTrue(): boolean
{
    true
}

function: testBoolFunc(): numeric(0)
{
    numeric(0) n := 50000000;
    numeric(0) count := 0;
    for numeric(0) i := 0; i <= n; i := i + 1 do
    begin
        if returnTrue() then
            count := count + 1
    end;
    0
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testBoolFunc()')
