
"""
This file provides example tests for use when generating an example component coverage reports
"""
from nose.tools import istest
from core.test_decorators import test_level
from platform_unification.pu_test_decorators import service_name, service_function, system_type


@istest
class MatchingEngine():
    @istest
    @test_level('Component')
    @service_name('Matching')
    @service_function('Rule Validation')
    @system_type('CreditMatching')
    def matching_engine_1(self):
        pass

    @istest
    @test_level('Component')
    @service_name('Matching')
    @service_function('Rule Validation')
    def matching_engine_2(self):
        pass

    @istest
    @test_level('Component')
    @service_name('Matching')
    @service_function(['Rule Validation', 'Error Handling'])
    def matching_engine_3(self):
        pass

    @istest
    @test_level('Component')
    @service_name('Matching')
    @service_function('Error Handling')
    def matching_engine_4(self):
        pass


@istest
class OptionExercise():
    @istest
    @test_level('Component')
    @service_name('ExerciseWorkflow')
    @service_function('Full Exercise')
    def option_exercise_1(self):
        pass

    @istest
    @test_level('Component')
    @service_name('ExerciseWorkflow')
    @service_function('Partial Exercise')
    def option_exercise_2(self):
        pass

    @istest
    @test_level('Component')
    @service_name('ExerciseWorkflow')
    @service_function('Error Handling')
    def option_exercise_3(self):
        pass


@istest
class OptionExpiry():
    @istest
    @test_level('Component')
    @service_name('ExerciseWorkflow')
    @service_function('Metrics')
    def option_expiry_1(self):
        pass


@istest
class Authentication():
    @istest
    @test_level('Component')
    @service_name('Authentication')
    @service_function('Security')
    def authentication_1(self):
        pass


@istest
class Authorisation():
    @istest
    @service_function('Permissioning')
    @service_name('Authorisation')
    @test_level('Component')
    def authorisation_1(self):
        pass