ifeq ($(os:linux%=linux), linux)
ifeq ($(tgt_bits), 64)

include $(header)

lib             := pyapi_stats
custom_lib_name := _pyapi_stats
srcs            := pyapi_stats.cpp
includes        := $(tgt_python_inc)

include $(footer)

endif # ifeq ($(tgt_bits), 64)
endif # eq ($(os:linux%=linux), linux)
