include $(header)

# Automatically find the tests in this directory
api_tests := $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*.py))

sample_trades := \
    $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*swdml.xml)) \
    $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*swbml.xml))

include $(footer)

# 'make test.api.bugs' runs just the bug tests
test.api.bugs : $(api_tests_ok)

