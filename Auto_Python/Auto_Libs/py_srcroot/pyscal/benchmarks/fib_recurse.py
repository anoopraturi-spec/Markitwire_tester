"""mark pascal performance benchmark

This is designed to push and pop many stack frames and therefore measure
stack allocation performance. This is not representative of typical pooscal
expressions though, see nested_funcs.py for details.

run by run_benchmarks.sh:  0m18.926s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef="""\
name: Benchmarks;1
type: Product Type

function: fibRec(numeric(0) n): numeric(0)
{
    switch n
    case 0: 0
    case 1: 1
    default: fibRec(n - 2) + fibRec(n - 1)
    end
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'fibRec(35)')
