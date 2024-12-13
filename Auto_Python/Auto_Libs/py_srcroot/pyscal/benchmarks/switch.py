"""mark pascal performance benchmark

Test switch statements that can't be optimised to a map. Have made
Match method none virtual, moved it to CaseNode and removed some
dynamic casts. Small but measurable improvement.

When initially written:   6m35.198s
After alloc reduction:    3m30.028s
Further pooscal tuning:   1m36.168s
run by run_benchmarks.sh: 0m11.308s (cur down iterations)

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: simpleSwitch(string s): string
{
    for numeric(0) i := 0; i <= 5000000; i := i + 1 do
    begin
        switch s
            case "AUD-BBR-BBSW":                        "AUSY"
            case "AUD-LIBOR-BBA":                       "GBLO"
            case "CAD-BA-CDOR":                         "CATO"
            case "CAD-LIBOR-BBA":                       "GBLO"
            case "CHF-LIBOR-BBA":                       "GBLO"
            case "CHF-TOIS-OIS-COMPOUND":               "CHZU"
            case "CZK-PRIBOR-PRBO":                     "CZPR"
            case "DKK-CIBOR-DKNA13":                    "DKCO"
            case "DKK-CIBOR2-DKNA13":                   "DKCO"
            case "EUR-EONIA-OIS-COMPOUND":              "EUTA"
            case "EUR-LIBOR-BBA":                       "EUTA"
            case "EUR-EURIBOR-Reuters":                 "EUTA"
            case "EUR-EURIBOR-Telerate":                "EUTA"
            case "GBP-LIBOR-BBA":                       "GBLO"
            case "GBP-WMBA-SONIA-COMPOUND":             "GBLO"
            case "HKD-HIBOR-HIBOR=":                    "HKHK"
            case "HKD-HIBOR-HKAB":                      "HKHK"
            case "HKD-HIBOR-ISDC":                      "HKHK"
            case "HUF-BUBOR-Reuters":                   "HUBU"
            case "JPY-LIBOR-BBA":                       "GBLO"
            case "NOK-NIBOR-NIBR":                      "NOOS"
            case "NZD-BBR-FRA":                         "NZWE"
            case "NZD-BBR-Telerate":                    "NZWE"
            case "SEK-STIBOR-SIDE":                     "SEST"
            case "SGD-SOR-Reuters":                     "SGSI"
            case "USD-Federal Funds-H.15-OIS-COMPOUND": "USNY"
            case "USD-LIBOR-BBA":                       "GBLO"
            case "PLN-WIBOR-WIBO":                      "PLWA"
            case "PLZ-WIBOR-WIBO":                      "PLWA"
            case "ZAR-JIBAR-SAFEX":                     "ZAJO"
            case "not" + "const":                       "never"
        end
    end;
    "nothing"
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'simpleSwitch("eany")')
