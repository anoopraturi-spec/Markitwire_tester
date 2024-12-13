include $(header)
include $(footer)

# Ensure pdf_fixedattributes.cpp is updated to match the source templates
.PHONY: check_fixedattributes
check_fixedattributes:
	$(QUIETEN)$(tgt_python) $(srcroot)py_srcroot/codegen/gen_pdf_fixedattributes.py --check

pdfchecks:: check_fixedattributes

include $(sub_rules)
