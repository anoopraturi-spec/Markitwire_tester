from os.path import basename
from operator import itemgetter
from new import instancemethod

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import Parse, GetValue
from pyapi.test.api.swml.sampler import SampleProcessor, RunType, PARTICIPANT_NUMS
from pyapi.test.api.swml.sampler import GetSWBMLSamples, GetSWDMLSamples, GetSWBMLStrategySamples
from test_common import CurryingTestMaker
import pyapi.test.api.swml.swbmlstrategies

class TestSWMLAllCaseMetaClass(CurryingTestMaker):
    def __getattribute__(self, name):
        if not object.__getattribute__(self, 'initialised') and not name.endswith('_users'):
            self.initialised = True
            _init()
        return type.__getattribute__(self, name)

class TestSWMLAllCase(PyAPITestCase):
    __metaclass__ = TestSWMLAllCaseMetaClass

    initialised = False

    @staticmethod
    def swbml_users(USER_NUM=1):
        return dict([('sender', '%04dbrokerAbr1' % (PARTICIPANT_NUMS['broker'] + USER_NUM - 1))] + \
                    [('receiver'+side,
                      '%04dbank%sdapi1' % (PARTICIPANT_NUMS['broker'] + USER_NUM - 1, side))
                       for side in ('A', 'B')])

    @staticmethod
    def swdml_users(USER_NUM=1, RUNTYPE=RunType.RT_NORMAL):
        if RUNTYPE == RunType.RT_NORMAL:
            senderId = '%04dbankAdapi1' % (PARTICIPANT_NUMS[RunType.RT_NORMAL] + USER_NUM - 1)
            receiverId = '%04dbankBdapi1' % (PARTICIPANT_NUMS[RunType.RT_NORMAL] + USER_NUM - 1)
            incomingUserId = None
            intermediaryId = None
        if RUNTYPE == RunType.RT_NOVATE:
            senderId = '%04dbankAdapi1' % (PARTICIPANT_NUMS[RunType.RT_NOVATE] + USER_NUM - 1)
            receiverId = '%04dbankBdapi1' % (PARTICIPANT_NUMS[RunType.RT_NOVATE] + USER_NUM - 1)
            incomingUserId = '%04dbankCds1' % (PARTICIPANT_NUMS[RunType.RT_NOVATE] + USER_NUM - 1)
            intermediaryId = None
        if RUNTYPE == RunType.RT_REMAININGNOVATE:
            senderId = '%04dbankAdapi1' % (PARTICIPANT_NUMS[RunType.RT_REMAININGNOVATE] + USER_NUM - 1)
            receiverId = '%04dsinglesidedAssu1' % (PARTICIPANT_NUMS[RunType.RT_REMAININGNOVATE] + USER_NUM - 1)
            incomingUserId = '%04dbankBds1' % (PARTICIPANT_NUMS[RunType.RT_REMAININGNOVATE] + USER_NUM - 1)
            intermediaryId = None
        if RUNTYPE == RunType.RT_PRIMEBROKER:
            senderId = '%04dbankAdapi1' % (PARTICIPANT_NUMS[RunType.RT_PRIMEBROKER] + USER_NUM - 1)
            receiverId = '%04dbankBdapi1' % (PARTICIPANT_NUMS[RunType.RT_PRIMEBROKER] + USER_NUM - 1)
            incomingUserId = None
            intermediaryId = '%04dbankCds1' % (PARTICIPANT_NUMS[RunType.RT_PRIMEBROKER] + USER_NUM - 1)
        if RUNTYPE == RunType.RT_BACKLOADNOVATE:
            senderId = '%04dbankAdapi1' % (PARTICIPANT_NUMS[RunType.RT_BACKLOADNOVATE] + USER_NUM - 1)
            receiverId = '%04dbankBdapi1' % (PARTICIPANT_NUMS[RunType.RT_BACKLOADNOVATE] + USER_NUM - 1)
            incomingUserId = '%04dbankCds1' % (PARTICIPANT_NUMS[RunType.RT_BACKLOADNOVATE] + USER_NUM - 1)
            intermediaryId = None
        if RUNTYPE == RunType.RT_OTCSUMMARY:
            # Note: Offline Trade Credit Summary trades are submit only.
            # The receiverId and incomingUserId are only required so that the sample
            # trades get readdressed properly.
            senderId = '%04dbankAdapi1' % (PARTICIPANT_NUMS[RunType.RT_OTCSUMMARY] + USER_NUM - 1)
            receiverId = '%04dbankBdapi1' % (PARTICIPANT_NUMS[RunType.RT_OTCSUMMARY] + USER_NUM - 1)
            incomingUserId = '%04dbankCds1' % (PARTICIPANT_NUMS[RunType.RT_OTCSUMMARY] + USER_NUM - 1)
            intermediaryId = None
        return {'sender': senderId,
                'receiver': receiverId,
                'incoming': incomingUserId,
                'intermediary': intermediaryId}

