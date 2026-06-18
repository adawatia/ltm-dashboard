import time
import RPi.GPIO as GPIO
import os 
 
import sys
 
import json
from datetime import datetime, timedelta
import curses
from six.moves import urllib
#~ import urllib
# ~ try:
  # ~ print('tkinter here ')
  # ~ from tkinter import *
  # ~ from tkinter import Button, Frame, Tk 
# ~ except Exception:
  # ~ print('Tkinter here ')
  # ~ from Tkinter import *
  # ~ from Tkinter import Button, Frame, Tk 

import subprocess
##from Tkinter import messagebox
##import SimpleMFRC522
import threading

time.sleep(7)
# ~ rootautodownload = Tk()

#~ stringcol="black"
#~ CheckText = StringVar()
#~ Check2Text = StringVar()
#~ CheckText.set("Checking for update...")
#~ Check2Text.set("")

url = "http://192.168.103.60:83/service.asmx/"

            
        
class clsMachineID(object):
    """__init__() functions as the class constructor"""
    def __init__(self,MachineID=None):        
        self.MachineID=MachineID


class clsMachineOffTime(object):
    """__init__() functions as the class constructor"""
    def __init__(self,MachineOffTimeinminutes=None):        
        self.MachineOffTimeinminutes=MachineOffTimeinminutes        

                  

         


MachineID=0    
    
def SelectMachineIDonline():
	global MachineID
	with open ('MachineIDDataOffline.json', 'r') as myfile:
		MachineID=myfile.read()
		myfile.close
        # ~ print('SelectMachineIDoff  MachineID' +str(MachineID))
        # ~ myfile.close()

SelectMachineIDonline()

StartReboootFlag=0


        
def internet_on():
  try:
    #urllib.request.urlopen('https://www.google.com', timeout=3)
    ##urllib.request.urlopen('http://dummy.sanmin.in', timeout=1)
    #~ urllib.request.urlopen('https://www.bing.com', timeout=5)   
    urllib.request.urlopen('http://192.168.103.60:88', timeout=10)   
    #~ urllib.request.urlopen('https12://www2.bifdihgngbinghsdfjhsdkf.com', timeout=3)   
    return True
  except Exception:
    return False        
 

Startreboot=0
## this is for checking the flag to 0 or 1 of machinemaster table
def SelectMachinecheck():
  global MachineReasonMin
  global MachineID
  global Startreboot
  
  def UrlCall(data,method):
      try:
          print('here')
          encodeddata = urllib.parse.urlencode(data).encode('UTF-8')
          req = urllib.request.Request(url+method, encodeddata)
            #~ print('req req' +str(req))
    ##    response=urllib2.urlopen(req)
          response=urllib.request.urlopen(req, timeout=30)
          #~ print('response req' +str(response))
          strdata = response.read()
          jsondata  = json.loads(strdata)
          #~ print('jsondata' +str(jsondata))
          return jsondata
      except Exception:
          
    ##    print("Network Not Available1")
          return "Error"
          pass

   
  if 1==1:
      
    if internet_on()== True :
      try:
      #~ if 1==1:
        data = {'MachineID': MachineID}
        method="Machineflagcheck"
        data=UrlCall(data,method)
        MachineOffTimeList=[]
        #~ for i in data['MachineOffTime']:
          #~ MachineOffTimeList.append(clsMachineOffTime(i['MachineOffTimeinminutes']))
          
        Startreboot=data['OverwritedData'][0]['OverwriteData']
        #~ Startreboot=1

        print("Startreboot  " +str(Startreboot))
        print("Startreboot  " +str(Startreboot))
      except Exception:
        pass

    else:
        print('here else net off')
        Startreboot=0


SelectMachinecheck()


## this is for updating the flag to 0 of machinemaster table
def SelectMachinecheckoff():
  global MachineReasonMin
  global MachineID

  def UrlCall(data,method):
      try:
          
      #~ if 1==1:
          encodeddata = urllib.parse.urlencode(data).encode('UTF-8')
          req = urllib.request.Request(url+method, encodeddata)
	#~ print('url ' +str(url))
	#~ print('method ' +str(method))
	#~ print('encodeddata ' +str(encodeddata))
	#~ print('req req' +str(req))
    ##    response=urllib2.urlopen(req)
          response=urllib.request.urlopen(req, timeout=30)
	#~ print('response req' +str(response))
          strdata = response.read()
          jsondata  = json.loads(strdata)
	#~ print('jsondata' +str(jsondata))
          return jsondata
      except Exception:
          ##    print("Network Not Available1")
          return "Error"
          pass

  
  if internet_on()== True or 1==1:
      
      #~ try:
  
      if 1==1:
          data = {'MachineID': MachineID}
          method="SelectMachineflagcheckoff"
          data=UrlCall(data,method)
     

def starter():
    global CheckText
    global StartReboootFlag
    global Startreboot
    currenttemp=0
    
    #~ while True:
    if 1==1:
        
        
        time.sleep(1)
        if Startreboot==1:
            sudodate =subprocess.Popen(["python", "startt3.py"])
            sudodate.communicate()
            time.sleep(3)
            print('bac to Machine')
            suodate =subprocess.Popen(["python", "startt.py"])
            sudodate.communicate()
            time.sleep(3)
            SelectMachinecheckoff()
    #~ CheckText.set("Update available")
    #~ CheckText.set("Update available")
    #~ Check2Text.set("Wait.... for some time ")
        if Startreboot==0:
            #~ CheckText.set("No Update available ")
            #~ Check2Text.set("Starting the Program ")
            sudodate =subprocess.Popen(["python", "startt.py"])
            sudodate.communicate()
            time.sleep(2)
    

h = threading.Thread(name='starter', target=starter)
h.start()

#~ rootautodownload.title("Webeye IoT")
#~ rootautodownload.geometry("400x450")
#~ w, h = rootautodownload.winfo_screenwidth(), rootautodownload.winfo_screenheight()
#~ rootautodownload.geometry("%dx%d+0+0" % (w, h))
#~ rootautodownload.attributes('-fullscreen', True)

#~ Header = Label( rootautodownload, text="Version checking Program",font = "Helvetica 20 bold",width=100, height=2, fg="white", bg="purple")
#~ update = Label( rootautodownload,font = "Helvetica 20 bold italic",width=100, height=1, textvariable=CheckText)
#~ update2 = Label( rootautodownload,font = "Helvetica 20 bold italic",width=100, height=1, textvariable=Check2Text)



#~ Header.pack()
#~ update.pack()
#~ update2.pack()
#~ rootautodownload.mainloop()
