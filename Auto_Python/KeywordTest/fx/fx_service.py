__author__ = 'robot'

from core.utils import assertEqual, AutoAssertionError

def assertFIXOnly(parameters):
    """
    Assert current FXService is StandardFIX
    """
    assertEqual(getFXService(parameters), 'StandardFIX')

def assertFXBAOnly(parameters):
    """
    Assert current FXService is BrokerAffirmation
    """
    assertEqual(getFXService(parameters), 'BrokerAffirmation')


def assertFXOEOnly(parameters):
    """
    Assert current FXService is OptionsExercise
    """
    assertEqual(getFXService(parameters), 'OptionsExercise')


def isFXBrokerAffirmationTest(parameters):
    """
    Returns True if current FXService is BrokerAffirmation else False
    """
    if getFXService(parameters) == 'BrokerAffirmation':
        return True
    return False


def isFXOptionsExerciseTest(parameters):
    """
    Returns True if current FXService is OptionsExercise else False
    """
    if getFXService(parameters) == 'OptionsExercise':
        return True
    return False

def isStdFIX(parameters):
    """
    Returns True if current FXService is STD_FIX else False
    """
    if getFXService(parameters) == 'STD_FIX':
        return True
    return False

def getFXEnvironment(parameters):
    """
    Returns the current FX environment
    """
    return parameters.get_parameter('platform')


def getFXService(parameters):
    """
    Returns the FXService from parameters.
    """
    try:
        return parameters.get_parameter('FXService')
    except KeyError:
        raise AutoAssertionError('FXService parameter not found', None, 'Please check test')
