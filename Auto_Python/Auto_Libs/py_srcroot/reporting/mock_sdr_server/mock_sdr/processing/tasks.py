import sys
import traceback
import time
import json
import pickle
import threading
import Queue
import multiprocessing
import signal

from billiard.exceptions import SoftTimeLimitExceeded
from celery.task import task, periodic_task
from celery.signals import worker_shutdown
from django.conf import settings
from django.core.exceptions import *

from reporting import *
from util import *
from models import *


def sigint_handler(func):
    def inner(*args, **kwargs):
        def _sigint_handler(signum, frame):
            raise KeyboardInterrupt
        signal.signal(signal.SIGINT, _sigint_handler)
        return func(*args, **kwargs)
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


def picklable_exception(func):
    """ Decorator to convert cx_Oracle errors to something picklable """
    def reraise_as_picklable(e, traceback):
        raise Exception, '%s: %s' % (e.__class__.__name__, e), traceback

    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except cx_Oracle.OperationalError as e:
            if e.args[0].code == 1013:
                # Shutting down the server, ignore
                # ORA-01013: user requested cancel of current operation
                return
            _, _, traceback = sys.exc_info()
            reraise_as_picklable(e, traceback)
        except SoftTimeLimitExceeded as e:
            print_exc_plus()
            raise
        except KeyboardInterrupt:
            return
        except Exception as e:
            _, _, traceback = sys.exc_info()
            try:
                d = pickle.dumps(e)
                d = pickle.loads(d)
            except (TypeError, pickle.PicklingError):
                # Can't pickle e, so
                reraise_as_picklable(e, traceback)
            # Otherwise raised as-is
            raise

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


@task(ignore_result=True)
@picklable_exception
def start_queue_monitors():
    for queue in OutQueue.objects.filter(active=True):
        fetch_messages.delay(queue.id)
    dispatch_messages.delay()


@task(ignore_result=True)
@picklable_exception
def fetch_messages(queue_id):
    queue = OutQueue.objects.get(id=queue_id)
    cursor = cx_Oracle.connect(settings.GTW_DB_LOGIN).cursor()

    while True:
        msg, msg_id = receive_message(cursor, queue)
        print "fetch_messages(): " + "msg_id: " + msg_id
        report = Report(xml = msg, queue = queue)
        try:
            report.clean()
        except Exception as e:
            tb = traceback.format_exc()
            if not report.type:
                report.type = Report.ERROR
            if not report.trade_id:
                report.trade_id = 'N/A'
            report.action = Report.ERROR
            report.active = False
            report.response = tb
        report.save()


@task(ignore_result=True)
@picklable_exception
@sigint_handler
def dispatch_messages():
    while True:
        time.sleep(5)
        for report in Report.objects.filter(active=True):
            if settings.USE_DIRECTIVE:
                try:
                    directive = Directive.objects.filter(
                            trade_id='*', active=True)[0]
                except IndexError:
                    try:
                        directive = Directive.objects.filter(
                                trade_id=report.trade_id, active=True)[0]
                        directive.active = False
                        directive.save()
                    except IndexError:
                        # No directive yet
                        continue
            else:
                directive = None
            report.directive = directive
            report.active = False
            report.save()
            args = [report.id, directive.id if directive else None]
            print('dispatch_messages(): %s' % report.id)
            process.apply_async(args, soft_timeout=120, timeout=360)


def create_pool():
    login, host = settings.GTW_DB_LOGIN.split('@')
    user, password = login.split('/')
    return cx_Oracle.SessionPool(user, password, host,
        min=0, max=2,
        # 1 conn/process is not enough for some reason (fails with
        # connection errors)
        increment=1)


pool = create_pool()


@task
@picklable_exception
def process(report_id, directive_id):
    cursor = pool.acquire().cursor()
    report = Report.objects.get(id=report_id)
    if directive_id:
        directive = Directive.objects.get(id=directive_id)
    else:
        directive = None
    response = None
    try:
        accepted, response, queue = make_response(directive, report)
        msg_id = send_message(cursor, response, queue)
        if accepted:
            report.action = Report.ACCEPTED
        else:
            report.action = Report.REJECTED
        report.response = response
    except DiscardReport:
        report.action = Report.DISCARD
    except Exception as e:
        tb = traceback.format_exc()
        report.response = tb
        report.action = Report.ERROR
        raise
    finally:
        report.save()
    return response
