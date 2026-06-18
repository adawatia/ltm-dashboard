import time
import RPi.GPIO as GPIO
import os 
 
import sys
 
import json
from datetime import datetime, timedelta
import curses
#~ from six.moves import urllib
import urllib
from Tkinter import *
from Tkinter import Button, Frame, Tk 
import subprocess
##from Tkinter import messagebox
##import SimpleMFRC522
import threading, urllib2
root = Tk()
time.sleep(10)

print('startt3 files is started r')

def UrlCall3():
    #~ urls = "http://192.168.1.43:88/service.asmx/SelectMachineTrackFile"
    urls="http://192.168.103.60:83/service.asmx/SelectSelectMachineTrackFile"

    f = urllib.urlopen(urls)
    myfile = f.read()
    #~ print('myfile ' +str(myfile))

    with open('startt.py','w') as f:
      f.write("%s" % (myfile))
    
UrlCall3()
