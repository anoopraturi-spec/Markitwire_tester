"""mark pascal performance benchmark

Implementation of literal string switch using ListDescription to
compare with old and optimised code.

When first written:       3m52.734s
After alloc reduction:    1m35.825s
After list to switch:     0m04.210s
run by run_benchmarks.sh: 0m4.971s

"""

from benchmark import Run

entityTypeName = 'Benchmarks;1'
entityTypeDef = """\
name: Benchmarks;1
type: Product Type

function: listDescSwitch(string s): string
{
    for numeric(0) i := 0; i <= 10000000; i := i + 1 do
    begin
        ListDescription("AUD-BBR-BBSW::AUSY;AUD-LIBOR-BBA::GBLO;CAD-BA-CDOR::CATO;CAD-LIBOR-BBA::GBLO;
                         CHF-LIBOR-BBA::GBLO;CHF-TOIS-OIS-COMPOUND::CHZU;CZK-PRIBOR-PRBO::CZPR;
                         DKK-CIBOR-DKNA13::DKCO;DKK-CIBOR2-DKNA13::DKCO;EUR-EONIA-OIS-COMPOUND::EUTA;
                         EUR-LIBOR-BBA::EUTA;EUR-EURIBOR-Reuters::EUTA;EUR-EURIBOR-Telerate::EUTA;
                         GBP-LIBOR-BBA::GBLO;GBP-WMBA-SONIA-COMPOUND::GBLO;HKD-HIBOR-HIBOR=::HKHK;
                         HKD-HIBOR-HKAB::HKHK;HKD-HIBOR-ISDC::HKHK;HUF-BUBOR-Reuters::HUBU;
                         JPY-LIBOR-BBA::GBLO;NOK-NIBOR-NIBR::NOOS;NZD-BBR-FRA::NZWE;NZD-BBR-Telerate::NZWE;
                         SEK-STIBOR-SIDE::SEST;SGD-SOR-Reuters::SGSI;USD-Federal Funds-H.15-OIS-COMPOUND::USNY;
                         USD-LIBOR-BBA::GBLO;PLN-WIBOR-WIBO::PLWA;PLZ-WIBOR-WIBO::PLWA;ZAR-JIBAR-SAFEX::ZAJO",
                         s)
    end;
    "nothing"
}
"""

if __name__ == "__main__":
    Run(entityTypeName, entityTypeDef, 'listDescSwitch("ZAR-JIBAR-SAFEX")')
