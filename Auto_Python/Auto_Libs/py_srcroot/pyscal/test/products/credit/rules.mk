include $(header)

ifdef flaky_tests

python_tests := $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*.py))

endif

include $(footer)
