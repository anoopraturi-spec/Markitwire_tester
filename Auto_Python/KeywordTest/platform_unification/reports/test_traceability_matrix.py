
"""
This file provides example tests for use when generating an example traceability matrix
"""
from nose.tools import istest
from platform_unification.pu_test_decorators import story


@istest
class PB_Workflows():
    @istest
    @story(['MCPD-1'])
    def pb_workflow_1(self):
        pass

    @istest
    @story(['MCPD-1', 'MCPD-2'])
    def pb_workflow_2(self):
        pass

    @istest
    @story(['MCPD-2', 'MCPD-3'])
    def pb_workflow_3(self):
        pass

    @istest
    @story(['MCPD-3'])
    def pb_workflow_4(self):
        pass

    @istest
    @story(['MCPD-3', 'MCPD-4'])
    def pb_workflow_5(self):
        pass

    @istest
    @story(['MCPD-1', 'MCPD-4'])
    def pb_workflow_6(self):
        pass

    @istest
    @story(['MCPD-2', 'MCPD-3', 'MCPD-4'])
    def pb_workflow_7(self):
        pass

    @istest
    @story(['MCPD-2', 'MCPD-3'])
    def pb_workflow_8(self):
        pass


@istest
class Broker_Workflows():
    @istest
    @story(['MCPD-1'])
    def brk_workflow_1(self):
        pass

    @istest
    @story(['MCPD-1', 'MCPD-2'])
    def brk_workflow_2(self):
        pass

    @istest
    @story(['MCPD-2', 'MCPD-3'])
    def brk_workflow_3(self):
        pass

    @istest
    @story(['MCPD-3'])
    def brk_workflow_4(self):
        pass
