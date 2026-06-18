import serial
import time
import os
import sys
import threading
from six.moves import urllib
import json
import re
import subprocess
from datetime import datetime, timedelta
time.sleep(10) 

 
url = "http://bajajsonsplcapi.webeye.cloud/service.asmx/"
#~ url = "http://192.168.103.60:81/service.asmx/"
##url = "http://bajajsonsplcdummyapi.webeye.cloud/service.asmx/"
 

 
class clsMachineID(object):
    """__init__() functions as the class constructor"""
    def __init__(self,MachineID=None):        
        self.MachineID = MachineID


   




def UrlCall(data,method):
  try:
    encodeddata = urllib.parse.urlencode(data).encode('UTF-8')
    req = urllib.request.Request(url+method, encodeddata)
    response=urllib.request.urlopen(req,timeout=30)
    strdata = response.read()
    jsondata  = json.loads(strdata)
    return jsondata
    
  except Exception:
    return "Error"
    pass



try:
    ser = serial.Serial('/dev/ttyUSB0',9600,parity=serial.PARITY_EVEN,stopbits=serial.STOPBITS_ONE,bytesize=serial.SEVENBITS,timeout=1)
 
except Exception:
   #~ python = sys.executable
   #~ os.execl(python, python, * sys.argv)
   pass

#~ print("hi2")




def Restartagain():
   global subprocess
   from datetime import datetime

   restart_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

   with open("art_log.txt", "a") as f:
       f.write(f"Restart triggered at {restart_time}\n")
   
   sudodate =subprocess.Popen(["reboot"])
   sudodate.communicate()
   

	

def getMAC(interface='eth0'):
  # Return the MAC address of the specified interface
  try:
    str = open('/sys/class/net/%s/address' % interface).read()
  except:
    str = "00:00:00:00:00:00"
  return str[0:17]

ethMAC = getMAC('eth0')
print("eth0 " + str(ethMAC))
wlanMAC = getMAC('wlan0')
print("wlan0 " + str(wlanMAC))


def SelectMachineID():
   global wlanMAC     
   try:
     print("Mac =" + str(wlanMAC))
     data = {'DeviceMacID':str(wlanMAC)}
     method = "SelectMachineID"
     data = UrlCall(data,method)
     MachineIDList = []
     for i in data['Machine']:
       MachineIDList.append(clsMachineID(i['MachineID']))
       print(i['MachineID'])
     MachineID_json = json.dumps([ob.__dict__ for ob in MachineIDList])
     print(MachineID_json)
     with open('MachineIDData.json','w') as f:
       f.write("%s" % (MachineID_json))

     return data['Machine'][0]['MachineID']
   except Exception:
    with open('MachineIDData.json', 'r') as myfile:
     position = myfile.read()
     myfile.close()
      
     if position != "":
       jsondata = json.loads(position)
       MachineIDList = []
       for i in jsondata:
         print(i['MachineID'])
         return i['MachineID']


     pass

MachineID = SelectMachineID() 
print("MachineID  " + str(MachineID)) 
#reading =ser.read(56)
reading="" 
print(reading)
previousreading=""
datetimeLastUpdate=datetime.now()
datetimeLastUpdate2=datetime.now()
datetimeLastUpdate3=datetime.now()
datetimeLastUpdate = datetimeLastUpdate+timedelta(minutes = 1)
datetimeLastUpdate2 = datetimeLastUpdate+timedelta(minutes = 3)
datetimeLastUpdate3 = datetimeLastUpdate+timedelta(minutes = 30)

