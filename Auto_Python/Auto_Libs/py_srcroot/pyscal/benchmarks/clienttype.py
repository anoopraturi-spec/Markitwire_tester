"""mark pascal performance benchmark

Test for inlining ClientType()/ListContains() on static strings.

When initially written:        0m06.753s
After ClientType inlining:     0m06.577s
After ListContains() inlining: 0m01.940s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: testClientType(): numeric(0)
{
    numeric(0) n := 50000000;
    for numeric(0) i := 0; i <= n; i := i + 1 do
    begin
        not ListContains("Trader;End User", ClientType())
    end;
    0
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testClientType()')
