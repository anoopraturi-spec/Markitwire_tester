include $(header)

python_tests := $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*.py))

include $(footer)
