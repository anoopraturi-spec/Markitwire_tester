include $(header)

# Automatically find the tests in this directory
api_tests := $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*.py))
#api_tests := $(filter-out ice_mini_blocks.py,$(api_tests))

include $(footer)
