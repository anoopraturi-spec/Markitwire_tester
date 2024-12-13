include $(header)

python_tests := teststablequeue.py

#$(patsubst $(srcdir)%,%,$(wildcard $(srcdir)*.py))

include $(footer)

include $(sub_rules)

