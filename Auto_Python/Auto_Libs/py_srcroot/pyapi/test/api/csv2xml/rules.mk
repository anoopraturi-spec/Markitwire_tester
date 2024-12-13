
include $(header)

api_tests := \
    match.py \
    backload.py \
    backload1.py \
    backload2.py \
    backload3.py \
    backload4.py


# 'make test.api.backload' runs all backloading tests
backload_all_tests_results := $(api_tests:%.py=$(blddir)%.apiok)
test.api.backload : $(backload_all_tests_results)

include $(footer)
