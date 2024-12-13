if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet

    args = sys.argv
    args.append('--with-coverage')
    args.append('--cover-erase')
    args.append('--cover-html')
    args.append('--cover-package=platform_unification.trade_messages.message_key.message_key')
    NoseTestSet(src_file=os.path.join('trade_messages', 'message_key', 'tests',
                                      'test_message_key.py'),
                test_level='Integrity',
                args=sys.argv)