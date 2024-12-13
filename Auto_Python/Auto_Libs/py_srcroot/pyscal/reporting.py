from __future__ import absolute_import

import _pyscal

import reporting.validation

from lxml import etree

import sys

class Db(_pyscal.RepoDb):

    def __init__(self, request):
        _pyscal.RepoDb.__init__(self)
        self.request = request
        self.messageId = None
        self.message = None
        self.error = None
        self.check_consistency = False # tends not to work by default
        self.test_future = False

    def Commit(self):
        pass

    def GetNextReportRequest(self, waitTime, request):
        for k, v in self.request.iteritems():
            setattr(request, k, v)
        return False # implies more requests to follow

    def InsGeneratedReportRequest(self, messageId, message, internalId):
        self.messageId = messageId
        self.message = message
        self.internalId = internalId

    def ShowRequestSwml(self, request, swml):
        validating = self.check_consistency or self.test_future
        if not validating:
            return

        xml = etree.XML(swml)

        if self.check_consistency:
            try:
                reporting.validation.validate_request(xml, self.request)
            except:
                from sys import stderr
                print >> stderr, 'Validation failed'
                print >> stderr, self.request
                print >> stderr, swml
                raise
        if self.test_future:
            try:
                reporting.validation.test_future(xml)
            except:
                from sys import stderr
                print >> stderr, 'Future failure'
                print >> stderr, swml
                raise

    def SendErrorMessage(self, messageId, errorMessage, externalErrorMessage):
        self.error = 'SendErrorMessage messageId={} errorMessage="{}" externalErrorMessage="{}"'.format(str(messageId), errorMessage, externalErrorMessage)
        raise Exception(self.error)
