include $(header)

# Run these tests before others since they take longer than most
run_these_tests_first := true

notification_novation_tests := \
    novations1.py \
    novations2.py \
    novations3.py \
    novations4.py \
    novations5.py \
    novations6.py \
    novations7.py \
    novations8.py \
    novations9.py \
    novationsspecial.py

notification_novationlogout_tests := \
    nlogout1.py \
    nlogout2.py \
    nlogout3.py \
    nlogout4.py \
    nlogout5.py \
    nlogout6.py \
    nlogout7.py \
    nlogout8.py \
    nlogout9.py \
    nlogout10.py \
    nlogout11.py \
    nlogout12.py \
    nlogout13.py \
    nlogout14.py \
    nlogout15.py \
    nlogout16.py \
    nlogout17.py \
    nlogout18.py \
    nlogout19.py \
    nlogout20.py \
    nlogout21.py \
    nlogout22.py \
    nlogout23.py \
    nlogout24.py

notification_novationconsentcredit_tests := \
    novationconsentcredit1.py \
    novationconsentcredit2.py \
    novationconsentcredit3.py \
    novationconsentcredit4.py \
    novationconsentcredit5.py \
    novationconsentcredit6.py \
    novationconsentcredit7.py \
    novationconsentcredit8.py \
    novationconsentcredit9.py \
    novationconsentcreditspecial.py

notification_novationconsentrpaffirm_tests := \
    novationconsentrpaffirm1.py \
    novationconsentrpaffirm2.py \
    novationconsentrpaffirm3.py \
    novationconsentrpaffirm4.py \
    novationconsentrpaffirm5.py \
    novationconsentrpaffirm6.py \
    novationconsentrpaffirm7.py \
    novationconsentrpaffirm8.py \
    novationconsentrpaffirm9.py

notification_novationconsentrplogout_tests := \
    novationconsentrplogout1.py \
    novationconsentrplogout2.py \
    novationconsentrplogout3.py \
    novationconsentrplogout4.py \
    novationconsentrplogout5.py \
    novationconsentrplogout6.py \
    novationconsentrplogout7.py \
    novationconsentrplogout8.py \
    novationconsentrplogout9.py \
    novationconsentrplogout10.py \
    novationconsentrplogout11.py \
    novationconsentrplogout12.py \
    novationconsentrplogout13.py \
    novationconsentrplogout14.py \
    novationconsentrplogout15.py \
    novationconsentrplogout16.py \
    novationconsentrplogout17.py

notification_ncrpuniamend_tests := \
    ncrpuniamend1.py \
    ncrpuniamend2.py \
    ncrpuniamend3.py \
    ncrpuniamend4.py \
    ncrpuniamend5.py \
    ncrpuniamend6.py \
    ncrpuniamend7.py \
    ncrpuniamend8.py \
    ncrpuniamend9.py

notification_novationconsentrates_tests := \
    novationconsentrates1.py \
    novationconsentrates2.py \
    novationconsentrates3.py \
    novationconsentrates4.py \
    novationconsentrates5.py \
    novationconsentrates6.py \
    novationconsentrates7.py \
    novationconsentrates8.py \
    novationconsentrates9.py

notification_draftnovations_tests := \
    draftnovations1.py \
    draftnovations2.py \
    draftnovations3.py \
    draftnovations4.py \
    draftnovations5.py \
    draftnovations6.py \
    draftnovations7.py \
    draftnovations8.py \
    draftnovations9.py \
    nrpdraftssor1.py \
    nrpdraftssor2.py \
    nrpdraftssor3.py \
    nrpdraftssor4.py \
    nrpdraftssor5.py

notification_novations_singlesided_tests := \
    nsinglesidedee1.py \
    nsinglesidedee2.py \
    nsinglesidedee3.py \
    nsinglesidedee4.py \
    nsinglesidedrp1.py \
    nsinglesidedrp2.py \
    nsinglesidedrp3.py \
    nsinglesidedrp4.py \
    nrpsinglesidedor1.py \
    nrpsinglesidedor2.py \
    nrpsinglesidedor3.py \
    nrpsinglesidedor4.py \
    nrpsinglesidedor5.py \
    nrpsinglesidedorspecial.py \
    nrpdraftssor1.py \
    nrpdraftssor2.py \
    nrpdraftssor3.py \
    nrpdraftssor4.py \
    nrpdraftssor5.py \
    norsseerp.py

notification_novations_singlesidedlogout_tests := \
    nsseelogout1.py \
    nsseelogout2.py \
    nsseelogout3.py \
    nsseelogout4.py \
    nsseelogout5.py \
    nrpssorlogout1.py \
    nrpssorlogout2.py \
    nrpssorlogout3.py \
    nrpssorlogout4.py \
    nrpssorlogout5.py \
    nrpssorlogout6.py \
    nrpssorlogout7.py \
    nrpssorlogout8.py \
    nrpssorlogout9.py \
    nrpssorlogout10.py \
    nrpssorlogout11.py

