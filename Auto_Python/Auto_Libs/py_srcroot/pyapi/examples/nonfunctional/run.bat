set PRE=%COMPUTERNAME%
set RUNFOR=600

start rp.bat actor.py -t %RUNFOR% -r %PRE%BKA:%PRE%bankAtrader11 -r %PRE%BKA:%PRE%bankAtrader12 %PRE%bankBt11
start rp.bat actor.py -t %RUNFOR% -r %PRE%BKB:%PRE%bankBtrader11 %PRE%bankAt11
      actor.py -t %RUNFOR% -r %PRE%BKB:%PRE%bankBtrader11 %PRE%bankAt12
