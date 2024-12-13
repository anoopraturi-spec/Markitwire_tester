include $(header)

api_tests := \
    AmendClearedTrade1.py \
    AmendClearedTrade2.py \
    BatchClearing.py \
    CCPdefaulting.py \
    CMEClearing.py \
    SW_DealAllowDeClearingEx.py \
    anonymous.py \
    brokerclearingstatus.py \
    cb_for_eb.py \
    iced2d.py \
    unilateral_ch.py \
    intended_ch.py \
    PrimeBroker_PCH.py \
    EurexPostTakeUp.py \
    NetAndBunch.py \
    clearing_broker_as_counterparty.py \
    clearing_broker.py \
    clearpbnov.py \
    ClearingXML_LEI.py

include $(footer)

test.api.clearing : $(api_tests:%.py=$(blddir)%.apiok)
