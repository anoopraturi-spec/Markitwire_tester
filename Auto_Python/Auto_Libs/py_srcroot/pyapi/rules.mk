include $(header)

python_tests := \
    swxml.py

include $(footer)

include $(sub_rules)

#
# Rule to create a file containing a list of pyapi tests to run.
#
# test.api contains the list of API test result files from these we
# can get the corresponding scripts. But this list also contains
# repo.ok. We only want the %.py files.
#
pyapi_test_files_content = $(filter %.py,$(test.api:$(bldroot)%.apiok=%.py))

$(bldroot)pyapi_test_files.txt: $(filter py_srcroot/pyapi/%,$(MAKEFILELIST)) | $(mkdir)
	$(QUIETEN) { $(pyapi_test_files_content:%=echo %;) } > $@

$(pkg_pfx)_pyapi_test_files.txt: $(bldroot)pyapi_test_files.txt | $(mkdir)
	$(QUIETEN) cp -f $< $@ && chmod 444 $@

.PHONY: pyapi_test_files.release
pyapi_test_files.release: $(pkg_pfx)_pyapi_test_files.txt
