
class EnvConfig(object):

    host_url = 'https://rig3-dms.mserv.local'

    community_prefix = 'TST154'

    ow_rw_admin1_username = community_prefix + 'bankAowrwadmin1'

    dapi_user1 = community_prefix + 'bankAdapi1'
    dapi_user1_fullname = community_prefix + 'bankAdealerapi1'
    dapi_user2 = community_prefix + 'bankAdapi2'

    le1 = community_prefix + 'bklegalentityA1'
    le2 = community_prefix + 'bklegalentityA2'
    book1 = 'Book1'

    def __init__(self):
        pass

config=EnvConfig()
