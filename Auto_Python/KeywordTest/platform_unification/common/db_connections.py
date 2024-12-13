from core.oracle import OracleConnection
from core.logs import logged
from platform_unification.common.env_config import env_config


class RawPersistenceDB(OracleConnection):
    @logged()
    def __init__(self):
        self.enabled = self._check_raw_persistence_db_enabled()
        if self.enabled:
            # given a specific dsn connect to db
            host, port, sid = env_config.get_db_details_for_cluster()
            dsn = '(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={host})(PORT={port}))(CONNECT_DATA=(SID={sid})))'.format(
                host=host, port=port, sid=sid)
            ns = env_config.kubernetes_namespace
            username = '{ns}_mcp_rs_owner'.format(ns=ns)
            password = '{ns}_mcp_rs_owner'.format(ns=ns)
            super(RawPersistenceDB, self).__init__(dsn, username, password)
        else:
            self.log.info('Skipping Raw Persistence DB Connection as QA_DB_RAW_PERSISTENCE_ON is False')

    @logged()
    def _check_raw_persistence_db_enabled(self):
        return env_config.raw_persistence_db_enabled

    @logged()
    def closing_db(self):
        if self.enabled:
            super(RawPersistenceDB, self).closing_db()


class MatchingDB(OracleConnection):
    @logged()
    def __init__(self):
        self.enabled = self._check_matching_db_enabled()
        if self.enabled:
            # given a specific dsn connect to db
            host, port, sid = env_config.get_db_details_for_cluster()
            dsn = '(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={host})(PORT={port}))(CONNECT_DATA=(SID={sid})))'.format(
                host=host, port=port, sid=sid)
            ns = env_config.kubernetes_namespace
            username = '{ns}_mcp_ts_owner'.format(ns=ns)
            password = '{ns}_mcp_ts_owner'.format(ns=ns)
            super(MatchingDB, self).__init__(dsn, username, password)
        else:
            self.log.info('Skipping Matching DB Connection as QA_DB_MATCHING_ON is False')

    @logged()
    def _check_matching_db_enabled(self):
        return env_config.matching_db_enabled

    @logged()
    def closing_db(self):
        if self.enabled:
            super(MatchingDB, self).closing_db()


class ReferenceDataDB(OracleConnection):
    @logged()
    def __init__(self):
        self.enabled = self._check_referencedata_db_enabled()
        if self.enabled:
            # given a specific dsn connect to db
            host, port, sid = env_config.get_db_details_for_cluster()
            dsn = '(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={host})(PORT={port}))(CONNECT_DATA=(SID={sid})))'.format(
                host=host, port=port, sid=sid)
            ns = env_config.kubernetes_namespace
            username = '{ns}_mcp_rf_owner'.format(ns=ns)
            password = '{ns}_mcp_rf_owner'.format(ns=ns)
            super(ReferenceDataDB, self).__init__(dsn, username, password)
        else:
            self.log.info('Skipping Reference Data DB Connection as QA_DB_REFDATA_ON is False')

    @logged()
    def _check_referencedata_db_enabled(self):
        return env_config.ref_data_db_enabled

    @logged()
    def closing_db(self):
        if self.enabled:
            super(ReferenceDataDB, self).closing_db()


raw_persistence_db = RawPersistenceDB()
matching_db = MatchingDB()
refdata_db = ReferenceDataDB()