def worker():
    try:
    # ~ if 1==1:
      global previousreading
      global ser
      global datetimeLastUpdate
      print("worker Start")
      while True: 
         #~ print(datetime.now())
         #~ reading = ser.read(56)
         reading = ser.readline()
         
         print(reading)
         # ~ if reading.strip() != b"":
         if reading.strip()!=b"":
            reading = reading.decode('ascii', errors='ignore') 
            listp=reading.split("-")
            # ~ print('listp ' +str(listp))
            reading=listp[1]
            plcDatasplit = reading.strip().split(" ")
            # ~ print('plcDatasplit ' +str(plcDatasplit))
            if len(plcDatasplit)!=8:
               python = sys.executable
               os.execl(python, python, * sys.argv)
         # ~ print("reading 8 "+str(reading))  
         if previousreading.strip()!=reading.strip() and reading.strip()!="":
            # ~ print("previousreading "+str(previousreading))
            previousreading=reading.strip()
            #~ time.sleep(1)
            #~ print(datetime.now())
            FileName=str(time.strftime("%Y%m%d%H%M%S"))
            with open('PLCReadingData/'+FileName+'.json','w') as f:
                f.write("%s" % (previousreading))
            # ~ print("Currentreading "+str(previousreading))
            # ~ print(reading)
    except Exception:
       # ~ python = sys.executable
       # ~ os.execl(python, python, * sys.argv)
       pass
       
       
def my_service():
   global MachineID
   #~ global 
   global datetimeLastUpdate3
   global datetimeLastUpdate2
   global datetimeLastUpdate
   
   print("my_service Start")
   
   while True:
      try:
         # ~ print('service running')
         time.sleep(10)        
         entries = os.listdir('PLCReadingData/')
         FileList=[] 
         for i in entries:
            x=i.split(".")
            if x[0]=="":
                os.remove('PLCReadingData/'+str(x[0])+'.json')
            else:
                FileList.append(int(x[0]))
         JobCountList=[]
         if len(FileList)!=0:
            if(os.path.exists('PLCReadingData/'+str(min(FileList))+'.json')):
               with open ('PLCReadingData/'+str(min(FileList))+'.json', 'r') as myfile:
                  plcData=""
                  RawplcData=""
                  plcData=myfile.read() 
                  RawplcData=plcData
                  # ~ print('plcdata ' +str(plcData))
                  # ~ print('RawplcData ' +str(RawplcData))
                   
                  if plcData!="": 
                     regex = re.compile('[@_!#$%^&*()<>?/\|}{~:]') 
                     
                     # ~ print("String is accepted") 
                     plcDatasplit = plcData.strip().split(" ")
                     plcData=""
                     #~ print(len(plcDatasplit))
                     loopindex=1
                     for splitva in plcDatasplit:
                        #~ if loopindex==1:
                           #~ listp=splitva.split("-")
                           #~ splitva=listp[1]
                        
                        if(regex.search(splitva) == None): 
                           plcData=plcData+str(loopindex)+"-"+splitva+" "
                        else:                           
                           plcData=plcData+str(loopindex)+"-50DC "
                        loopindex=loopindex+1
          
                    
                               
                     #~ print(plcData)   
                        #~ print("String is not accepted.") 
                     data = {'strplcData': RawplcData,'DateTime': str(min(FileList)),'MachineID': MachineID} 
                     # ~ print('data ' +str(data))
                     method="InsertPLCData" 
                     Respone=UrlCall(data,method)
                     # ~ print(Respone)
                     if Respone!="Error":
                        os.remove('PLCReadingData/'+str(min(FileList))+'.json')
         now = datetime.now()
         #~ print("time")
         #~ print("datetimeLastUpdate1  " +str(datetimeLastUpdate))
         #~ print("datetimeLastUpdate2   " +str(datetimeLastUpdate2))
         
         if datetimeLastUpdate<now:
            datetimeLastUpdate = datetimeLastUpdate+timedelta(minutes = 1)
            print("datetimeLastUpdate" +str(datetimeLastUpdate))
         
         if datetimeLastUpdate2<now:
            datetimeLastUpdate2 = datetimeLastUpdate2+timedelta(minutes = 1)
            
         if datetimeLastUpdate3<now:
            Restartagain()   

         #~ print("datetimeLastUpdate" +str(datetimeLastUpdate))    
         #~ print("datetimeLastUpdate2" +str(datetimeLastUpdate2))    
      except Exception:          
         pass


t = threading.Thread(name='my_service', target=my_service)
w = threading.Thread(name='worker', target=worker)
 


t.start()
w.start() 

