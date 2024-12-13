include $(header)

api_tests := apishell.py

include $(footer)

$(api_tests_ok): $$(apishellexe)

include $(sub_rules)
