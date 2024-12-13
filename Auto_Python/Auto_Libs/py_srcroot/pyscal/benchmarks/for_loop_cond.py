"""mark pascal performance benchmark

Test for loop specialisation for comparisons with extra conditions

When initially written:    0m17.360s
After loop specialisation: 0m02.892s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: testForLoop(): numeric(0)
{
    boolean done := false;
    numeric(0) n := 100000000;
    for numeric(0) i := 0; i <= n and not done; i := i + 1 do
    begin
        null
    end;
    0
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testForLoop()')
