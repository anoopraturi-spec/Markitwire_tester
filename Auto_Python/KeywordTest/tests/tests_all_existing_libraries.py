__author__ = 'vaibhav.sagar'

import binascii
import ConfigParser
import csv
import cx_Oracle
import json
import os
import operator
import optparse
import pytz
import pymqi
import re
import requests
import sys
import uuid
import xlrd
from lxml import etree
from datetime import datetime

from nose.tools import istest


@istest
def check_os_lib():
    """
    """
    print os.environ['PATH']

@istest
def check_sys_lib():
    """
    """
    print sys.prefix

@istest
def check_lxml_lib():
    """
    """
    root  = etree.Element('root')
    print root.tag

@istest
def check_datetime():
    """
    """
    print datetime.today()

@istest
def check_binascii():
    """
    """
    print binascii.b2a_uu('Testing')

@istest
def check_csv():
    """
    """
    print csv

@istest
def check_cx_oracle():
    """
    """
    print cx_Oracle

@istest
def check_operator():
    """
    """
    print operator.countOf('TESTING', 'T')

@istest
def check_uuid():
    """
    """
    print uuid.uuid4()

@istest
def check_json():
    """
    """
    input = [{
            'key1': {
                'key1-1': 'value1-1',
                'key1-2': 'value1-2'
            },
            'key2': {
                'key2-1': 21,
                'key2-2': 22
            }
        }]

    print json.dumps(input)

@istest
def check_pytz():
    """
    """
    print pytz.UTC

@istest
def check_pymqi():
    """
    """
    print pymqi

@istest
def check_configparser():
    """
    """
    print ConfigParser

@istest
def check_requests():
    """
    """
    print requests

@istest
def check_optparse():
    """
    """
    print optparse

@istest
def check_re():
    """
    """
    print re

@istest
def check_xlrd():
    """
    """
    print xlrd