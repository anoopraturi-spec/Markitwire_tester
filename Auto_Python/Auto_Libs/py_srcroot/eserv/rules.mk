include $(header)

python_tests := $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)test_*.py))

include $(footer)
