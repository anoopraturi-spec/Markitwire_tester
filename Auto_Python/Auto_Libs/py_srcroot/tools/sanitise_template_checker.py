
import sys
import shutil

from P4 import P4
import sanitise_templates


# A directory on p4 server to store specific files submitted under the templates folder  temporarily.
tmp_dir = 'tmp/sanitise_template_checker'



def get_p4_submission():
    # Connect to p4 server
    changelist = sys.argv[1]
    #changelist = 185936
    p4 = P4()
    p4.connect()
    # Get files under the templates folder; ignore deleted files
    descrip = p4.run('describe', '-s', changelist)[0]
    templatefiles = [f for i, f in enumerate(descrip['depotFile'])
                if f.endswith('diff') or f.endswith('type') or f.endswith('header') and descrip['action'][i] not in ('delete', 'move/delete')]
    # Exit if no specific files under the templates folder is submitted
    if not templatefiles:
        sys.exit()
    # Generate tmp files on p4 server side to feed sanitise_template.py
    tmp_files = []
    for afile in templatefiles:
        tmp_file = afile.replace('//depot', tmp_dir)
        tmp_files.append(tmp_file)
        # Generate the tmp file
        p4.run('print', '-o', tmp_file, '-q', '%s@=%s' % (afile, changelist))
    # Disconnect from p4 server
    p4.disconnect()

    return tmp_files


if __name__ == '__main__':
    files = get_p4_submission()
    # Run sanitise templates on specific files under the templades directory
    # By default --check=False so it will remove any white spaces present rather than displaying it
    sanitise_templates.SanitiseTemplates(files, check=True)
    shutil.rmtree(tmp_dir)