def _init():
    for samples in ((GetSWBMLSamples(),           ('swbml',   None)),
                    (GetSWBMLStrategySamples(),   ('swbml_s', None))) + tuple(
                    (GetSWDMLSamples(runType=rt), ('swdml',   rt  )) for key, rt in \
                         RunType.__dict__.items() if key.startswith('RT_')):
        samples, (sample_type, run_type) = samples
        samples_list = []
        for s in samples:
            samples_list.append((s, sample_type, run_type))
            join_with_next = False
            if sample_type == 'swbml_s':
                trade = Parse(file(s, 'r').read())
                join_with_next = GetValue(trade, 'swbBrokerLegId') != GetValue(trade, 'swbTotalLegs') # not last leg
            if join_with_next:
                continue
            if len(set((sample_type, run_type) for \
                            s, sample_type, run_type in samples_list)) > 1:
                print ('ERROR processing trade files %s: Running different trade types '
                       'as one run is currently unsupported') % samples_list
                exit(1)
            current_samples = map(itemgetter(0), samples_list)
            samples_list = []

            s = current_samples[0]

            def getRtName(rt):
                if rt is None:
                    return ''
                key = [(k,v) for k,v in RunType.__dict__.items() if k.startswith('RT_') and v == rt][0][0]
                return key[3] + key[4:].lower() # strip RT_
            testFunName = 'test' + sample_type[0].upper() + \
                          sample_type[1:] + getRtName(run_type) + \
                          '_' + basename(s).replace('.', '_')[:-14] # remove .xml.swXml.xml
            if len(current_samples) > 1:
                testFunName += '_and_%s_next' % (len(current_samples)-1)
            orig_testFunName = testFunName
            next = [1]
            def getNextName(increment=True):
                ret = '%s____%s' % (orig_testFunName, next[0])
                if increment:
                    next[0] += 1
                return ret
            if hasattr(TestSWMLAllCase, testFunName):
                # if there is more than one file giving the same name,
                # add ____[n], [n] = 1, 2, ..., for each testFun
                nextName = getNextName()
                setattr(TestSWMLAllCase, nextName, getattr(TestSWMLAllCase, testFunName))
                getattr(TestSWMLAllCase, nextName).im_func.__name__ = nextName
                # remove old name:
                delattr(TestSWMLAllCase, testFunName)
                testFunName = getNextName()
            if hasattr(TestSWMLAllCase, getNextName(False)):
                # don't re-add function without '____[n]'
                testFunName = getNextName()
            while hasattr(TestSWMLAllCase, testFunName):
                testFunName = getNextName()
            def getTestFun(samples, sample_type, run_type):
                def testFun(self):
                    out = {}

                    processor = SampleProcessor(samples)
                    if sample_type == 'swbml':
                        self.loginUsers(TestSWMLAllCase.swbml_users())
                        processor.ProcessSWBMLSamples(self.sender, self.receiverA, self.receiverB)

                    elif sample_type == 'swbml_s':
                        self.loginUsers(pyapi.test.api.swml.swbmlstrategies.TestSWBMLRoundTrip1.users)
                        processor.ProcessBrokeredStrategies(self.sender, self.receiverA, self.receiverB)

                    elif sample_type == 'swdml':
                        self.loginUsers(TestSWMLAllCase.swdml_users(RUNTYPE=run_type))
                        processor.ProcessSWDMLSamples(self.sender, self.receiver, self.incoming, self.intermediary, runType=run_type)

                testFun.__name__ = testFunName
                return instancemethod(testFun, None, TestSWMLAllCase)
            setattr(TestSWMLAllCase, testFunName, getTestFun(current_samples, sample_type, run_type))

