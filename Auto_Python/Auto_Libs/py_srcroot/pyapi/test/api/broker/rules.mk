include $(header)

api_tests := \
    broker_actions.py \
    broker_allocations.py \
    trilateralbrokered.py \
    broker_clearing.py \
    vcon_brokerage.py \
    credit_brokerage.py \
    broker_resubmitclearing.py \
    broker_credittoken.py \
    sef_lockdown.py

include $(footer)

test.api.broker_api : $(api_tests:%.py=$(blddir)%.apiok)
