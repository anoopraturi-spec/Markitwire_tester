include $(header)

# Automatically find the tests in this directory
api_tests := $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*.py))

include $(footer)

# 'make api_nonfunctional_tests' runs just the tests in this directory
api_nonfunctional_tests: $(api_tests_ok)

