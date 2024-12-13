"""
"""
import sys


def main(args):
    from auto_xml import compareXML

    exitCode = compareXML(args.xml1, args.xml2, args.exceptionList)
    sys.exit(exitCode)

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--xml1', help='XML1 filepath')
    parser.add_argument('--xml2', help='XML2 filepath')
    parser.add_argument('--exceptionList', help='XPATH Exception filepath')

    args = parser.parse_args()

    try:
        main(args)
    except Exception, e:
        print(e)
