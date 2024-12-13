include $(header)

# Automatically find the tests in this directory
api_tests := $(notdir $(wildcard $(srcdir)*.py))

include $(footer)
