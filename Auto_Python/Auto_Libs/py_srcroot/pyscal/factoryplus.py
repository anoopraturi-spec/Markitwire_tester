import pyscal
import _pyscal
import pyscal.util
import pyscal.searches

import datetime

savedSearches = {
("SWise_ops.open_matching_cur", "RED Index", "5C769NAC3", "", "", "5Y", ) : {"Docs Type": "", "Docs Type External Name": "", "Index Name": "iTraxx SovX CEEMEA Series 3 Version 1", "Index ID": "5C769NAC32010-01-18", "Index Std ID": "5C769NAC3", "Index Currency": "USD", "Index Fixed Rate": "1", "Index Category": "iTraxx SovX", "Index Family": "ITRAXX-SOVX", "Index Annex Date": "18/01/2010 00:00:00", "Index Effective Date": "20/01/2010 00:00:00", "Index Maturity Date": "20/06/2015 00:00:00", "Index Series": "3", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "F", "First Payment Date": "21/06/2010 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "5C769NAC3", "18 Jan 2010", "iTraxx SovX CEEMEA Series 3 Version 1", "5Y", ) : {"Docs Type": "", "Docs Type External Name": "", "Index Name": "iTraxx SovX CEEMEA Series 3 Version 1", "Index ID": "5C769NAC32010-01-18", "Index Std ID": "5C769NAC3", "Index Currency": "USD", "Index Fixed Rate": "1", "Index Category": "iTraxx SovX", "Index Family": "ITRAXX-SOVX", "Index Annex Date": "18/01/2010 00:00:00", "Index Effective Date": "20/01/2010 00:00:00", "Index Maturity Date": "20/06/2015 00:00:00", "Index Series": "3", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "F", "First Payment Date": "21/06/2010 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "5F199GCQ8", "", "", "5Y", ) : {"Docs Type": "", "Docs Type External Name": "", "Index Name": "LCDX.NA Series 13 Version 1", "Index ID": "5F199GCQ82009-10-05", "Index Std ID": "5F199GCQ8", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "LCDX", "Index Family": "LCDX.NA", "Index Annex Date": "05/10/2009 00:00:00", "Index Effective Date": "05/10/2009 00:00:00", "Index Maturity Date": "20/12/2014 00:00:00", "Index Series": "13", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "5F199GCQ8", "05 Oct 2009", "LCDX.NA Series 13 Version 1", "5Y", ) : {"Docs Type": "", "Docs Type External Name": "", "Index Name": "LCDX.NA Series 13 Version 1", "Index ID": "5F199GCQ82009-10-05", "Index Std ID": "5F199GCQ8", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "LCDX", "Index Family": "LCDX.NA", "Index Annex Date": "05/10/2009 00:00:00", "Index Effective Date": "05/10/2009 00:00:00", "Index Maturity Date": "20/12/2014 00:00:00", "Index Series": "13", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BRBJ8", "01 Apr 2008", "CDX.NA.HY.10-V1", "10Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.HY.10-V1", "Index ID": "2I65BRBJ82008-04-01", "Index Std ID": "2I65BRBJ8", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "01/04/2008 00:00:00", "Index Effective Date": "28/03/2008 00:00:00", "Index Maturity Date": "20/06/2018 00:00:00", "Index Series": "10", "Index Term": "10Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2008 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BRBJ8", "01 Apr 2008", "CDX.NA.HY.10-V1", "10Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.HY.10-V1", "Index ID": "2I65BRBJ82008-04-01", "Index Std ID": "2I65BRBJ8", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "01/04/2008 00:00:00", "Index Effective Date": "28/03/2008 00:00:00", "Index Maturity Date": "20/06/2018 00:00:00", "Index Series": "10", "Index Term": "10Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2008 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BRHG8", "06 Jul 2009", "CDX.NA.HY.12", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.HY.12", "Index ID": "2I65BRHG82009-07-06", "Index Std ID": "2I65BRHG8", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "06/07/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "12", "Index Term": "5Y", "Index Version": "8", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BRHG8", "06 Jul 2009", "CDX.NA.HY.12", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.HY.12", "Index ID": "2I65BRHG82009-07-06", "Index Std ID": "2I65BRHG8", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "06/07/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "12", "Index Term": "5Y", "Index Version": "8", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BYBN4", "20 Mar 2009", "CDX.NA.IG.12", "10Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.IG.12", "Index ID": "2I65BYBN42009-03-20", "Index Std ID": "2I65BYBN4", "Index Currency": "USD", "Index Fixed Rate": "1", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2019 00:00:00", "Index Series": "12", "Index Term": "10Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BYBN4", "20 Mar 2009", "CDX.NA.IG.12", "10Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.IG.12", "Index ID": "2I65BYBN42009-03-20", "Index Std ID": "2I65BYBN4", "Index Currency": "USD", "Index Fixed Rate": "1", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2019 00:00:00", "Index Series": "12", "Index Term": "10Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65B3BD4", "20 Mar 2009", "CDX.NA.IG.HVOL.12", "7Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.IG.HVOL.12", "Index ID": "2I65B3BD42009-03-20", "Index Std ID": "2I65B3BD4", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2016 00:00:00", "Index Series": "12", "Index Term": "7Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65B3BD4", "20 Mar 2009", "CDX.NA.IG.HVOL.12", "7Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.IG.HVOL.12", "Index ID": "2I65B3BD42009-03-20", "Index Std ID": "2I65B3BD4", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2016 00:00:00", "Index Series": "12", "Index Term": "7Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667LAK2", "17 Mar 2009", "iTraxx Europe HiVol Series 11 Version 1", "5Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe HiVol Series 11 Version 1", "Index ID": "2I667LAK22009-03-17", "Index Std ID": "2I667LAK2", "Index Currency": "EUR", "Index Fixed Rate": "3.75", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "17/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "11", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667LAK2", "17 Mar 2009", "iTraxx Europe HiVol Series 11 Version 1", "5Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe HiVol Series 11 Version 1", "Index ID": "2I667LAK22009-03-17", "Index Std ID": "2I667LAK2", "Index Currency": "EUR", "Index Fixed Rate": "3.75", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "17/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "11", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I666VAK1", "17 Mar 2009", "iTraxx Europe Series 11 Version 1", "7Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe Series 11 Version 1", "Index ID": "2I666VAK12009-03-17", "Index Std ID": "2I666VAK1", "Index Currency": "EUR", "Index Fixed Rate": "1.7", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "17/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2016 00:00:00", "Index Series": "11", "Index Term": "7Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I666VAK1", "17 Mar 2009", "iTraxx Europe Series 11 Version 1", "7Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe Series 11 Version 1", "Index ID": "2I666VAK12009-03-17", "Index Std ID": "2I666VAK1", "Index Currency": "EUR", "Index Fixed Rate": "1.7", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "17/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2016 00:00:00", "Index Series": "11", "Index Term": "7Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667KAL2", "17 Mar 2009", "iTraxx Europe Crossover Series 11 Version 1", "10Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe Crossover Series 11 Version 1", "Index ID": "2I667KAL22009-03-17", "Index Std ID": "2I667KAL2", "Index Currency": "EUR", "Index Fixed Rate": "8.2", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "17/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2019 00:00:00", "Index Series": "11", "Index Term": "10Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667KAL2", "17 Mar 2009", "iTraxx Europe Crossover Series 11 Version 1", "10Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe Crossover Series 11 Version 1", "Index ID": "2I667KAL22009-03-17", "Index Std ID": "2I667KAL2", "Index Currency": "EUR", "Index Fixed Rate": "8.2", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "17/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2019 00:00:00", "Index Series": "11", "Index Term": "10Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "4ABCAGAC3", "24 Sep 2008", "iTraxx Asia ex-Japan HY Series Number 10 Version 1", "5Y", ) : {"Docs Type": "iTraxx AEJ", "Docs Type External Name": "iTraxx.AEJ", "Index Name": "iTraxx Asia ex-Japan HY Series Number 10 Version 1", "Index ID": "4ABCAGAC32008-09-24", "Index Std ID": "4ABCAGAC3", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "iTraxx AEJ", "Index Family": "ITRAXX-Asian", "Index Annex Date": "24/09/2008 00:00:00", "Index Effective Date": "29/09/2008 00:00:00", "Index Maturity Date": "20/12/2013 00:00:00", "Index Series": "10", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2008 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "4ABCAGAC3", "24 Sep 2008", "iTraxx Asia ex-Japan HY Series Number 10 Version 1", "5Y", ) : {"Docs Type": "iTraxx AEJ", "Docs Type External Name": "iTraxx.AEJ", "Index Name": "iTraxx Asia ex-Japan HY Series Number 10 Version 1", "Index ID": "4ABCAGAC32008-09-24", "Index Std ID": "4ABCAGAC3", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "iTraxx AEJ", "Index Family": "ITRAXX-Asian", "Index Annex Date": "24/09/2008 00:00:00", "Index Effective Date": "29/09/2008 00:00:00", "Index Maturity Date": "20/12/2013 00:00:00", "Index Series": "10", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2008 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BYBN4", "20 Mar 2009", "CDX.NA.IG.12", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.IG.12", "Index ID": "2I65BYBN42009-03-20", "Index Std ID": "2I65BYBN4", "Index Currency": "USD", "Index Fixed Rate": "1", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "12", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BYBN4", "20 Mar 2009", "CDX.NA.IG.12", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.IG.12", "Index ID": "2I65BYBN42009-03-20", "Index Std ID": "2I65BYBN4", "Index Currency": "USD", "Index Fixed Rate": "1", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "12", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BRBG4", "22 Jan 2008", "Dow Jones CDX.NA.HY.7-V2", "3Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "Dow Jones CDX.NA.HY.7-V2", "Index ID": "2I65BRBG42008-01-22", "Index Std ID": "2I65BRBG4", "Index Currency": "USD", "Index Fixed Rate": "3.25", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "22/01/2008 00:00:00", "Index Effective Date": "28/09/2006 00:00:00", "Index Maturity Date": "20/12/2009 00:00:00", "Index Series": "7", "Index Term": "3Y", "Index Version": "2", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2006 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BRBG4", "22 Jan 2008", "Dow Jones CDX.NA.HY.7-V2", "3Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "Dow Jones CDX.NA.HY.7-V2", "Index ID": "2I65BRBG42008-01-22", "Index Std ID": "2I65BRBG4", "Index Currency": "USD", "Index Fixed Rate": "3.25", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "22/01/2008 00:00:00", "Index Effective Date": "28/09/2006 00:00:00", "Index Maturity Date": "20/12/2009 00:00:00", "Index Series": "7", "Index Term": "3Y", "Index Version": "2", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2006 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BRBG4", "", "", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "Dow Jones CDX.NA.HY.7-V2", "Index ID": "2I65BRBG42008-01-22", "Index Std ID": "2I65BRBG4", "Index Currency": "USD", "Index Fixed Rate": "3.25", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "22/01/2008 00:00:00", "Index Effective Date": "28/09/2006 00:00:00", "Index Maturity Date": "20/12/2011 00:00:00", "Index Series": "7", "Index Term": "5Y", "Index Version": "2", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2006 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BRBG4", "22 Jan 2008", "Dow Jones CDX.NA.HY.7-V2", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "Dow Jones CDX.NA.HY.7-V2", "Index ID": "2I65BRBG42008-01-22", "Index Std ID": "2I65BRBG4", "Index Currency": "USD", "Index Fixed Rate": "3.25", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "22/01/2008 00:00:00", "Index Effective Date": "28/09/2006 00:00:00", "Index Maturity Date": "20/12/2011 00:00:00", "Index Series": "7", "Index Term": "5Y", "Index Version": "2", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2006 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BYAB1", "20 Sep 2004", "Dow Jones CDX.NA.IG.3-V1", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "Dow Jones CDX.NA.IG.3-V1", "Index ID": "2I65BYAB12004-09-20", "Index Std ID": "2I65BYAB1", "Index Currency": "USD", "Index Fixed Rate": ".5", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/09/2004 00:00:00", "Index Effective Date": "21/09/2004 00:00:00", "Index Maturity Date": "20/03/2010 00:00:00", "Index Series": "3", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BYAB1", "20 Sep 2004", "Dow Jones CDX.NA.IG.3-V1", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "Dow Jones CDX.NA.IG.3-V1", "Index ID": "2I65BYAB12004-09-20", "Index Std ID": "2I65BYAB1", "Index Currency": "USD", "Index Fixed Rate": ".5", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/09/2004 00:00:00", "Index Effective Date": "21/09/2004 00:00:00", "Index Maturity Date": "20/03/2010 00:00:00", "Index Series": "3", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BYBN4", "20 Mar 2009", "CDX.NA.IG.12", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.IG.12", "Index ID": "2I65BYBN42009-03-20", "Index Std ID": "2I65BYBN4", "Index Currency": "USD", "Index Fixed Rate": "1", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "12", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I65BYBN4", "20 Mar 2009", "CDX.NA.IG.12", "5Y", ) : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "Index Name": "CDX.NA.IG.12", "Index ID": "2I65BYBN42009-03-20", "Index Std ID": "2I65BYBN4", "Index Currency": "USD", "Index Fixed Rate": "1", "Index Category": "CDX NA", "Index Family": "CDX", "Index Annex Date": "20/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "12", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667LAK2", "17 Mar 2009", "iTraxx Europe HiVol Series 11 Version 1", "5Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe HiVol Series 11 Version 1", "Index ID": "2I667LAK22009-03-17", "Index Std ID": "2I667LAK2", "Index Currency": "EUR", "Index Fixed Rate": "3.75", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "17/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "11", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667LAK2", "17 Mar 2009", "iTraxx Europe HiVol Series 11 Version 1", "5Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe HiVol Series 11 Version 1", "Index ID": "2I667LAK22009-03-17", "Index Std ID": "2I667LAK2", "Index Currency": "EUR", "Index Fixed Rate": "3.75", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "17/03/2009 00:00:00", "Index Effective Date": "20/03/2009 00:00:00", "Index Maturity Date": "20/06/2014 00:00:00", "Index Series": "11", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/06/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667IAA1", "24 Jun 2004", "iTraxx Europe TMT Series 1 Version 1", "5Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe TMT Series 1 Version 1", "Index ID": "2I667IAA12004-06-24", "Index Std ID": "2I667IAA1", "Index Currency": "EUR", "Index Fixed Rate": ".45", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "24/06/2004 00:00:00", "Index Effective Date": "22/06/2004 00:00:00", "Index Maturity Date": "20/09/2009 00:00:00", "Index Series": "1", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/09/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667IAA1", "24 Jun 2004", "iTraxx Europe TMT Series 1 Version 1", "5Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe TMT Series 1 Version 1", "Index ID": "2I667IAA12004-06-24", "Index Std ID": "2I667IAA1", "Index Currency": "EUR", "Index Fixed Rate": ".45", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "24/06/2004 00:00:00", "Index Effective Date": "22/06/2004 00:00:00", "Index Maturity Date": "20/09/2009 00:00:00", "Index Series": "1", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/09/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667IAA1", "24 Jun 2004", "iTraxx Europe TMT Series 1 Version 1", "5Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe TMT Series 1 Version 1", "Index ID": "2I667IAA12004-06-24", "Index Std ID": "2I667IAA1", "Index Currency": "EUR", "Index Fixed Rate": ".45", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "24/06/2004 00:00:00", "Index Effective Date": "22/06/2004 00:00:00", "Index Maturity Date": "20/09/2009 00:00:00", "Index Series": "1", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/09/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur", "RED Index", "2I667IAA1", "24 Jun 2004", "iTraxx Europe TMT Series 1 Version 1", "5Y", ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe TMT Series 1 Version 1", "Index ID": "2I667IAA12004-06-24", "Index Std ID": "2I667IAA1", "Index Currency": "EUR", "Index Fixed Rate": ".45", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "24/06/2004 00:00:00", "Index Effective Date": "22/06/2004 00:00:00", "Index Maturity Date": "20/09/2009 00:00:00", "Index Series": "1", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/09/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur",'RED Index', '2I667BAA6', '24 Jun 2004', 'iTraxx Europe Consumers Series 1 Version 1', '5Y' ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe Consumers Series 1 Version 1", "Index ID": "2I667BAA62004-06-24", "Index Std ID": "2I667BAA6", "Index Currency": "EUR", "Index Fixed Rate": ".45", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "24/06/2004 00:00:00", "Index Effective Date": "22/06/2004 00:00:00", "Index Maturity Date": "20/09/2009 00:00:00", "Index Series": "1", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/09/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur",'RED Index', '2I666WAA1', '24 Jun 2004', 'iTraxx Europe Autos Series 1 Version 1', '5Y' ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe Autos Series 1 Version 1", "Index ID": "2I666WAA12004-06-24", "Index Std ID": "2I666WAA1", "Index Currency": "EUR", "Index Fixed Rate": ".45", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "24/06/2004 00:00:00", "Index Effective Date": "22/06/2004 00:00:00", "Index Maturity Date": "20/09/2009 00:00:00", "Index Series": "1", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/09/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur",'RED Index', '2I666WAA1', '24 Jun 2004', 'iTraxx Europe Autos Series 1 Version 1', '10Y' ) : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "Index Name": "iTraxx Europe Autos Series 1 Version 1", "Index ID": "2I666WAA12004-06-24", "Index Std ID": "2I666WAA1", "Index Currency": "EUR", "Index Fixed Rate": ".6", "Index Category": "iTraxx Europe", "Index Family": "ITRAXX-European", "Index Annex Date": "24/06/2004 00:00:00", "Index Effective Date": "22/06/2004 00:00:00", "Index Maturity Date": "20/09/2014 00:00:00", "Index Series": "1", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/09/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur",'RED Index', '2I668DAB9', '17 Sep 2004', 'iTraxx Asia ex-Japan Series Number 2 Version 1', '5Y' ) : {"Docs Type": "iTraxx AEJ", "Docs Type External Name": "iTraxx.AEJ", "Index Name": "iTraxx Asia ex-Japan Series Number 2 Version 1", "Index ID": "2I668DAB92004-09-17", "Index Std ID": "2I668DAB9", "Index Currency": "USD", "Index Fixed Rate": ".55", "Index Category": "iTraxx AEJ", "Index Family": "ITRAXX-Asian", "Index Annex Date": "17/09/2004 00:00:00", "Index Effective Date": "20/09/2004 00:00:00", "Index Maturity Date": "20/03/2010 00:00:00", "Index Series": "2", "Index Term": "5Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "T", "First Payment Date": "20/12/2004 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur",'RED Index', '2I65BZAL6', '', '', '10Y' ) : {"Docs Type": "CDX.EM", "Docs Type External Name": "CDX.EM", "Index Name": "CDX.EM.12", "Index ID": "2I65BZAL62009-09-21", "Index Std ID": "2I65BZAL6", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "CDX EM", "Index Family": "CDX", "Index Annex Date": "21/09/2009 00:00:00", "Index Effective Date": "21/09/2009 00:00:00", "Index Maturity Date": "20/12/2019 00:00:00", "Index Series": "12", "Index Term": "10Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "F", "First Payment Date": "20/12/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur",'RED Index', '2I65BZAL6', '21 Sep 2009', 'CDX.EM.12', '10Y' ) : {"Docs Type": "CDX.EM", "Docs Type External Name": "CDX.EM", "Index Name": "CDX.EM.12", "Index ID": "2I65BZAL62009-09-21", "Index Std ID": "2I65BZAL6", "Index Currency": "USD", "Index Fixed Rate": "5", "Index Category": "CDX EM", "Index Family": "CDX", "Index Annex Date": "21/09/2009 00:00:00", "Index Effective Date": "21/09/2009 00:00:00", "Index Maturity Date": "20/12/2019 00:00:00", "Index Series": "12", "Index Term": "10Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "F", "First Payment Date": "20/12/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur",'RED Index', '2I65BZAJ1', '02 Oct 2008', 'CDX.EM.10', '10Y') : {"Docs Type": "CDX.EM", "Docs Type External Name": "CDX.EM", "Index Name": "CDX.EM.10", "Index ID": "2I65BZAJ12009-09-21", "Index Std ID": "2I65BZAJ1", "Index Currency": "USD", "Index Fixed Rate": "3.6", "Index Category": "CDX EM", "Index Family": "CDX", "Index Annex Date": "02/10/2008 00:00:00", "Index Effective Date": "21/09/2008 00:00:00", "Index Maturity Date": "20/12/2018 00:00:00", "Index Series": "10", "Index Term": "10Y", "Index Version": "1", "Ref Ent Name": "", "RE/RO Pair Std ID": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Ref Obl CUSIP": "", "Index Member Weighting": "", "Index Is Trancheable": "F", "First Payment Date": "20/12/2009 00:00:00", "Payment Frequency": "3M", "Source": "RED Index", },
("SWise_ops.open_matching_cur",'RED Index','2I666WAC7','','','5Y') : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "First Payment Date": "20 Jun 2005", "Index Annex Date": "20 Mar 2005", "Index Category": "iTraxx Europe", "Index Currency": "EUR", "Index Effective Date": "21 Mar 2005", "Index Family": "ITRAXX-European", "Index Fixed Rate": "0.35000", "Index Group Name": "iTraxx Europe Autos", "Index ID": "2I666WAC72005-03-20", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2010", "Index Member Weighting": "", "Index Name": "iTraxx Europe Autos Series 3 Version 1", "Index Pricing": "", "Index Series": "3", "Index Std ID": "2I666WAC7", "Index Term": "5Y", "Index Version": "1", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I666WAC7','','iTraxx Europe Autos Series 3 Version 1','1Y') : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "First Payment Date": "20 Jun 2005", "Index Annex Date": "20 Mar 2005", "Index Category": "iTraxx Europe", "Index Currency": "EUR", "Index Effective Date": "21 Mar 2005", "Index Family": "ITRAXX-European", "Index Fixed Rate": "0.55000", "Index Group Name": "iTraxx Europe Autos", "Index ID": "2I666WAC72005-03-20", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2006", "Index Member Weighting": "", "Index Name": "iTraxx Europe Autos Series 3 Version 1", "Index Pricing": "", "Index Series": "3", "Index Std ID": "2I666WAC7", "Index Term": "1Y", "Index Version": "1", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I666WAC7','','iTraxx Europe Autos Series 3 Version 1','10Y') : {"Docs Type": "iTraxx Europe", "Docs Type External Name": "iTraxx.Europe", "First Payment Date": "20 Jun 2005", "Index Annex Date": "20 Mar 2005", "Index Category": "iTraxx Europe", "Index Currency": "EUR", "Index Effective Date": "21 Mar 2005", "Index Family": "ITRAXX-European", "Index Fixed Rate": "0.55000", "Index Group Name": "iTraxx Europe Autos", "Index ID": "2I666WAC72005-03-20", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2015", "Index Member Weighting": "", "Index Name": "iTraxx Europe Autos Series 3 Version 1", "Index Pricing": "", "Index Series": "3", "Index Std ID": "2I666WAC7", "Index Term": "10Y", "Index Version": "1", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYBN4','','','5Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "20 Mar 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYBN42009-03-20", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2014", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYBN4", "Index Term": "5Y", "Index Version": "1", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYBN4','','CDX.NA.IG.12','1Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "20 Mar 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYBN42009-03-20", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2010", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYBN4", "Index Term": "1Y", "Index Version": "1", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYBN4','','CDX.NA.IG.12','3Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "20 Mar 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYBN42009-03-20", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2012", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYBN4", "Index Term": "3Y", "Index Version": "1", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYBN4','','CDX.NA.IG.12','4Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "20 Mar 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYBN42009-03-20", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2012", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYBN4", "Index Term": "3Y", "Index Version": "1", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYBN4','','CDX.NA.IG.12','5Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "20 Mar 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYBN42009-03-20", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2014", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYBN4", "Index Term": "5Y", "Index Version": "1", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYBN4','','CDX.NA.IG.12','10Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "20 Mar 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYBN42009-03-20", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2019", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYBN4", "Index Term": "10Y", "Index Version": "1", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYCJ2','','','5Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "03 Nov 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYCJ22009-11-03", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2014", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYCJ2", "Index Term": "5Y", "Index Version": "2", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYCJ2','','CDX.NA.IG.12','5Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "03 Nov 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYCJ22009-11-03", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2014", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYCJ2", "Index Term": "5Y", "Index Version": "2", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYCJ2','','CDX.NA.IG.12','4Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "03 Nov 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYCJ22009-11-03", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2012", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYCJ2", "Index Term": "3Y", "Index Version": "2", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYCJ2','','CDX.NA.IG.12','3Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "03 Nov 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYCJ22009-11-03", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2012", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYCJ2", "Index Term": "3Y", "Index Version": "2", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
("SWise_ops.open_matching_cur",'RED Index','2I65BYCJ2','','CDX.NA.IG.12','1Y') : {"Docs Type": "CDX NA", "Docs Type External Name": "CDX.NA", "First Payment Date": "20 Jun 2009", "Index Annex Date": "03 Nov 2009", "Index Category": "CDX NA", "Index Currency": "USD", "Index Effective Date": "20 Mar 2009", "Index Family": "CDX", "Index Fixed Rate": "1.00000", "Index Group Name": "DJ CDX NA IG", "Index ID": "2I65BYCJ22009-11-03", "Index Is Trancheable": "true", "Index Maturity Date": "20 Jun 2014", "Index Member Weighting": "", "Index Name": "CDX.NA.IG.12", "Index Pricing": "", "Index Series": "12", "Index Std ID": "2I65BYCJ2", "Index Term": "5Y", "Index Version": "2", "Payment Frequency": "3m", "RE/RO Pair Std ID": "", "Ref Ent Name": "", "Ref Obl CUSIP": "", "Ref Obl Coupon": "", "Ref Obl ISIN": "", "Ref Obl Maturity": "", "Search Parameters": "false", "Search Results Truncated": "false", "Search Sources": "", "Search Successful": "true", "Source": "RED Index"},
}

