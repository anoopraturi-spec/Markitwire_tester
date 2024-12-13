"""mark pascal performance benchmark

Measure the performance of a switch used to implement ListContains.

When initially written:   0m05.526s
After alloc reduction:    0m05.214s
run by run_benchmarks.sh: 0m04.975s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: test(string s): string
{
    for numeric(0) i := 0; i <= 10000000; i := i + 1 do
    begin
        switch s
            case "AUD-BBR-BBSW",
                 "AUD-LIBOR-BBA",
                 "CAD-BA-CDOR",
                 "CAD-LIBOR-BBA",
                 "CHF-LIBOR-BBA",
                 "CHF-TOIS-OIS-COMPOUND",
                 "CZK-PRIBOR-PRBO",
                 "DKK-CIBOR-DKNA13",
                 "DKK-CIBOR2-DKNA13",
                 "EUR-EONIA-OIS-COMPOUND",
                 "EUR-LIBOR-BBA",
                 "EUR-EURIBOR-Reuters",
                 "EUR-EURIBOR-Telerate",
                 "GBP-LIBOR-BBA",
                 "GBP-WMBA-SONIA-COMPOUND",
                 "HKD-HIBOR-HIBOR=",
                 "HKD-HIBOR-HKAB",
                 "HKD-HIBOR-ISDC",
                 "HUF-BUBOR-Reuters",
                 "JPY-LIBOR-BBA",
                 "NOK-NIBOR-NIBR",
                 "NZD-BBR-FRA",
                 "NZD-BBR-Telerate",
                 "SEK-STIBOR-SIDE",
                 "SGD-SOR-Reuters",
                 "USD-Federal Funds-H.15-OIS-COMPOUND",
                 "USD-LIBOR-BBA",
                 "PLN-WIBOR-WIBO",
                 "PLZ-WIBOR-WIBO",
                 "ZAR-JIBAR-SAFEX": true
        end
    end;

    "nothing"
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'test("ZAR-JIBAR-SAFEX")')
