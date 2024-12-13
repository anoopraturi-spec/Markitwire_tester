search_data = {}

entity_type = "CDS Index Data"
searchProcedure = "SWise_ops.open_matching_cur"
search_parameters = {
        "Source": "RED Index",
        "Index Std ID": "2I65BRAE0",
        "Index Annex Date": "08 Apr 2005",
        "Index Name": "Dow Jones CDX.NA.HY.4-V1",
        "Index Term": "5Y",
}
results = {
        "Docs Type": "CDX NA",
        "Docs Type External Name": "CDX.NA",
        "Index Name": "Dow Jones CDX.NA.HY.4-V1",
        "Index ID": "2I65BRAE02005-04-08",
        "Index Std ID": "2I65BRAE0",
        "Index Currency": "USD",
        "Index Fixed Rate": "3.6",
        "Index Category": "CDX NA",
        "Index Family": "CDX",
        "Index Annex Date": "08/04/2005 00:00:00",
        "Index Effective Date": "14/04/2005 00:00:00",
        "Index Maturity Date": "20/06/2010 00:00:00",
        "Index Series": "4",
        "Index Term": "5Y",
        "Index Version": "1",
        "Ref Ent Name": "",
        "RE/RO Pair Std ID": "",
        "Ref Obl Coupon": "",
        "Ref Obl ISIN": "",
        "Ref Obl Maturity": "",
        "Ref Obl CUSIP": "",
        "Index Member Weighting": "",
        "Index Is Trancheable": "T",
        "First Payment Date": "20/06/2005 00:00:00",
        "Payment Frequency": "3M",
        "Source": "RED Index",
}
search_data[(searchProcedure, tuple(sorted(search_parameters.items())))] = (entity_type, results)