shareDetails = {
    '0135.HK': {
        'Equity Docs Type': 'AEJ Master',
        'Equity Currency': 'HKD',
        'Equity Exchange': 'HKG',
        'Equity Holiday Centre': 'HKG',
        'Equity Name': 'CNPC HONG KONG ORD',
    },
    '1606.TW': {
        'Equity Docs Type': 'AEJ Master',
        'Equity Currency': 'TWD',
        'Equity Exchange': 'TAI',
        'Equity Holiday Centre': 'TAI',
        'Equity Name': 'TAIWAN KOLIN ORD',
    },
    '7201.T': {
        'Equity Docs Type': 'Japanese Master',
        'Equity Currency': 'JPY',
        'Equity Exchange': 'TYO',
        'Equity Related Exchange': 'TYO',
        'Equity Name': 'NISSAN MOTOR ORD',
    },
    '9202.T': {
        'Equity Docs Type': 'Japanese Master',
        'Equity Currency': 'JPY',
        'Equity Exchange': 'TYO',
        'Equity Related Exchange': 'TYO',
        'Equity Name': 'ANA ORD',
    },
    'BMWG.DE': {
        'Equity Docs Type': 'European Master',
        'Equity Currency': 'EUR',
        'Equity Exchange': 'GER',
        'Equity Holiday Centre': 'GER',
        'Equity Related Exchange': 'EUX',
        'Equity Name': 'BMW ORD',
    },
    'IBM.N': {
        'Equity Docs Type': 'Americas Master',
        'Equity Currency': 'USD',
        'Equity Exchange': 'NYS',
        'Equity Related Exchange': 'NYS',
        'Equity Holiday Centre': 'NYSE',
        'Equity Name': 'IBM ORD',
    },
    'TOTFy.DE': {
        'Equity Docs Type': 'European Master',
        'Equity Currency': 'EUR',
        'Equity Exchange': 'GER',
        'Equity Related Exchange': 'EUX',
        'Equity Holiday Centre': 'GER',
        'Equity Name': 'TOTAL SA ADR',
    },
    'BT.L': {
        'Equity Docs Type': 'European Master',
        'Equity Currency': 'GBP',
        'Equity Exchange':  'LSE',
        'Equity Related Exchange': 'LIF',
        'Equity Holiday Centre': 'LSE',
        'Equity Name': 'BRITISH TELECOM ORD',
    },
    'MIPO.PA': {
        'Equity Docs Type': 'European Master',
        'Equity Currency': 'EUR',
        'Equity Exchange': 'PAR',
        'Equity Related Exchange': 'MNP',
        'Equity Holiday Centre': 'PAR',
        'Equity Name': 'MICROPOLE-UNIVERS ORD',
    },
    'DPS.N': {
        'Equity Docs Type': 'Americas Master',
        'Equity Currency': 'USD',
        'Equity Exchange': 'NYS',
        'Equity Related Exchange': 'All Exchanges',
        'Equity Holiday Centre': 'NYSE',
        'Equity Name': 'DR PEPPER SNAPPLE GROUP ORD',
    },
}

