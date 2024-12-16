if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet

    args = sys.argv
    args.append('--with-coverage')
    args.append('--cover-erase')
    args.append('--cover-html')
    args.append('--cover-package=platform_unification.apps.redis_client.redis_client')
    NoseTestSet(src_file=os.path.join('apps', 'redis_client', 'tests',
                                      'test_redis.py'),
                test_level='Integrity',
                args=sys.argv)