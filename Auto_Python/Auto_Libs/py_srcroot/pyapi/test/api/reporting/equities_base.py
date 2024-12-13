"""Utilities for testing Equities reporting."""

from reporting_base import ReportingBase, DF, ESMA, JFSA, HKMA

class EquitiesReportingBase(ReportingBase):

    def hackConfSWDML(self, who, dvh, swdml, venues=[ESMA, HKMA, JFSA, DF]):
        filtered = [v for v in venues if v != HKMA]
        return super(EquitiesReportingBase, self).hackConfSWDML(who, dvh, swdml, filtered)

