include $(header)

# Run these tests before others since they take longer than most
run_these_tests_first := true

# SWDML
swdml_direct_tests := \
    $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)swdml?.py))

swdml_novate_tests := \
    $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*swdml?_novate.py)) \
    $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*swdml??_novate.py))

swdml_backloadnovate_tests := \
    $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)swdml?_backloadnovate.py))

swdml_remaining_novate_tests := \
    $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*_remaining_novate.py))

swdml_pb_tests := \
    $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*_primebroker.py))

swdml_all_tests := \
    $(swdml_direct_tests) \
    $(swdml_novate_tests) \
    $(swdml_backloadnovate_tests) \
    $(swdml_remaining_novate_tests) \
    $(swdml_pb_tests) \
    swdml1_otcsummary.py

# SWBML

swbml_all_tests := \
    $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)swbml*.py))

ifndef noexpensivetests
# Run all tests by default
api_tests := $(swdml_all_tests) $(swbml_all_tests)
else
# Just run a subset when noexpensivetests=1 is given
api_tests := \
    swdml1.py \
    swdml1_novate.py \
    swdml1_backloadnovate.py \
    swdml1_primebroker.py \
    swdml1_remaining_novate.py \
    swbmlstrategies.py \
    swbml1.py
endif

# Useful targets for running subsets of the swml tests

test.api.swdml : $(swdml_all_tests:%.py=$(blddir)%.apiok)

test.api.swdml.direct : $(swdml_direct_tests:%.py=$(blddir)%.apiok)

test.api.swdml.novate : $(swdml_novate_tests:%.py=$(blddir)%.apiok)

test.api.swdml.backloadnovate : $(swdml_backloadnovate_tests:%.py=$(blddir)%.apiok)

test.api.swdml.remaining_novate : $(swdml_remaining_novate_tests:%.py=$(blddir)%.apiok)

test.api.swdml.pb : $(swdml_pb_tests:%.py=$(blddir)%.apiok)

test.api.swbml : $(swbml_all_tests:%.py=$(blddir)%.apiok)

test.api.swml : $(api_tests:%.py=$(blddir)%.apiok)

include $(footer)

