define upper
$(shell echo $1 | tr a-z A-Z)
endef

dbtest:
	$(tgt_python) py_srcroot/db/run_db_tests.py

include $(sub_rules)