# These data taken from the new PDP-SEARCH logging
# for dispersion variance swaps
shareDetails2 = {
    'UHRN.S': {
        'Equity Type': "S",
        'Equity Name': "SWATCH GROUP N ORD",
        'Equity Currency': "CHF",
        'Equity ISIN': "CH0012255144",
        'Equity RIC': "UHRN.S",
        'Equity Exchange': "SWX",
        'Equity Region': "Europe",
        'Equity Holiday Centre': "SWX",
        'Equity Related Exchange': "EUX",
        'Equity Option Exchange': "",
        'Equity Option Expiry': "",
        'Equity Option Type': "",
        'Equity Option RIC': "",
        'Equity Option Strike': "",
        'Multiple Exch Index Fallback': "F",
        'Futures Lot Size': "",
        'No FPV By Default': "F",
        'Exchange Lookalike NA': "F",
        'DR Annex Type': "",
    },
    'BMWG.DE': {
        'Equity Type': "S",
        'Equity Name': "BMW ORD",
        'Equity Currency': "EUR",
        'Equity ISIN': "DE0005190003",
        'Equity RIC': "BMWG.DE",
        'Equity Exchange': "GER",
        'Equity Region': "Europe",
        'Equity Holiday Centre': "GER",
        'Equity Related Exchange': "EUX",
        'Equity Option Exchange': "",
        'Equity Option Expiry': "",
        'Equity Option Type': "",
        'Equity Option RIC': "",
        'Equity Option Strike': "",
        'Multiple Exch Index Fallback': "F",
        'Futures Lot Size': "",
        'No FPV By Default': "F",
        'Exchange Lookalike NA': "F",
        'DR Annex Type': "",
    },
    'ADN.L': {
        'Equity Type': "S",
        'Equity Name': "ABERDEEN ASSET ORD",
        'Equity Currency': "GBP",
        'Equity ISIN': "GB0000031285",
        'Equity RIC': "ADN.L",
        'Equity Exchange': "LSE",
        'Equity Region': "Europe",
        'Equity Holiday Centre': "LSE",
        'Equity Related Exchange': "LIF",
        'Equity Option Exchange': "",
        'Equity Option Expiry': "",
        'Equity Option Type': "",
        'Equity Option RIC': "",
        'Equity Option Strike': "",
        'Multiple Exch Index Fallback': "F",
        'Futures Lot Size': "",
        'No FPV By Default': "F",
        'Exchange Lookalike NA': "F",
        'DR Annex Type': "",
    },
    'SAN.MC': {
        'Equity Type': "S",
        'Equity Name': "BANCO SANTANDER ORD",
        'Equity Currency': "EUR",
        'Equity ISIN': "ES0113900J37",
        'Equity RIC': "SAN.MC",
        'Equity Exchange': "MCE",
        'Equity Region': "Europe",
        'Equity Holiday Centre': "MCE",
        'Equity Related Exchange': "MRV",
        'Equity Option Exchange': "",
        'Equity Option Expiry': "",
        'Equity Option Type': "",
        'Equity Option RIC': "",
        'Equity Option Strike': "",
        'Multiple Exch Index Fallback': "F",
        'Futures Lot Size': "",
        'No FPV By Default': "F",
        'Exchange Lookalike NA': "F",
        'DR Annex Type': "",
    },
}

