include $(header)

python_tests := $(filter-out %mca_test.py, $(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*.py)))

include $(footer)