notification_broker_tests := \
    brokered.py \
    brokeredpermute1.py \
    brokeredpermute2.py \
    brokeredpermute3.py \
    brokeredpermute4.py \
    brokeredpermute5.py \
    brokeredpermute6.py \
    brokeredpermute7.py \
    brokeredpermute8.py \
    brokeredpermute9.py

notification_brokerlogout_tests := \
    bpermutelogout1.py \
    bpermutelogout2.py \
    bpermutelogout3.py \
    bpermutelogout4.py \
    bpermutelogout5.py \
    bpermutelogout6.py \
    bpermutelogout7.py \
    bpermutelogout8.py \
    bpermutelogout9.py \
    bpermutelogout10.py \
    bpermutelogout11.py \
    bpermutelogout12.py \
    bpermutelogout13.py \
    bpermutelogout14.py \
    bpermutelogout15.py \
    bpermutelogout16.py \
    bpermutelogout17.py \
    bpermutelogout18.py \
    bpermutelogout19.py \
    bpermutelogout20.py \
    bpermutelogout21.py \
    bpermutelogout22.py \
    bpermutelogout23.py \
    bpermutelogout24.py

notification_direct_tests := \
    direct1.py \
    direct2.py \
    direct3.py \
    direct4.py \
    direct5.py \
    direct6.py \
    direct7.py \
    direct8.py \
    direct9.py

notification_directlogout_tests := \
    dlogout1.py \
    dlogout2.py \
    dlogout3.py \
    dlogout4.py \
    dlogout5.py \
    dlogout6.py \
    dlogout7.py \
    dlogout8.py \
    dlogout9.py \
    dlogout10.py \
    dlogout11.py \
    dlogout12.py \
    dlogout13.py \
    dlogout14.py \
    dlogout15.py \
    dlogout16.py \
    dlogout17.py \
    dlogout18.py \
    dlogout19.py

notification_pb_tests := \
    primebroker1.py \
    primebroker2.py \
    primebroker3.py \
    primebroker4.py \
    primebroker5.py \
    primebroker6.py \
    primebroker7.py \
    primebroker8.py \
    primebroker9.py \
    primebroker10.py \
    primebroker11.py \
    primebroker12.py \
    primebroker13.py \
    primebroker14.py \
    primebroker15.py \
    primebroker16.py \
    amendpb1.py \
    amendpb2.py \
    amendpb3.py \
    amendpb4.py \
    amendpb5.py \
    amendpb6.py \
    amendpb7.py \
    amendpb8.py \
    amendpb9.py \
    amendpb10.py \
    amendpb11.py \
    amendpb12.py \
    amendpb13.py \
    amendpb14.py \
    amendpb15.py \
    amendpb16.py \
    amendpb17.py \
    amendpb18.py \
    amendpb19.py \
    amendpb20.py \
    amendpb21.py \
    amendpb22.py \
    amendpb23.py \
    amendpb24.py \
    amendpb25.py \
    amendpb26.py

notification_pblogout_tests := \
    plogout1.py \
    plogout2.py \
    plogout3.py \
    plogout4.py \
    plogout5.py \
    plogout6.py \
    plogout7.py \
    plogout8.py \
    plogout9.py \
    plogout10.py \
    plogout11.py \
    plogout12.py \
    plogout13.py \
    plogout14.py \
    plogout15.py \
    plogout16.py \
    plogout17.py \
    plogout18.py \
    plogout19.py \
    plogout20.py \
    plogout21.py \
    plogout22.py \
    plogout23.py \
    plogout24.py \
    plogout25.py \
    plogout26.py \
    plogout27.py \
    plogout28.py \
    plogout29.py \
    plogout30.py \
    plogout31.py \
    plogout32.py \
    plogout33.py

notification_internal_tests := \
    dinternal1.py \
    dinternal2.py \
    dinternal3.py \
    dinternal4.py \
    dinternal5.py \
    dinternal6.py

notification_singlesided_tests := \
    $(notification_novations_singlesided_tests) \
    $(notification_novations_singlesidedlogout_tests) \
    bsinglesidedlogout.py \
    brokeredsinglesided.py \
    psinglesided.py \
    dsinglesided.py

ifndef nologinouttests
# skip log in/out tests if nologinouttests=1 is given
notification_all_tests := \
    $(notification_directlogout_tests) \
    $(notification_novationlogout_tests) \
    $(notification_brokerlogout_tests) \
    $(notification_pblogout_tests) \
    $(notification_novationconsentrplogout_tests) \
    $(notification_novations_singlesidedlogout_tests) \
    clogout1.py \
    clogout2.py \
    clogout3.py \
    mlogout.py \
    pmlogout.py \
    elogout.py \
    bsinglesidedlogout.py
