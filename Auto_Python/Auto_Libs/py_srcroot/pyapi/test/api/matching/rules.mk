include $(header)

matching_tests := \
    otcs_matching.py \
    credit_matching.py \
    credit_matching_actions.py \
    credit_deal_compare.py \
    credit_rero_enriching.py \
    ClosestMatching.py \
    EqSwapMatching.py \
    EqSwapMatching_EU.py \
    SuggestMatch.py

api_tests := \
    $(matching_tests)

include $(footer)

pyapi_matching_test_results := $(matching_tests:%.py=$(blddir)%.apiok)
test.api.matching : $(pyapi_matching_test_results)