indexDetails = {
    '.HSI': {
        'Equity Docs Type': 'AEJ Master',
        'Equity Currency': 'HKD',
        'Equity Exchange': 'HKG',
        'Equity Name': 'HANG SENG INDEX',
    },
    '.N225': {
        'Equity Docs Type': 'Japanese Master',
        'Equity Currency': 'JPY',
        'Equity Exchange': 'TYO',
        'Equity Related Exchange': 'OSA',
        'Equity Holiday Centre': 'TYO',
        'Equity Name': 'NIKKEI 225 INDEX',
    },
    '.FTSE': {
         'Equity Docs Type': 'European Master',
        'Equity Currency': 'GBP',
        'Equity Exchange': 'LSE',
        'Equity Holiday Centre': 'LSE',
        'Equity Name': 'FTSE 100 INDEX',
    },
    '.SPX': {
         'Equity Docs Type': 'Cliquet Master',
        'Equity Currency': 'USD',
        'Equity Exchange': 'NYS',
        'Equity Holiday Centre': 'NYSE',
        'Equity Name': 'S&P 500 INDEX',
    },
    '.XU030': {
         'Equity Docs Type': 'European Master',
        'Equity Currency': 'TRY',
        'Equity Exchange': 'IST',
        'Equity Related Exchange': 'Not Applicable',
        'Equity Holiday Centre': 'IST',
        'Equity Name': 'IST ULUSAL 30 IDX',
    },
    '.BUX': {
        'Equity Docs Type': 'Emerging Master',
        'Equity Currency': 'USD',
        'Equity Exchange': 'BUD',
        'Equity Related Exchange': 'Not Applicable',
        'Equity Holiday Centre': 'BUD',
        'Equity Name': 'BUDAPEST SE INDEX',
    },
}

