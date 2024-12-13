import nose
import sys
import os
from core.plugins import AttributeCoverageReport
from core.logs import Logger, logged
from platform_unification.common.env_config import env_config


log = Logger().get_logger()


@logged()
def run_nose(args=None):
    if not args:
        args = list()
    args.append("-vsd")
    args.append("--with-attribute-coverage-report")
    args.append("--nologcapture")
    #argv.insert(-1, "--collect-only")
    args.insert(0, "fake")
    # for debug purposes
    #argv.insert(1, '--report-type=ComponentCoverage')
    #argv.insert(1, '--report-file=test.html')
    #print 'final arguments: {}'.format(argv)

    nose.main(argv=args, addplugins=[AttributeCoverageReport()])


@logged()
def NoseTestSet(src_file, class_=None, story=None, test_level=None, product=None, args=None):
    """
    Function for generating nose run command based on filter details provided
    """
    run_args = list()
    run_args.append('{file}{class_}'.format(file=os.path.join(env_config.pu_base_path, src_file),
                                            class_='' if not class_ else ':{}'.format(class_)))
    filter_ = []
    if story:
        filter_.append('story={}'.format(story))
    if test_level:
        filter_.append('test_level={}'.format(test_level))
    if product:
        filter_.append('product={}'.format(product))
    if filter_:
        run_args.append('--filter-tests')
        run_args.append(','.join(filter_))

    for arg_ in args[1:]:
        run_args.append(arg_)
    log.debug('NoseTestSet arguments: {}'.format(run_args))
    run_nose(run_args)


if __name__ == '__main__':
    run_nose(sys.argv)
