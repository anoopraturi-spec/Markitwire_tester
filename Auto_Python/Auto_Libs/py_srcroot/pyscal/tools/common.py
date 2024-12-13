from pyapi.swxml import Parse, Print
import difflib
import os
import sys

class ListForker(object):
    """Orchestrates forking to divide up a list

    Implements the context manager protocol such that when initialised
    with a list and a maximum number of jobs it will fork the current
    process, splitting the list in two repeatedly until the number
    of elements in each process's list is not more then the maximum
    number of jobs
    """

    # Protection against accidentally bringing the box down
    MAX_FORK_DEPTH = 5

    def __init__(self, jobs, max_jobs):
        self.jobs = jobs
        self.max_jobs = max_jobs
        self.am_child = False
        self.child_pids = []
        self.child_process_failed = True # fail if checked before __exit__
        self.current_fork_depth = 0

    def __enter__(self):
        fork_every = int(self.max_jobs) if self.max_jobs else None
        if fork_every and fork_every > 1 and sys.platform.find('win') == -1:
            while len(self.jobs) > fork_every and self.current_fork_depth < self.MAX_FORK_DEPTH:
                child_pid = os.fork()
                self.current_fork_depth += 1
                if child_pid == 0:
                    self.am_child = True
                    self.child_pids = []
                    self.jobs = self.jobs[len(self.jobs)/2:]
                else:
                    self.child_pids.append(child_pid)
                    self.jobs = self.jobs[:len(self.jobs)/2]
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        failure = False
        for child_pid in self.child_pids:
            _, child_status = os.waitpid(child_pid, 0)
            if child_status != 0:
                failure = True
        self.child_process_failed = failure

def xmlFileDiff(xml, filename):
    """Returns diff between xml (as a string) and xml in file"""
    result_xml = Parse(xml)

    # Create a list of lines for the expected and result XMLs to feed to difflib
    control_xml = Parse(open(filename).read())
    control_lines, result_lines = \
        [[ l for l in Print(xml).replace('><', '>\n<').splitlines() if l]
         for xml in control_xml, result_xml]
    # Perform diff
    diff_lines = [
        l for l in difflib.unified_diff(
            control_lines,
            result_lines,
            fromfile=filename,
            tofile='<generated>')]
    return diff_lines
    #if diff_lines:
    #    print 'error: diffs encountered processing "%s"' % swml_filename
    #    print '\n'.join(diff_lines)
    #    raise DiffException()
    #else:
    #    if options.verbose:
    #        print 'No diffs'


