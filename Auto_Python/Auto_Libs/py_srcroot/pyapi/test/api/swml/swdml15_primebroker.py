#! /usr/bin/env python
"""API test script for SWDML round tripping"""

import swdml
import sys
sys.exit(swdml.main(15, swdml.RunType.RT_PRIMEBROKER))
