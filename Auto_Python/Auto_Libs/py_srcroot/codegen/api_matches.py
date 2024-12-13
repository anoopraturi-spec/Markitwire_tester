import apipatterns

if __name__ == "__main__":
    from optparse import OptionParser, make_option
    import os
    options, args = OptionParser(
        option_list=[
            make_option(
                "-H",
                "--header",
                help="header file to scan",
                action="append",
                default=['sw_api_inc/sw_api.h', 'sw_api/api_private.h'])
            ]
        ).parse_args()

    def matched(f): print f[0].lower()

    class Gen(object):
        def __getattr__(self, name): return matched
        def actionN(self, n):        return matched
        def submitN(self, n):        return matched

    for f, t in apipatterns.generate(options.header, Gen()):
        t(f)
