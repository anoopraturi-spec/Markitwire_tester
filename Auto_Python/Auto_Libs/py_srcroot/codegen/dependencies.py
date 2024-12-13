#!/usr/bin/python

import sys

def IsTargetOutOfDate(targets, dependencies):
    """ Determine if any target file in 'targets' is missing or newer
        than any in 'dependencies'"""
    if sys.platform.find('win') == -1:
        return True # On *nix, make only invokes us if the target needs building

    import os

    for t in targets:
        if not os.path.isfile(t):
            return True # Target doesn't exist -> out of date
        target_timestamp = os.stat(t).st_mtime
        for d in dependencies:
            if os.stat(d).st_mtime > target_timestamp:
                return True # Dependency newer than target -> out of date
    return False

