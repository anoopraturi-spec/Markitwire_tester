.PHONY: generate_pyapi_reports

generate_pyapi_reports: $(blddir)repo.ok 

$(module).reports = $(py_srcroot/pyapi/test/api/reporting_targets)

$(blddir)repo.ok: $(py_srcroot/pyapi/test/api/reporting_targets)

py_srcroot/pyscal/tools/repo.ok := $(blddir)repo.ok
test.api += $(py_srcroot/pyscal/tools/repo.ok)
