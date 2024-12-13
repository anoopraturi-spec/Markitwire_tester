#! /usr/bin/env python
"""API test script for SWDML round tripping"""

import swdml
import sys
sys.exit(swdml.main(22, swdml.RunType.RT_PRIMEBROKER))
