#! /usr/bin/env python
"""API test script for SWDML novation consent round tripping"""

import swdml
import sys
sys.exit(swdml.main(1, swdml.RunType.RT_BACKLOADNOVATE))
