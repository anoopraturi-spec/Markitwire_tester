"""mark pascal performance benchmark

This is designed not as a good implementation of the sorting algorithm, but to
thrash local variables and therefore measure local variable access performance.

When initially written:    1m35.050s
After locals optimisation: 1m26.800s
After alloc reduction:     0m47.946s
After loop specialisation: 0m35.642s
run by run_benchmarks.sh:  0m40.340s
"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef="""
name: Benchmarks;1
type: Product Type

function: bubble(numeric(0) n): numeric(0)
{
    numeric(0) data[];
    data.resize n;

    for numeric(0) i := 0; i < n; i := i + 1
    do
        data[i] := n - i;

    boolean sorted := false;

    for numeric(0) i := n - 1; i > 0 and not sorted; i := i - 1
    do
    begin
        sorted := true;
        for numeric(0) j := 1; j <= i; j := j + 1
        do
            if data[j - 1] > data[j]
            then
            begin
                numeric(0) tmp := data[j];
                data[j]        := data[j - 1];
                data[j - 1]    := tmp;
                sorted         := false;
            end;
    end;
    true
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'bubble(10000)')
