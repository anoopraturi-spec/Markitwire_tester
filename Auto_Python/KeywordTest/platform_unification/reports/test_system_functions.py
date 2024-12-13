
"""
This file provides example tests for use when generating an example system functional coverage reports
"""
from nose.tools import istest
from core.test_decorators import test_level
from platform_unification.pu_test_decorators import system_type, trade_product, system_workflow


@istest
class MatchingEngine():
    @istest
    @test_level('System')
    @trade_product('CDS')
    @system_workflow('New')
    @system_type('CreditMatching')
    def matching_engine_1(self):
        pass

    @istest
    @test_level('System')
    @system_type('CreditMatching')
    @system_workflow('New')
    @trade_product('CDS')
    def matching_engine_2(self):
        pass

    @istest
    @test_level('System')
    @system_type('CreditMatching')
    @system_workflow('New')
    @trade_product('CDS')
    def matching_engine_3(self):
        pass

    @istest
    @test_level('System')
    @system_type('CreditMatching')
    @system_workflow('New')
    @trade_product('CDS')
    def matching_engine_4(self):
        pass


@istest
class OptionExercise():
    @istest
    @test_level('System')
    @system_type('FXOptionExercise')
    @trade_product('FXOption')
    @system_workflow('Exercise')
    def option_exercise_1(self):
        pass

    @istest
    @test_level('System')
    @system_type('FXOptionExercise')
    @trade_product('FXOption')
    @system_workflow('Exercise')
    def option_exercise_2(self):
        pass

    @istest
    @test_level('System')
    @system_type('FXOptionExercise')
    @trade_product('FXOption')
    @system_workflow('Exercise')
    def option_exercise_3(self):
        pass


@istest
class OptionExpiry():
    @istest
    @test_level('System')
    @system_type('FXOptionExercise')
    @trade_product('FXOption')
    @system_workflow('Expiry')
    def option_expiry_1(self):
        pass


@istest
class Authentication():
    @istest
    @test_level('System')
    @system_type('FXOptionExercise')
    @trade_product('FXOption')
    def authentication_1(self):
        pass


@istest
class Authorisation():
    @istest
    @trade_product('FXOption')
    @system_type('FXOptionExercise')
    @test_level('System')
    def authorisation_1(self):
        pass