"""mark pascal performance benchmark

This tests the performance of switch statements where all the labels
are constants strings.

When initially written:   0m27.615s
After ConstSwitch:        0m13.467s
After alloc reduction:    0m05.049s
run by run_benchmarks.sh: 0m04.951s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: literalSwitch(string s): string
{
    for numeric(0) i := 0; i <= 10000000; i := i + 1 do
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
        end
    end;

    "nothing"
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'literalSwitch("ZAR-JIBAR-SAFEX")')
