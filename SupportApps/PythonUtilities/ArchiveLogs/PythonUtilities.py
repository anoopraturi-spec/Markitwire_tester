import zipfile
import os
import time


class PythonUtilities:
    def ZipOldFiles(self,sPath):
        import os, zipfile, time
        now = time.time()
        for sFilename in os.listdir(sPath):
            basename, ext = os.path.splitext(sFilename)
            sFilename= os.path.join(sPath, sFilename)
            if ext.lower().endswith('zip'): continue
            if os.stat(sFilename).st_mtime < now - 1 * 86400:
                if os.path.isfile(sFilename):
                    print sFilename
                sZipFile = zipfile.ZipFile('%s.zip' %sFilename,'w',compression=zipfile.ZIP_DEFLATED)
                ##time.sleep(1)
                sZipFile.write(sFilename)
                os.remove(os.path.join(sPath, sFilename))
                sZipFile.close()

def main():
    Utilities = PythonUtilities()
    Path = '\\filerc-wyn\robots\Logs' ##this has to be changed
    Utilities.ZipOldFiles(Path)

main()
