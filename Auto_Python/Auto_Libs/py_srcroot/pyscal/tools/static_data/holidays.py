"""Generate holiday calendars/currency holidays from the database holidays.
the resulting data is imported into pyscal to remove the dependency on the DB"""

import _pyscal
import pyscal

if __name__ == "__main__":

    dbUpdates = False
    ef = _pyscal.ServerEntityFactory(_pyscal.RunFromDefault, dbUpdates)
    etf = ef.GetTypeFactory()
    centres = [c for c in  etf.GetHolidayCentreList()]
    with open(pyscal.static_data.srcroot + 'py_srcroot/pyscal/static/holidays.txt', 'w') as f:
        f.write('\n'.join(['%s,%s' % (c, etf.GetSerialisedEntries(c)) for c in centres]))
        f.close()

    ccy_info = [c for c in etf.GetCurrencyHolidayCentreList()]
    with open(pyscal.static_data.srcroot + 'py_srcroot/pyscal/static/ccy_holidays.txt', 'w') as f:
        f.write('\n'.join([','.join(ccy_info[i:i+3]) for i in range(0, len(ccy_info), 3)]))
        f.close()

