import json

from django.db import models
from django.core.exceptions import ValidationError
from util import *


class Report(models.Model):

    ORDF = 'ORDF'
    RT = 'RT'
    PET = 'PET'
    RT_PET = 'RT_PET'
    CONF = 'CONF'
    RETRACTED = 'Retracted'
    INTEROP = 'Interop'

    ACCEPTED = 'A'
    REJECTED = 'R'
    DISCARDED = 'D'
    ERROR = 'E'

    trade_id = models.CharField(max_length=255)
    type = models.CharField(max_length=16,
            choices = [
                (ORDF, 'ORDF'),
                (RT, 'RT'),
                (PET, 'PET'),
                (RT_PET, 'RT-PET'),
                (CONF, 'CONF'),
                (RETRACTED, 'Retracted'),
                (INTEROP, 'Interop'),
                (ERROR, 'Error'),
                ])

    action = models.CharField(max_length=1, blank=True,
            choices = [
                (ACCEPTED, 'Accepted'),
                (REJECTED, 'Rejected'),
                (DISCARDED, 'Discarded'),
                (ERROR, 'Error'),
                ])

    queue = models.ForeignKey('OutQueue')
    xml = models.TextField()

    directive = models.ForeignKey('Directive', null=True, blank=True)
    response = models.TextField(blank=True)

    active = models.BooleanField(default=True)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    def __repr__(self):
        return "<Report: %s>" % str(self)

    def __str__(self):
        return "%s %s %s" % (self.id, self.get_action_display(), self.trade_id)


    _report_type_name_map = {
        'rt': RT,
        'realtime': RT,
        'pet': PET,
        'rt_pet': RT_PET,
        'conf': CONF,
        'confirm': CONF,
        }

    def clean(self):
        xml = Parse(self.xml)
        if 'ExecutionReportRetracted' in xml.tag:
            self.type = Report.RETRACTED
            trade_id_xpath = "//reporting:withdrawal/reporting:partyTradeIdentifier[reporting:issuer][1]/reporting:tradeId"
            self.trade_id = GetValue(xml, trade_id_xpath)
            self.active = False
        elif 'ExecutionReport' in xml.tag:
            df_report_type_xpath = "//reporting:tradeHeader//reporting:reportingRegime/reporting:reportingPurpose"
            report_type = GetValue(xml, df_report_type_xpath).lower()
            self.type = self._report_type_name_map[report_type]
            trade_id_xpath = "//reporting:tradeHeader/reporting:partyTradeIdentifier[reporting:issuer][1]/reporting:tradeId"
            self.trade_id = GetValue(xml, trade_id_xpath)
        elif 'Envelope' in xml.tag:
            self.type = Report.ORDF
            trade_id_xpath = "//reporting:tradeHeader//reporting:tradeId[../reporting:partyReference/@href='markitSERV' or @tradeIdScheme='USI']"
            self.trade_id = int(GetValue(xml, trade_id_xpath)[0:7])
        elif 'Interop_Publishing' in xml.tag:
            self.type = Report.INTEROP
            trade_id_xpath = "/Interop_Publishing/tradeReference/tradeId"
            self.trade_id = GetValue(xml, trade_id_xpath)
        else:
            raise ValidationError('Unrecognised report type')


class Directive(models.Model):

    MOCK = 'M'
    EVAL = 'E'
    ACCEPT = 'A'
    REJECT = 'R'
    DISCARD = 'D'

    trade_id = models.CharField(max_length=255)
    action = models.CharField(max_length=1,
            choices = [
                (MOCK, 'Mock'),
                (EVAL, 'Eval'),
                (ACCEPT, 'Accept'),
                (REJECT, 'Reject'),
                (DISCARD, 'Discard'),
                ])

    reason_code = models.CharField(max_length=255, blank=True)
    location = models.CharField(max_length=255, blank=True)
    description = models.CharField(max_length=255, blank=True)

    eval_func = models.CharField(max_length=255, blank=True)
    eval_data = models.TextField(max_length=4096, blank=True)

    active = models.BooleanField(default=True)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    def __repr__(self):
        return "<Report: %s>" % str(self)

    def __str__(self):
        return "%s %s %s" % (self.id, self.get_action_display(), self.trade_id)


class SDRQueue(models.Model):

    name = models.CharField(max_length=255)
    consumer_name = models.CharField(max_length=255, blank=True, default='')
    active = models.BooleanField(default=True)

    class Meta(object):
        abstract = True

    def __repr__(self):
        return "<%s: %s>" % (self.__class__.__name__, str(self))

    def __str__(self):
        return self.name


class InQueue(SDRQueue):
    out_queue = models.ForeignKey('OutQueue', null=True, blank=True)

class OutQueue(SDRQueue):
    in_queue = models.ForeignKey('InQueue', null=True, blank=True)
