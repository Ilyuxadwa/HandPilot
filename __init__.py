import os
import sys

APP_DIR = os.path.dirname(os.path.abspath(__file__))

os.chdir(APP_DIR)
sys.path.insert(0, os.path.join(APP_DIR, "scripts"))

import application

application.build()
