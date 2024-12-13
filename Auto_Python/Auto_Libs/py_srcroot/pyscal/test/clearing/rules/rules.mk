include $(header)

python_clr_tests := $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*.py))

#
# Require a .ok file for every test that passes.
#
python_clr_tests_ok := $(python_clr_tests:%.py=$(blddir)%.ok)

$(python_clr_tests_ok):

test.pyclear:: $(python_clr_tests_ok);
#test.pyrules:: $(python_clr_tests_ok);

ifdef flaky_tests
    test:: test.pyclear;
endif

all_python_test_results += $(python_clr_tests_ok)

$(module)_targets += $(python_clr_tests_ok)

include $(footer)