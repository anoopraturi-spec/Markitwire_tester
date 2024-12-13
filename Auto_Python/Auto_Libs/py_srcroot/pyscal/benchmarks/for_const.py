"""mark pascal performance benchmark

Test for loop specialisation for integer loops comparing against constants.

When initially written:    0m13.976s
After loop specialisation: 0m01.689s
run by run_benchmarks.sh:  0m03.944s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: testForLoop(): numeric(0)
{
    for numeric(0) i := 0; i <= 100000000; i := i + 1 do
    begin
        null
    end;
    0
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testForLoop()')
