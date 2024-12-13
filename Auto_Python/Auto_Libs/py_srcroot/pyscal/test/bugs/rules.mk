include $(header)

# Automatically find the tests in this directory
python_tests := $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*.py))

include $(footer)