endif

notification_all_tests += \
    $(notification_direct_tests) \
    $(notification_novation_tests) \
    $(notification_broker_tests) \
    $(notification_pb_tests) \
    $(notification_novationconsentcredit_tests) \
    $(notification_novationconsentrpaffirm_tests) \
    $(notification_novationconsentrates_tests) \
    $(notification_draftnovations_tests) \
    $(notification_novations_singlesided_tests) \
    $(notification_internal_tests) \
    clear.py \
    matching.py \
    privatematching.py \
    exercise.py \
    brokeredsinglesided.py \
    psinglesided.py \
    dsinglesided.py \
    backload.py \
    gsam.py

novation_all_tests := \
    $(notification_novation_tests) \
    $(notification_novationlogout_tests) \
    $(notification_novationconsentcredit_tests) \
    $(notification_novationconsentrpaffirm_tests) \
    $(notification_novationconsentrates_tests) \
    $(notification_draftnovations_tests) \
    $(notification_novationconsentrplogout_tests) \
    $(notification_novations_singlesided_tests) \
    $(notification_novations_singlesidedlogout_tests)

direct_all_tests := \
    clear.py \
    gsam.py \
    clogout1.py \
    clogout2.py \
    clogout3.py \
    $(notification_direct_tests) \
    $(notification_directlogout_tests) \
    $(notification_internal_tests) \
    dsinglesided.py

clearing_all_tests := \
    clear.py \
    clogout1.py \
    clogout2.py \
    clogout3.py

matching_all_tests := \
    matching.py \
    privatematching.py \
    mlogout.py \
    pmlogout.py \
    backload.py

pb_all_tests := \
    $(notification_pb_tests) \
    $(notification_pblogout_tests) \
    psinglesided.py

loginlogout_all_tests := \
    $(notification_directlogout_tests) \
    $(notification_brokerlogout_tests) \
    $(notification_pblogout_tests) \
    $(notification_novationlogout_tests) \
    $(notification_novationconsentrplogout_tests) \
    $(notification_novations_singlesidedlogout_tests) \
    mlogout.py \
    clogout1.py \
    clogout2.py \
    clogout3.py \
    elogout.py \
    pmlogout.py \
    bsinglesidedlogout.py

broker_all_tests := \
    $(notification_brokerlogout_tests) \
    $(notification_broker_tests) \
    bsinglesidedlogout.py \
    brokeredsinglesided.py \

ifndef nonotificationtests
api_tests := $(notification_all_tests)
endif

include $(footer)

# 'make test.api.novations' runs the novation tests only
pyapi_novation_test_results := $(notification_novation_tests:%.py=$(blddir)%.apiok)
test.api.novations : $(pyapi_novation_test_results)

# 'make test.api.nlogout' runs the novation logout tests only
pyapi_novationlogout_test_results := $(notification_novationlogout_tests:%.py=$(blddir)%.apiok)
test.api.nlogout : $(pyapi_novationlogout_test_results)

# 'make test.api.novationconsentcredit' runs the novation consent credit tests only
pyapi_novationconsentcredit_test_results := $(notification_novationconsentcredit_tests:%.py=$(blddir)%.apiok)
test.api.novationconsentcredit : $(pyapi_novationconsentcredit_test_results)

# 'make test.api.novationconsentrpaffirm' runs the novation consent rp tests only
pyapi_novationconsentrpaffirm_test_results := $(notification_novationconsentrpaffirm_tests:%.py=$(blddir)%.apiok)
test.api.novationconsentrpaffirm : $(pyapi_novationconsentrpaffirm_test_results)

# 'make test.api.novationconsentrplogout' runs the novation consent rp (with logout) tests only
pyapi_novationconsentrplogout_test_results := $(notification_novationconsentrplogout_tests:%.py=$(blddir)%.apiok)
test.api.novationconsentrplogout : $(pyapi_novationconsentrplogout_test_results)

# 'make test.api.ncrpuniamend' runs the novation consent rp (with uniamend) tests only
pyapi_ncrpuniamend_test_results := $(notification_ncrpuniamend_tests:%.py=$(blddir)%.apiok)
test.api.ncrpuniamend : $(pyapi_ncrpuniamend_test_results)

# 'make test.api.novationconsentrates' runs the novation consent rates tests only
pyapi_novationconsentrates_test_results := $(notification_novationconsentrates_tests:%.py=$(blddir)%.apiok)
test.api.novationconsentrates : $(pyapi_novationconsentrates_test_results)

