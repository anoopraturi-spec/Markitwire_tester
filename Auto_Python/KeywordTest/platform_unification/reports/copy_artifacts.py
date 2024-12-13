import os
import requests
import shutil
import urllib2
import errno
from bs4 import BeautifulSoup
from core.logs import Logger, logged
from core.utils import assertIsNotNone


class BambooArtifacts(object):
    def __init__(self):
        self.log = Logger().get_logger()

    @logged()
    def copy_artifacts(self):
        """
        returns list of files with a pickle extension from the bamboo build artifact url for the supplied build number
        """
        bamboo_url = os.getenv('BAMBOO_SERVER_URL', 'http://10.75.208.30:8085') #ms00989.mserv.local
        build_number = os.getenv('bamboo_buildNumber', None)
        build_plan = os.getenv('bamboo_planKey', None)
        files = []

        assertIsNotNone(build_number, msg='Build Number cannot be None. Failed to get env var bamboo_buildNumber')
        assertIsNotNone(build_plan, msg='Build Plan cannot be None. Failed to get env var bamboo_planKey')

        def get_job_keys():
            job_keys = []
            job_keys_url = bamboo_url + '/artifact/{build_plan}/'.format(build_plan=build_plan)
            self.log.info('Parsing Job Key URL: {}'.format(job_keys_url))
            page = requests.get(job_keys_url).text
            soup = BeautifulSoup(page, 'html.parser')
            for node in soup.find_all('a'):
                if 'Parent Directory' not in node.text:
                    job_keys.append(node.text)
            return job_keys

        def get_artifact_folder(job_key):
            artifact_dirs = []
            artifact_dirs_url = bamboo_url + '/artifact/{build_plan}/{job_key}/build-{build_num}/'.format(
                    build_plan=build_plan,
                    job_key=job_key,
                    build_num=build_number)
            self.log.info('Parsing Artifact Folder URL: {}'.format(artifact_dirs_url))
            page = requests.get(artifact_dirs_url).text
            soup = BeautifulSoup(page, 'html.parser')
            for node in soup.find_all('a'):
                if 'Parent Directory' not in node.text:
                    artifact_dirs.append(node.text)
            return artifact_dirs

        def get_artifact_subdir(job_key, artifact_dir):
            artifact_subdirs = []
            artifact_subdirs_url = bamboo_url + '/artifact/{build_plan}/{job_key}/build-{build_num}/{artifact_dir}/{build_num}/'.format(
                    build_plan=build_plan,
                    job_key=job_key,
                    build_num=build_number,
                    artifact_dir=artifact_dir)
            self.log.info('Parsing Artifact SubDir URL: {}'.format(artifact_subdirs_url))
            page = requests.get(artifact_subdirs_url).text
            soup = BeautifulSoup(page, 'html.parser')
            for node in soup.find_all('a'):
                if 'Parent Directory' not in node.text:
                    artifact_subdirs.append(node.text)
            return artifact_subdirs

        def get_files_list():
            for job_key in get_job_keys():
                for artifact_dir in get_artifact_folder(job_key):
                    for sub_dir in get_artifact_subdir(job_key, artifact_dir):
                        build_artifacts_url = bamboo_url + \
                                          '/artifact/{build_plan}/{job_key}/build-{build_num}/{artifact_dir}/{build_num}/{sub_dir}'.format(
                                                  build_plan=build_plan,
                                                  job_key=job_key,
                                                  build_num=build_number,
                                                  artifact_dir=artifact_dir,
                                                  sub_dir=sub_dir)
                        self.log.info('Parsing Artifact URL: {}'.format(build_artifacts_url))
                        page = requests.get(build_artifacts_url).text
                        soup = BeautifulSoup(page, 'html.parser')
                        for node in soup.find_all('a'):
                            if 'Parent Directory' not in node.text:
                                files.append(bamboo_url + node.get('href'))
            return files

        def download_file(url):
            def ensure_dir(dirname):
                """
                Ensure that a named directory exists; if it does not, attempt to create it.
                """
                try:
                    os.makedirs(dirname)
                except OSError, e:
                    if e.errno != errno.EEXIST:
                        raise
            self.log.debug('Downloading file: {}'.format(url))
            try:
                url_data = url.split('/')
                #{build_plan}/{job_key}/build-{build_num}/{artifact_dir}/{build_num}/{sub_di
                job_key = url_data[-6]
                artifact_dir = url_data[-4]
                sub_dir = url_data[-2]
                file_name = url_data[-1]
                u = urllib2.urlopen(url)
                output_dir = os.path.join(r'\\filerc-wyn\robots\Unification\Artifacts',
                                          build_plan,
                                          job_key,
                                          'build-{}'.format(build_number),
                                          artifact_dir,
                                          build_number,
                                          sub_dir)
                ensure_dir(output_dir)
                with open(os.path.join(output_dir, file_name), 'wb+') as f:
                    meta = u.info()
                    file_size = int(meta.getheaders("Content-Length")[0])
                    print "Downloading: %s Bytes: %s" % (file_name, file_size)

                    file_size_dl = 0
                    block_sz = 8192
                    while True:
                        buffer = u.read(block_sz)
                        if not buffer:
                            break

                        file_size_dl += len(buffer)
                        f.write(buffer)
                        status = r"%10d  [%3.2f%%]" % (file_size_dl, file_size_dl * 100. / file_size)
                        status = status + chr(8)*(len(status)+1)
                        print status,
            except Exception as e:
                self.log.error(e.message)


        def copy_all_files():
            for file_ in get_files_list():
                download_file(file_)

        copy_all_files()


if __name__ == '__main__':
    os.environ['bamboo_buildNumber'] = '85'
    os.environ['bamboo_planKey'] = 'MCPTES-SAN'
    BambooArtifacts().copy_artifacts()

