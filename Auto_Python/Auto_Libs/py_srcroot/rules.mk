include $(header)
include $(footer)

.PHONY: ensure_no_sample_trades

ensure_no_sample_trades: $(srcroot)bldtools/python/ensure_no_sample_trades.py
	$(QUIETEN) $(tgt_python) $< $(srcroot)py_srcroot

test:: ensure_no_sample_trades

include $(sub_rules)
