"""mark pascal performance benchmark

Test FormatDate() with a fixed YYYY-MM-DD string as used everywhere in SWML generation.

When initially written:      1m32.463s
After specialisation:        0m04.333s
After for loop optimisation: 0m02.835s
run by run_benchmarks.sh:    0m5.077s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: testFormat(datetime d): string
{
    for numeric(0) i := 0; i <= 10000000; i := i + 1 do
    begin
        FormatDateTime(d, '%Y-%m-%d')
    end;
    "nothing"
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testFormat(Today())')
