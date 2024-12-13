"""mark pascal performance benchmark

Iterative version of fib_recursive, for comparison.
With no-alloc numeric PDF::Values and foor loop specialisation,
this shows how much faster iteration is over recursion.

run by run_benchmarks.sh:  0m2.931s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef="""\
name: Benchmarks;1
type: Product Type

function: fibIt(numeric(0) n): numeric(0)
{
    switch n
    case 0: 0
    case 1: 1
    default:
        begin
            numeric(0) fibNMinus1 := 0;
            numeric(0) fibN       := 1;
            for numeric(0) i := 2; i <= n; i := i + 1
            do
            begin
                numeric(0) tmp := fibN;
                fibN           := fibN + fibNMinus1;
                fibNMinus1     := tmp;
            end;
            fibN
        end
    end
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'fibIt(1000)')
