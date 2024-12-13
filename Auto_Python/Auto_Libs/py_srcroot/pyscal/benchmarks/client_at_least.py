"""mark pascal performance benchmark

Test ClientAtLeast() calls being elided at compile time.

When initially written:   0m10.874s
After optimisation:       0m03.597s
run by run_benchmarks.sh: 0m04.170s
"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

! Actual code from the templates
function: ClientAtLeast( string major; string minor; string build ) : boolean
{
    $USER == "<system>" or ServerFunction("ClientAtLeast", true, major, minor, build)
}

function: StringIsOnlyLegacy(string str; string only) : boolean
{
    true
}
function: StringIsOnlyNew(string str; string only) : boolean
{
    IsStrOnly(str, only)
}
function: StringIsOnly(string str; string only) : boolean
{
    if (ClientAtLeast(9,3,163729) and not ClientAtLeast(9,4,1)) or ClientAtLeast(10,0,163658) then StringIsOnlyNew(str, only) else StringIsOnlyLegacy(str, only)
}

function: testClientAtLeast(string s): string
{
    for numeric(0) i := 0; i <= 1000000; i := i + 1 do
    begin
        StringIsOnly(s, s)
    end;
    "nothing"
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testClientAtLeast("foobar")')
