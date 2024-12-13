include $(header)

mock_sdr_django_port := 11111
mock_sdr_oracle_database := "DEV_T"
mock_sdr_oracle_user := "mock_sdr"
mock_sdr_oracle_password := "yXydPQW7L2"
mock_sdr_gtw_db_login="gtr_link_owner/gk15aiu@DEV01GTW"

.PHONY: mock_sdr.clean mock_sdr.setup mock_sdr.start mock_sdr.stop

$(bldroot)$(module)/%.sh: $(module)/%.sh | $(mkdir)
	cp -rf $(<D)/* $(@D)

mock_sdr.clean: $(bldroot)$(module)/clean.sh
	cd $(<D); sh $(<F)

# Path for Virtualenv. Only setup.sh needs it. Once VE is up, path to
# VE's python binaries will be added when `source ./bin/activate` is run.
mock_sdr.setup: export PATH := $(PATH):$(tgt_python_root)/bin

mock_sdr.setup: $(bldroot)$(module)/setup.sh
	cd $(<D); sh $(<F) -t $(mock_sdr_django_port) \
                       -g $(mock_sdr_gtw_db_login) \
                       -d $(mock_sdr_oracle_database) \
                       -u $(mock_sdr_oracle_user) \
                       -p $(mock_sdr_oracle_password) \
                       -s $(bldroot)

mock_sdr.start: $(bldroot)$(module)/start.sh
	cd $(<D); sh $(<F)

mock_sdr.stop: $(bldroot)$(module)/stop.sh
	cd $(<D); sh $(<F)

include $(footer)
