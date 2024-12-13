user := $(call upper, $(lastword $(subst /, ,$(dir $(call this_makefile)))))
testdb := $(call upper,$(or $(db),$(build_p4_branch)))

dbtest: export SW_DB_PYTESTS_$(user)_DATABASE=$(testdb)
dbtest: export SW_DB_PYTESTS_$(user)_USERNAME=$(user)

# Passwords are different in Sandpits and Dev DBs
ifeq (,$(findstring SND, $(testdb)))
    dbtest: export SW_DB_PYTESTS_$(user)_PASSWORD=rnx501t
else
    dbtest: export SW_DB_PYTESTS_$(user)_PASSWORD=$(user)
endif