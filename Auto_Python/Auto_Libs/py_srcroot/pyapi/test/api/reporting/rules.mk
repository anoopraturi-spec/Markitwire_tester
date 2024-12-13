include $(header)

# Run these tests before others since they take longer than most
run_these_tests_first := true

api_tests := \
    clearing_regulatory_reporting.py \
    df_rates_1.py \
    rates_gtr_1.py \
    rates_gtr_2.py \
    rates_gtr_3.py \
    rates_gtr_4.py \
    rates_gtr_5.py \
    rates_gtr_6.py \
    rates_gtr_7.py \
    rates_gtr_8.py \
    rates_gtr_9.py \
    rates_gtr_10.py \
    rates_gtr_11.py \
    df_credit_1.py \
    df_credit_2.py \
    df_credit_3.py \
    credit_gtr.py \
    df_equities_1.py \
    df_equities_2.py \
    df_equities_3.py \
    df_equities_4.py \
    es_credit_1.py \
    es_credit_2.py \
    es_equities_1.py \
    es_equities_2.py \
    es_equities_3.py \
    es_generic_1.py \
    generic_gtr_1.py \
    equities_gtr.py \
    jf_credit_1.py \
    esma_clearing_reporting.py

ifndef nomcreportingchecks
api_tests := \
    $(api_tests) \
    mandatory_clearing_1.py \
    mandatory_clearing_2.py \
    mandatory_clearing_3.py
endif

ifndef noexpensivetests
# These tests take considerably longer to run
# so kick them off first
api_tests := \
    rates_gtr_1.py \
    $(api_tests) 
endif

# 'make test.api.reporting' runs all reporting tests
reporting_all_tests_results := $(api_tests:%.py=$(blddir)%.apiok)
test.api.reporting : $(reporting_all_tests_results)

include $(footer)