# Reference entities with reference obligations
cdsRERODetails = {
    ('US084664BN03', '', '08CAD7AC2'): {
        'Source': 'RED',
        'Ref Ent Name': 'Berkshire Hathaway Inc.',
        'Ref Obl RE Role': 'G',
        'Ref Obl ISIN': 'US084664BN03',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': 'C',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '08CAD7',
        'Ref Ent ID': '08CAD7',
        'Ref Obl ID': 'US084664BN03',
        'RE/RO Pair Std ID': '08CAD7AC2'
    },
    ('XS0300998779', '', 'X4B78XAB4'): {
        'Source': 'RED',
        'Ref Ent Name': 'RUSSIAN AGRICULTURAL BANK',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0300998779',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'X4B78X',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': 'X4B78XAB4'
    },
    ('XS0300998779', '', 'X4B78XAB4'): {
        'Source': 'RED',
        'Ref Ent Name': 'RUSSIAN AGRICULTURAL BANK',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0300998779',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'X4B78X',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': 'X4B78XAB4'
    },
    ('JP381800AV56', '', '38EEE9AC4'): {
        'Source': 'RED',
        'Ref Ent Name': 'FUJITSU LIMITED',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'JP381800AV56',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '38EEE9',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '38EEE9AC4'
    },
    ('US453258AN52', '', '9AAA2FAA8'): {
        'Source': 'RED',
        'Ref Ent Name': 'Vale Canada Limited',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US453258AN52',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '9AAA2F',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '9AAA2FAA8'
    },
    ('XS0145623624', '', '1D216PAD7'): {
        'Source': 'RED',
        'Ref Ent Name': 'Republic of Bulgaria',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0145623624',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '1D216P',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '1D216PAD7'
    },
    ('XS0201168894', '', 'HQHEFUAC8'): {
        'Source': 'RED',
        'Ref Ent Name': 'Zurich Insurance Company Ltd',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0201168894',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'HQHEFU',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': 'HQHEFUAC8'
    },
    ('US655422AS25', '', '9HC57CAA4'): {
        'Source': 'RED',
        'Ref Ent Name': 'XSTRATA CANADA CORPORATION',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US655422AS25',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '9HC57C',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '9HC57CAA4'
    },
    ('XS0133582147', '', '1C145AAA4'): {
        'Source': 'RED',
        'Ref Ent Name': 'BRITISH AIRWAYS plc',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0133582147',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '1C145A',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '1C145AAA4'
    },
    ('XS0112914907', '', '04A83HAA1'): {
        'Source': 'RED',
        'Ref Ent Name': 'ASSURED GUARANTY MUNICIPAL CORP.',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0112914907',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '04A83H',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '04A83HAA1'
    },
    ('US55262CAF77', '', '5A788EAB6'): {
        'Source': 'RED',
        'Ref Ent Name': 'MBIA Inc.',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US55262CAF77',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '5A788E',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '5A788EAB6'
    },
    ('US480081AH15', '', '4C822TAA0'): {
        'Source': 'RED',
        'Ref Ent Name': 'The Jones Group Inc.',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US480081AH15',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '4C822T',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '4C822TAA0'
    },
    ('US604059AE52', '', ''): {
        'Source': 'RED',
        'Ref Ent Name': '3M Company',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US604059AE52',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    ('XS0169888558', '', '9BADC3AD0'): {
        'Source': 'RED',
        'Ref Ent Name': 'VODAFONE GROUP PUBLIC LIMITED COMPANY',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0169888558',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '9BADC3',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '9BADC3AD0'
    },
    ('XS0169888558', '9BADC3', '9BADC3AD0'): {
        'Source': 'RED',
        'Ref Ent Name': 'VODAFONE GROUP PUBLIC LIMITED COMPANY',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0169888558',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '9BADC3',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '9BADC3AD0'
    },
    ('US3453973014', '', ''): {
        'Source': 'RED',
        'Ref Ent Name': 'FORD MOTOR CREDIT COMPANY LLC',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US3453973014',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '3H994Q',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '3H994QAD2'
    },
    ('US3453973014', '', '3H994QAD2'): {
        'Source': 'RED',
        'Ref Ent Name': 'FORD MOTOR CREDIT COMPANY LLC',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US3453973014',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '3H994Q',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '3H994QAD2'
    },
    ('US604059AE52', '', '8GDCG7AA2'): {
        'Source': 'RED',
        'Ref Ent Name': '3M Company',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US604059AE52',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '8GDCG7',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '8GDCG7AA2'
    },
    ('XS0089072184', '', '348C8SAA3'): {
        'Source': 'RED',
        'Ref Ent Name': 'Financial Guaranty Insurance Company',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0089072184',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '348C8S',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '348C8SAA3'
    },
    ('XS0280259556', '', 'LPAFGMAA0'): {
        'Source': 'RED',
        'Ref Ent Name': 'Hellas Telecommunications (Luxembourg) II',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0280259556',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'LPAFGM',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': 'LPAFGMAA0'
    },
    ('XS0369461644', '', '8A87AGAC4'): {
        'Source': 'RED',
        'Ref Ent Name': 'Siemens Aktiengesellschaft',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0369461644',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '8A87AG',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '8A87AGAC4'
    },
    ('XS0187753362', '', 'XA78A9AA5'): {
        'Source': 'RED',
        'Ref Ent Name': 'Republic of Iceland',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0187753362',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'XA78A9',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': 'XA78A9AA5'
    },
    ('XS0124212738', '', '0C54GPAA6'): {
        'Source': 'RED',
        'Ref Ent Name': 'Ambac Assurance Corporation',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0124212738',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '0C54GP',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '0C54GPAA6'
    },
    ('XS0201169439', '', 'EFAGG9AD1'): {
        'Source': 'RED',
        'Ref Ent Name': 'BANCO SANTANDER, S.A.',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0201169439',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'EFAGG9',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': 'EFAGG9AD1'
    },
    ('XS0195762991', '', 'GKB86OAG6'): {
        'Source': 'RED',
        'Ref Ent Name': 'LLOYDS TSB BANK plc',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0195762991',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'GKB86O',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': 'GKB86OAG6'
    },
    ('XS0557897203', '', 'TW8A7XAE9'): {
        'Source': 'RED',
        'Ref Ent Name': 'EDISON S.P.A.',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0557897203',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'TW8A7X',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': 'TW8A7XAE9'
    },
    ('XS0130738213', '', 'FF667MAA4'): {
        'Source': 'RED',
        'Ref Ent Name': 'AXA',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0130738213',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'FF667M',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': 'FF667MAA4'
    },
    ('XS0137672381', '', '16B9CTAA6'): {
        'Source': 'RED',
        'Ref Ent Name': 'Centrica Plc',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'XS0137672381',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '16B9CT',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '16B9CTAA6'
    },
    ('US13062PAV40', '', '1E368VAA4'): {
        'Source': 'RED',
        'Ref Ent Name': 'State of California',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US13062PAV40',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '1E368V',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '1E368VAA4'
    },
    ('US64972FRA65', '', '6ADG9HAA4'): {
        'Source': 'RED',
        'Ref Ent Name': 'New York City Municipal Water Finance Authority',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': 'US64972FRA65',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '6ADG9H',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': '6ADG9HAA4'
    }
}