# 'make test.api.draftnovations' runs the draft novation tests only
pyapi_draftnovations_test_results := $(notification_draftnovations_tests:%.py=$(blddir)%.apiok)
test.api.draftnovations : $(pyapi_draftnovations_test_results)

# 'make test.api.broker' runs the broker tests only
pyapi_broker_test_results := $(notification_broker_tests:%.py=$(blddir)%.apiok)
test.api.broker : $(pyapi_broker_test_results)

# 'make test.api.brokerlogout' runs the broker login/logout tests only
pyapi_brokerlogout_test_results := $(notification_brokerlogout_tests:%.py=$(blddir)%.apiok)
test.api.brokerlogout : $(pyapi_brokerlogout_test_results)

# 'make test.api.direct' runs the direct tests only
pyapi_direct_test_results := $(notification_direct_tests:%.py=$(blddir)%.apiok)
test.api.direct : $(pyapi_direct_test_results)

# 'make test.api.directlogout' runs the direct login/logout tests only
pyapi_directlogout_test_results := $(notification_directlogout_tests:%.py=$(blddir)%.apiok)
test.api.directlogout : $(pyapi_directlogout_test_results)

# 'make test.api.pb' runs the prime broker tests only
pyapi_pb_test_results := $(notification_pb_tests:%.py=$(blddir)%.apiok)
test.api.pb : $(pyapi_pb_test_results)

# 'make test.api.pblogout' runs the prime broker login/logout tests only
pyapi_pblogout_test_results := $(notification_pblogout_tests:%.py=$(blddir)%.apiok)
test.api.pblogout : $(pyapi_pblogout_test_results)

# 'make test.api.novation_all' runs the all novation notification tests only
pyapi_novation_all_test_results := $(novation_all_tests:%.py=$(blddir)%.apiok)
test.api.novation_all : $(pyapi_novation_all_test_results)

# 'make test.api.loginlogout' runs the all login/out notification tests only
pyapi_loginlogout_all_test_results := $(loginlogout_all_tests:%.py=$(blddir)%.apiok)
test.api.loginlogout : $(pyapi_loginlogout_all_test_results)

# 'make test.api.nsinglesided' runs the all novations single sided notification tests only
pyapi_novations_singlesided_test_results := $(notification_novations_singlesided_tests:%.py=$(blddir)%.apiok)
test.api.nsinglesided : $(pyapi_novations_singlesided_test_results)

# 'make test.api.nsseelogout' runs all novations single sided notification logout/login tests only
pyapi_novations_singlesidedlogout_test_results := $(notification_novations_singlesidedlogout_tests:%.py=$(blddir)%.apiok)
test.api.nsseelogout : $(pyapi_novations_singlesidedlogout_test_results)

# 'make test.api.notifications.internal' runs all notification internal deal tests only
pyapi_internal_test_results := $(notification_internal_tests:%.py=$(blddir)%.apiok)
test.api.notifications.internal : $(pyapi_internal_test_results)

# 'make test.api.notifications.singlesided' runs all notification single sided deal tests only
pyapi_singlesided_test_results := $(notification_singlesided_tests:%.py=$(blddir)%.apiok)
test.api.notifications.singlesided : $(pyapi_singlesided_test_results)

# 'make test.api.notifications.broker_all' runs all notification broker tests only
pyapi_broker_all_test_results := $(broker_all_tests:%.py=$(blddir)%.apiok)
test.api.notifications.broker_all : $(pyapi_broker_all_test_results)

# 'make test.api.notifications.direct_all' runs all notification direct tests only
pyapi_direct_all_test_results := $(direct_all_tests:%.py=$(blddir)%.apiok)
test.api.notifications.direct_all : $(pyapi_direct_all_test_results)

# 'make test.api.notifications.matching_all' runs all notification matching tests only
pyapi_matching_all_test_results := $(matching_all_tests:%.py=$(blddir)%.apiok)
test.api.notifications.matching_all : $(pyapi_matching_all_test_results)

# 'make test.api.notifications.pb_all' runs all notification pb tests only
pyapi_pb_all_test_results := $(pb_all_tests:%.py=$(blddir)%.apiok)
test.api.notifications.pb_all : $(pyapi_pb_all_test_results)

# 'make test.api.notifications.clearing_all' runs all notification clearing tests only
pyapi_clearing_all_test_results := $(clearing_all_tests:%.py=$(blddir)%.apiok)
test.api.notifications.clearing_all : $(pyapi_clearing_all_test_results)

# 'make test.api.notifications' runs the notification tests.
pyapi_notification_test_results := $(notification_all_tests:%.py=$(blddir)%.apiok)
test.api.notifications : $(pyapi_notification_test_results)

