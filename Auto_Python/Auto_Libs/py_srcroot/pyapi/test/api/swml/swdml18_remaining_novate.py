#! /usr/bin/env python
"""API test script for SWDML novation round tripping"""

import swdml
import sys
sys.exit(swdml.main(18, swdml.RunType.RT_REMAININGNOVATE))