# Reference entities without reference obligations
cdsREDetails = {
    '08CACA': {
        'Source': 'RED',
        'Ref Ent Name': 'Berkshire Hathaway Finance Corporation',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '08CACA',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    '0D47B7': {
        'Source': 'RED',
        'Ref Ent Name': 'Amkor Technology, Inc.',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '0D47B7',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    '5CCDEV': {
        'Source': 'RED',
        'Ref Ent Name': 'Massachusetts Housing Finance Agency',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '5CCDEV',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    '3H5248': {
        'Source': 'RED',
        'Ref Ent Name': 'Florida Public Utilities Company',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '3H5248',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    '6CFH97': {
        'Source': 'RED',
        'Ref Ent Name': 'Nova Scotia Power Finance Corporation',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '6CFH97',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    'Y2DC94': {
        'Source': 'RED',
        'Ref Ent Name': 'KOREA NATIONAL HOUSING CORPORATION',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'Y2DC94',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    'Y2DC94': {
        'Source': 'RED',
        'Ref Ent Name': 'KOREA NATIONAL HOUSING CORPORATION',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'Y2DC94',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    '0C54GP': {
        'Source': 'RED',
        'Ref Ent Name': 'Ambac Assurance Corporation',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '0C54GP',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    'FL711G': {
        'Source': 'RED',
        'Ref Ent Name': 'MBIA Assurance S.A.',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': 'FL711G',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    },
    '0C54GP': {
        'Source': 'RED',
        'Ref Ent Name': 'Ambac Assurance Corporation',
        'Ref Obl RE Role': '',
        'Ref Obl ISIN': '',
        'Ref Obl CUSIP': '',
        'Ref Ent Type': '',
        'Ref Ent Issuer Ticker Symbol': '',
        'Ref Ent Equity Ticker Symbol': '',
        'Ref Ent Std ID': '',
        'Ref Ent ID': '',
        'Ref Obl ID': '',
        'RE/RO Pair Std ID': ''
    }
}

cdsMatchingDetails = {
    ('08CAD7AC2', '08CAD7', 'US084664BN03'): {
        'Source': '',
        'RE/RO Pair Std ID': '08CAD7AC2',
        'Ref Ent Std ID': '08CAD7',
        'Ref Ent Name': 'Berkshire Hathaway Inc.',
        'Ref Obl Security ID': 'US084664BN03',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('X4B78XAB4', 'X4B78X', 'XS0300998779'): {
        'Source': '',
        'RE/RO Pair Std ID': 'X4B78XAB4',
        'Ref Ent Std ID': 'X4B78X',
        'Ref Ent Name': 'RUSSIAN AGRICULTURAL BANK',
        'Ref Obl Security ID': 'XS0300998779',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('38EEE9AC4', '38EEE9', 'JP381800AV56'): {
        'Source': '',
        'RE/RO Pair Std ID': '38EEE9AC4',
        'Ref Ent Std ID': '38EEE9',
        'Ref Ent Name': 'FUJITSU LIMITED',
        'Ref Obl Security ID': 'JP381800AV56',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('9AAA2FAA8', '9AAA2F', 'US453258AN52'): {
        'Source': '',
        'RE/RO Pair Std ID': '9AAA2FAA8',
        'Ref Ent Std ID': '9AAA2F',
        'Ref Ent Name': 'Vale Canada Limited',
        'Ref Obl Security ID': 'US453258AN52',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('1D216PAD7', '1D216P', 'XS0145623624'): {
        'Source': '',
        'RE/RO Pair Std ID': '1D216PAD7',
        'Ref Ent Std ID': '1D216P',
        'Ref Ent Name': 'Republic of Bulgaria',
        'Ref Obl Security ID': 'XS0145623624',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('HQHEFUAC8', 'HQHEFU', 'XS0201168894'): {
        'Source': '',
        'RE/RO Pair Std ID': 'HQHEFUAC8',
        'Ref Ent Std ID': 'HQHEFU',
        'Ref Ent Name': 'Zurich Insurance Company Ltd',
        'Ref Obl Security ID': 'XS0201168894',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('9HC57CAA4', '9HC57C', ''): {
        'Source': '',
        'RE/RO Pair Std ID': '9HC57CAA4',
        'Ref Ent Std ID': '9HC57C',
        'Ref Ent Name': 'XSTRATA CANADA CORPORATION',
        'Ref Obl Security ID': '',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('1C145AAA4', '1C145A', 'XS0133582147'): {
        'Source': '',
        'RE/RO Pair Std ID': '1C145AAA4',
        'Ref Ent Std ID': '1C145A',
        'Ref Ent Name': 'BRITISH AIRWAYS plc',
        'Ref Obl Security ID': 'XS0133582147',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('04A83HAA1', '04A83H', 'XS0112914907'): {
        'Source': '',
        'RE/RO Pair Std ID': '04A83HAA1',
        'Ref Ent Std ID': '04A83H',
        'Ref Ent Name': 'ASSURED GUARANTY MUNICIPAL CORP.',
        'Ref Obl Security ID': 'XS0112914907',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('5A788EAB6', '5A788E', 'US55262CAF77'): {
        'Source': '',
        'RE/RO Pair Std ID': '5A788EAB6',
        'Ref Ent Std ID': '5A788E',
        'Ref Ent Name': 'MBIA Inc.',
        'Ref Obl Security ID': 'US55262CAF77',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('4C822TAA0', '4C822T', 'US480081AH15'): {
        'Source': '',
        'RE/RO Pair Std ID': '4C822TAA0',
        'Ref Ent Std ID': '4C822T',
        'Ref Ent Name': 'The Jones Group Inc.',
        'Ref Obl Security ID': 'US480081AH15',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('', '', 'US604059AE52'): {
        'Source': '',
        'RE/RO Pair Std ID': '',
        'Ref Ent Std ID': '',
        'Ref Ent Name': '3M Company',
        'Ref Obl Security ID': 'US604059AE52',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('', 'Y2DC94', ''): {
        'Source': '',
        'RE/RO Pair Std ID': '',
        'Ref Ent Std ID': 'Y2DC94',
        'Ref Ent Name': 'KOREA NATIONAL HOUSING CORPORATION',
        'Ref Obl Security ID': '',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('9BADC3AD0', '9BADC3', 'XS0169888558'): {
        'Source': '',
        'RE/RO Pair Std ID': '9BADC3AD0',
        'Ref Ent Std ID': '9BADC3',
        'Ref Ent Name': 'VODAFONE GROUP PUBLIC LIMITED COMPANY',
        'Ref Obl Security ID': 'XS0169888558',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('3H994QAD2', '3H994Q', 'US3453973014'): {
        'Source': '',
        'RE/RO Pair Std ID': '3H994QAD2',
        'Ref Ent Std ID': '3H994Q',
        'Ref Ent Name': 'FORD MOTOR CREDIT COMPANY LLC',
        'Ref Obl Security ID': 'US3453973014',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('8GDCG7AA2', '8GDCG7', 'US604059AE52'): {
        'Source': '',
        'RE/RO Pair Std ID': '8GDCG7AA2',
        'Ref Ent Std ID': '8GDCG7',
        'Ref Ent Name': '3M Company',
        'Ref Obl Security ID': 'US604059AE52',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('348C8SAA3', '348C8S', 'XS0089072184'): {
        'Source': '',
        'RE/RO Pair Std ID': '348C8SAA3',
        'Ref Ent Std ID': '348C8S',
        'Ref Ent Name': 'Financial Guaranty Insurance Company',
        'Ref Obl Security ID': 'XS0089072184',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('LPAFGMAA0', 'LPAFGM', 'XS0280259556'): {
        'Source': '',
        'RE/RO Pair Std ID': 'LPAFGMAA0',
        'Ref Ent Std ID': 'LPAFGM',
        'Ref Ent Name': 'Hellas Telecommunications (Luxembourg) II',
        'Ref Obl Security ID': 'XS0280259556',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('8A87AGAC4', '8A87AG', 'XS0369461644'): {
        'Source': '',
        'RE/RO Pair Std ID': '8A87AGAC4',
        'Ref Ent Std ID': '8A87AG',
        'Ref Ent Name': 'Siemens Aktiengesellschaft',
        'Ref Obl Security ID': 'XS0369461644',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('XA78A9AA5', 'XA78A9', 'XS0187753362'): {
        'Source': '',
        'RE/RO Pair Std ID': 'XA78A9AA5',
        'Ref Ent Std ID': 'XA78A9',
        'Ref Ent Name': 'Republic of Iceland',
        'Ref Obl Security ID': 'XS0187753362',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('9HC57CAA4', '9HC57C', 'US655422AS25'): {
        'Source': '',
        'RE/RO Pair Std ID': '9HC57CAA4',
        'Ref Ent Std ID': '9HC57C',
        'Ref Ent Name': 'XSTRATA CANADA CORPORATION',
        'Ref Obl Security ID': 'US655422AS25',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('0C54GPAA6', '0C54GP', 'XS0124212738'): {
        'Source': '',
        'RE/RO Pair Std ID': '0C54GPAA6',
        'Ref Ent Std ID': '0C54GP',
        'Ref Ent Name': 'Ambac Assurance Corporation',
        'Ref Obl Security ID': 'XS0124212738',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('', 'FL711G', ''): {
        'Source': '',
        'RE/RO Pair Std ID': '',
        'Ref Ent Std ID': 'FL711G',
        'Ref Ent Name': 'MBIA Assurance S.A.',
        'Ref Obl Security ID': '',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('EFAGG9AD1', 'EFAGG9', 'XS0201169439'): {
        'Source': '',
        'RE/RO Pair Std ID': 'EFAGG9AD1',
        'Ref Ent Std ID': 'EFAGG9',
        'Ref Ent Name': 'BANCO SANTANDER, S.A.',
        'Ref Obl Security ID': 'XS0201169439',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('', '0C54GP', ''): {
        'Source': '',
        'RE/RO Pair Std ID': '',
        'Ref Ent Std ID': '0C54GP',
        'Ref Ent Name': 'Ambac Assurance Corporation',
        'Ref Obl Security ID': '',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('FF667MAA4', 'FF667M', 'XS0130738213'): {
        'Source': '',
        'RE/RO Pair Std ID': 'FF667MAA4',
        'Ref Ent Std ID': 'FF667M',
        'Ref Ent Name': 'AXA',
        'Ref Obl Security ID': 'XS0130738213',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('GKB86OAG6', 'GKB86O', 'XS0195762991'): {
        'Source': '',
        'RE/RO Pair Std ID': 'GKB86OAG6',
        'Ref Ent Std ID': 'GKB86O',
        'Ref Ent Name': 'LLOYDS TSB BANK plc',
        'Ref Obl Security ID': 'XS0195762991',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('TW8A7XAE9', 'TW8A7X', 'XS0557897203'): {
        'Source': '',
        'RE/RO Pair Std ID': 'TW8A7XAE9',
        'Ref Ent Std ID': 'TW8A7X',
        'Ref Ent Name': 'EDISON S.P.A.',
        'Ref Obl Security ID': 'XS0557897203',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('16B9CTAA6', '16B9CT', 'XS0137672381'): {
        'Source': '',
        'RE/RO Pair Std ID': '16B9CTAA6',
        'Ref Ent Std ID': '16B9CT',
        'Ref Ent Name': 'Centrica Plc',
        'Ref Obl Security ID': 'XS0137672381',
        'Ref Obl Security ID Type': 'ISIN'
    },
    ('', '08CACA', ''): {
        'Source': '',
        'RE/RO Pair Std ID': '',
        'Ref Ent Std ID': '08CACA',
        'Ref Ent Name': 'Berkshire Hathaway Finance Corporation',
        'Ref Obl Security ID': '',
        'Ref Obl Security ID Type': ''
    },
    ('', '0D47B7', ''): {
        'Source': '',
        'RE/RO Pair Std ID': '',
        'Ref Ent Std ID': '0D47B7',
        'Ref Ent Name': 'Amkor Technology, Inc.',
        'Ref Obl Security ID': '',
        'Ref Obl Security ID Type': ''
    },
    ('', '5CCDEV', ''): {
        'Source': '',
        'RE/RO Pair Std ID': '',
        'Ref Ent Std ID': '5CCDEV',
        'Ref Ent Name': 'Massachusetts Housing Finance Agency',
        'Ref Obl Security ID': '',
        'Ref Obl Security ID Type': ''
    },
    ('', '3H5248', ''): {
        'Source': '',
        'RE/RO Pair Std ID': '',
        'Ref Ent Std ID': '3H5248',
        'Ref Ent Name': 'Florida Public Utilities Company',
        'Ref Obl Security ID': '',
        'Ref Obl Security ID Type': ''
    },
    ('', '6CFH97', ''): {
        'Source': '',
        'RE/RO Pair Std ID': '',
        'Ref Ent Std ID': '6CFH97',
        'Ref Ent Name': 'Nova Scotia Power Finance Corporation',
        'Ref Obl Security ID': '',
        'Ref Obl Security ID Type': ''
    },
    ('1E368VAA4', '1E368V', 'US13062PAV40'): {
        'Source': '',
        'RE/RO Pair Std ID': '1E368VAA4',
        'Ref Ent Std ID': '1E368V',
        'Ref Ent Name': 'State of California',
        'Ref Obl Security ID': 'US13062PAV40',
        'Ref Obl Security ID Type': ''
    },
    ('6ADG9HAA4', '6ADG9H', 'US64972FRA65'): {
        'Source': '',
        'RE/RO Pair Std ID': '6ADG9HAA4',
        'Ref Ent Std ID': '6ADG9H',
        'Ref Ent Name': 'New York City Municipal Water Finance Authority',
        'Ref Obl Security ID': 'US64972FRA65',
        'Ref Obl Security ID Type': ''
    }
}

def performSearch(searchProcedure, parameters, arguments):

    # First try to generated values in the pyscal.searches module. This
    # is the preferred method now
    searches = pyscal.searches.searches
    key = (searchProcedure, tuple(zip(parameters, arguments)))
    if key in searches:
        return searches[key][0]

    if searchProcedure == 'SWeun_search.open_search_by_ric_cur' and parameters == ['Entity Type', 'Equity RIC']:

        # This looks like an equity search, we can handle this
        #
        # Defaults - almost certainly not very useful so they need
        # to be overridden for each equity
        equitiesSearchResults = {}
        equitiesSearchResults['Equity Option RIC'] = arguments[1]

        if arguments[0] in ['Equity Share Option', 'Equity Share Swap', 'Equity Share Variance Option', 'Equity Share Variance Swap']:
            retval = shareDetails[arguments[1]]
            retval['Equity Type'] = 'S'
            return retval

        if arguments[0] in ['Equity Index Option', 'Equity Index Swap', 'Equity Dispersion Variance Swap', 'Equity Index Variance Option', 'Equity Index Variance Swap']:
            retval = indexDetails[arguments[1]]
            retval['Equity Type'] = 'I'
            return retval

    if searchProcedure == 'SWeun_search.open_search_cur' and parameters == ['Entity Type', 'Equity RIC', 'Equity Name', 'Equity Type']:

        if arguments[0] in ['Equity Dispersion Variance Swap']:
            retval = shareDetails2[arguments[1]]
            return retval

    if searchProcedure == 'SWeo_search.open_expiration_date_cur':
        return {}

    if searchProcedure == 'SWro_ops.open_search_cur':

        # Search according to ISIN or CUSIP or RED9
        if arguments[3] or arguments[4] or arguments[11]:
            retval = cdsRERODetails[arguments[3], arguments[4], arguments[11]]
            return retval

        # No RERO => search according to RED6
        if arguments[8]:
            retval = cdsREDetails[arguments[8]]
            return retval


    if searchProcedure == 'SWro_ops.open_matching_cur':
        if arguments[1] or arguments[2] or arguments[4]:
            retval = cdsMatchingDetails[arguments[1], arguments[2], arguments[4]]
            return retval

    # Try looking in savedSearches
    key = (searchProcedure,) + tuple(arguments)
    if key in savedSearches:
        return savedSearches[key]

    raise Exception, 'No implementation of search %s %s %s' % (searchProcedure, parameters, arguments)

class FactoriesWrapper(object):

    def __init__(self, isServerFactory = False, runMode = _pyscal.RunFromSourceFiles, createFn = None):

        class Workaround(object):
            def __init__(self, ef, etf):
                self.entityFactory = ef
                self.typeFactory = etf

        if isServerFactory:
            # Using a server factory. Set it up accordingly
            if runMode == _pyscal.RunFromDefault:
                pyscal.setCfg('PDP/ServerEntityTypeFactory/UseDB=y')
            dbUpdates = False
            ef = createFn() if createFn else _pyscal.ServerEntityFactory(runMode, dbUpdates)
            self.factories = Workaround(ef, ef.GetTypeFactory())
        else:
            # Use a minimal entity factory and its default sourcefile entity type factory
            assert runMode == _pyscal.RunFromSourceFiles
            ef = _pyscal.MinimalEntityFactory(runMode)
            etf = pyscal.SourceFileEntityTypeFactoryWrapper(ef)
            ef.BindTypeFactory(etf)
            self.factories = Workaround(ef, etf)
            self.factories.entityFactory.ExecuteServerFunction = self.ExecuteServerFunction
            self.factories.entityFactory.ExecuteSearch = self.ExecuteSearch
            self.factories.entityFactory.GetGlobalAttribute = self.GetGlobalAttribute
            self.factories.entityFactory.GetGlobalAttributeForName = self.GetGlobalAttributeForName
            self.inPlaceMcas = ''
            self.inPlaceDocsSelections = ''

            # Load our static data, server function resposes etc
            pyscal.static_data.loadStaticData(self)

            # Set user attributes
            for user_attr in [ 'Clear', 'Trade.OutsideNovate',
                'BreakOverride.Enter', 'IndependentAmount',
                'Trade.CapFloorStraddle', 'Trade.Allocate',
                'Amortising' ]:
                self.factories.entityFactory.SetUserAttr(user_attr, 'T')

    def getProductTypes(self, tc = _pyscal.TC_Product):
        vec = _pyscal.std_vector_string()
        self.factories.typeFactory.GetProductTypes(vec, tc)
        return list(vec)

    def ExecuteSearch(self, userId, userName, entityType, searchProcedure, p1, p2, maxRows, result):

        entity = pyscal.Entity(entityType, self.factories)
        for i in range(len(p1)):
            entity[p1[i]] = p2[i]
        searchResults = performSearch(searchProcedure, [x for x in p1], [x for x in p2])
        for key, value in searchResults.iteritems():
            entity[key] = value
        result.append(entity.entity)


    def ExecuteServerFunction(self, user, useCache, functionName, params):
        # Match against our cached results. '*' wildcards are tried for each parameter
        # and the result can be a callable in order to return dynamic results.
        param_list = list(params)
        for i in range(len(params) + 1):
            key = tuple([functionName] + ['*']*i + param_list[i:])
            if key in self.serverFunctionCache:
                result = self.serverFunctionCache[key]
                if callable(result):
                    result = result(user, tuple([functionName] + param_list))
                if result is not None:
                    return result

        if functionName == 'PrivateConfirmAndDoc':
            return self.inPlaceDocsSelections
        if functionName == 'MasterConfirmAndSubType':
            return self.inPlaceMcas
        if functionName == 'GetGlobalAttribute':
            return self.GetGlobalAttribute(param_list[0])
        if functionName == 'GetGlobalAttributeForName':
            return self.GetGlobalAttributeForName(param_list[0], param_list[1])
        if functionName == 'GetTimeOffset':
            return '0'
        return ''

    def GetGlobalAttribute(self, name):
        return self.globalAttributeCache.get(name, '')

    def GetGlobalAttributeForName(self, attribute, name):
        return self.GetGlobalAttribute((attribute, name))

