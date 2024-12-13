#! /usr/bin/env python
"""API test script for SWDML Offline Trade Credit Summary submission"""

import swdml
import sys
sys.exit(swdml.main(1, swdml.RunType.RT_OTCSUMMARY))
