import os
import glob
import time

def wait_for_xunit_reports():
    ## Debug Stuff
    report_dir = os.getenv('QA_TEST_REPORTS', None)
    if report_dir is None:
        print 'DEBUG: Setting bamboo env vars for report dir'

    def get_file_sizes(dir_):
        file_sizes = {}
        os.chdir(report_dir)
        for file in glob.glob("*.xml"):
            file_sizes[file] = os.stat(file).st_size
        if not file_sizes:
            # hmm what to do here?
            return None
        return file_sizes

    # Get initial file sizes
    initial_files = get_file_sizes(report_dir)

    size_changed = True
    while size_changed:
        print 'sleeping...'
        time.sleep(2)
        print 'getting latest file sizes...'
        latest_files = get_file_sizes(report_dir)
        if initial_files == latest_files:
            # Files are the same
            print 'files sizes match'
            size_changed = False
        else:
            print 'files sizes dont match'
            initial_files = get_file_sizes(report_dir)

if __name__ == "__main__":
    wait_for_xunit_reports()