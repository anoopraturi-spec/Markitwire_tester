"""mark pascal performance benchmark

Test optimisation of function calls for functions that have no parameters.
We now defer creating a stack for such functions untill they declare locals,
which allows us to avoid pushing a stack at all when they have none.

When initially written:     0m28.158s
After nodecls optimisation: 0m23.068s
run by run_benchmarks.sh:   0m25.198s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: API_IsSingleCurrencyInterestRateSwap() : boolean
{
    true
}

function: testNoDecls(): boolean
{
    for numeric(0) i := 0; i <= 100000000; i := i + 1 do
    begin
        API_IsSingleCurrencyInterestRateSwap();
    end;
    true
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'testNoDecls()')
