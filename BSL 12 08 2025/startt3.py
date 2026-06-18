import time
import RPi.GPIO as GPIO
import os
import sys
import json
from datetime import datetime, timedelta
import curses
try:
    # ~ #~ import urllib.request
    import urllib.request
except Exception:
    import urllib  # Import urllib.request for Python 3
    pass
# ~ from tkinter import Tk, Button, Frame  # Import tkinter for Python 3
import subprocess
import threading

# ~ root = Tk()
# ~ time.sleep(10)

print('startt3 files is started r')

try:
    def UrlCall33():
        # URLs in Python 3 should use urllib.request.urlopen
        urls = "http://192.168.103.60:83/service.asmx/IoTFileserver"
        print('here')
        with urllib.request.urlopen(urls) as response:
            myfile = response.read().decode('utf-8')  # Decode the response content
            # ~ print('myfile ' +str(myfile))
        with open('startt.py', 'w') as f:
            f.write(myfile)
            print('file write there')
    UrlCall33()
except Exception:
    def UrlCall3():
        #~ urls = "http://192.168.1.43:88/service.asmx/SelectMachineTrackFile"
        urls="http://192.168.103.60:83/service.asmx/IoTFileserver"

        f = urllib.urlopen(urls)
        myfile = f.read()
        #~ print('myfile ' +str(myfile))

        with open('startt.py','w') as f:
          f.write("%s" % (myfile))
        
    UrlCall3()
    pass
