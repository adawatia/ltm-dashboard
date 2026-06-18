import time
import RPi.GPIO as GPIO
import os 
 
import sys
 
import json
from datetime import datetime, timedelta
import curses
from six.moves import urllib
from Tkinter import *
from Tkinter import Button, Frame, Tk 
import subprocess
##from Tkinter import messagebox
import threading
root = Tk()
time.sleep(10)

##from uuid import getnode as get_mac
##mac = get_mac()

def getMAC(interface='eth0'):
  # Return the MAC address of the specified interface
  try:
    str = open('/sys/class/net/%s/address' %interface).read()
  except:
    str = "00:00:00:00:00:00"
  return str[0:17]


machineStop=27
cycleStart=20
cycleEnd=12
spindleStartEnd=26
jobcountPin=20



GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(cycleStart,GPIO.OUT)
GPIO.setup(cycleEnd,GPIO.OUT)
GPIO.setup(spindleStartEnd,GPIO.OUT)
GPIO.setup(machineStop,GPIO.OUT)
GPIO.output(machineStop, GPIO.HIGH)
GPIO.setup(jobcountPin,GPIO.OUT)

nojobflag=0
clearflag=0

OnlysetupFlag=0
JobCountFalg=1
CycleOnFalg=1
CycleOffFalg=0
CycleOnOffFalg=0
FirstCycleFalg=0
spindleOnOffFlag=0
CheckinOutFlag=0
MachineReasonMin=5
dataimeCheck=datetime.now()
ChecinOut=""
spindleStartDateTime=""
 

CycleList=[]
SpindleList=[]
ReasonList=[]
InspectionList=[]
multiChar=""
multiEmpChar=""
multiInspchar=""
ReasonStartDateTime=""
CheckEmpInOutFlag=0
CheckPartInOutFlag=0

Inspectionkey=0
InspectionFlag=0
keyButton=0
ReworkstartFlag=0
Reworkstrat=0
Rework=0

ReworkorSet=0
ReworkorSetFlag=0

PartKey=0
Settingkey=0

settingjobcount=0
settingmodeflag=0

edge=1
Cavity=1
MachineTimeFlag=0
PartandEmpactive=0
Reasonfalg=0
i=0
MachineStatusText = StringVar()
CycleStatusText = StringVar()
SplibdleStatusText = StringVar()
CheckinoutStatusText=StringVar()
MacAdressText=StringVar()
MessageText=StringVar()
CheckinoutStatusEmpText=StringVar()
NetworkText=StringVar()
ReasonMessageText=StringVar()
ProcessText=StringVar()
ProcessText.set("")
SequenceText=StringVar()
SequenceText.set("")
ReasonMessageReworkText=StringVar()
ReasonMessageReworkText.set("")


MachineStatusText.set("")
CycleStatusText.set("")
SplibdleStatusText.set("")
MessageText.set("")
NetworkText.set("")
CheckinoutStatusEmpText.set("")
TargetedJobText=StringVar()
TargetedJobText.set("")
JobDoneText=StringVar()
JobDoneText.set("")
NetText=StringVar()
NetText.set("")
ReasonCharText=StringVar()
ReasonCharText.set("")
CheckinoutStatusText1=StringVar()
CheckinoutStatusText1.set("")

url = "http://192.168.103.60:83/service.asmx/"
 
#~ url = "http123://bajajsonsproductfdweefionapi.fewwebeye.cloud/service.asmx/"
#~ url = "http://192.168.1.43:88/service.asmx/"
#~ url = "http://bajajsonsproductionapi.webeye.cloud/service.asmx/"
#~ url = "http://192.168.103.60:83/service.asmx/"

url2 = "http://192.168.1.14:85/service.asmx/"

#~ url = "http://bajajsonsallapi.webeye.cloud/service.asmx/"
#~ url = "http://bajajsontwoflagapi.webeye.cloud/service.asmx/"

 
class Spindle(object):
    """__init__() functions as the class constructor"""
    def __init__(self, starttime=None, endTime=None):
        self.starttime = starttime
        self.endTime = endTime
   
class clsJobCount(object):
  def __init__(self,PartID=None,Jobcount=None,JobDateTime=None,EmpID=None,jobid=None,settingmodeflag=None,toolID=None,Rework=None, edge=None, SerialNumber=None):        
        self.Jobcount=Jobcount
        self.PartID=PartID
        self.EmpID=EmpID   
        self.JobDateTime=JobDateTime 
        self.jobid=jobid
        self.settingmodeflag=settingmodeflag      
        self.toolID=toolID 
        self.Rework=Rework 
        self.edge=edge 
        self.SerialNumber=SerialNumber 

                
class clsInspection(object):
  def __init__(self,MachineID=None,PartID=None,EmpID=None,JobDateTime=None):        
        self.MachineID=MachineID
        self.PartID=PartID
        self.EmpID=EmpID   
        self.JobDateTime=JobDateTime 
        #~ self.jobid=jobid
                
        
          
class clsMotor(object):
    """__init__() functions as the class constructor"""
    def __init__(self,motorID=None, motorstarttime=None, motorendTime=None,MachineID=None, EmpID=None, PartID=None):
        self.motorID = motorID
        self.motorstarttime = motorstarttime
        self.motorendTime = motorendTime
        self.MachineID = MachineID
        self.EmpID = EmpID
        self.PartID = PartID
         
class clsCycle(object):
    """__init__() functions as the class constructor"""
    def __init__(self,CycleID=None, cyclestarttime=None, cycleendTime=None,MachineID=None, EmpID=None, PartID=None,savingmode=None):
        self.CycleID = CycleID
        self.cyclestarttime = cyclestarttime
        self.cycleendTime = cycleendTime
        self.MachineID = MachineID
        self.EmpID = EmpID
        self.PartID = PartID
        self.savingmode = savingmode


class Spindle(object):
    """__init__() functions as the class constructor"""
    def __init__(self,CycleID=None, starttime=None, endTime=None):
        self.CycleID = CycleID
        self.starttime = starttime
        self.endTime = endTime


 
class clsReason(object):
    """__init__() functions as the class constructor"""
    def __init__(self,CycleID=None,ReasonID=None, ReasonStartDateTime=None, ReasonEndDateTime=None, MachineID=None):        
        self.CycleID=CycleID
        self.ReasonID=ReasonID
        self.ReasonStartDateTime=ReasonStartDateTime
        self.ReasonEndDateTime=ReasonEndDateTime
        self.MachineID=MachineID


class clsUpdateMachine(object):
    """__init__() functions as the class constructor"""
    def __init__(self, MachineID=None,Macaddre=None ):        
        #~ self.CycleID=CycleID
        #~ self.ReasonID=ReasonID
        #~ self.ReasonStartDateTime=ReasonStartDateTime
        #~ self.ReasonEndDateTime=ReasonEndDateTime
        self.MachineID=MachineID
        self.Macaddre=Macaddre


class clsEmp(object):
    """__init__() functions as the class constructor"""
    def __init__(self,EmpID=None,EmpName=None, EmpCode=None):        
        self.EmpID=EmpID
        self.EmpName=EmpName
        self.EmpCode=EmpCode


class clsToolLife(object):
    """__init__() functions as the class constructor"""
    def __init__(self,ProdID=None,ToolID=None,MachineID=None,EmpID=None,StartDateTime=None,EndDateTime=None,SerialNumber=None,selectedge=None):        
        self.ProdID=ProdID
        self.ToolID=ToolID
        self.MachineID=MachineID
        self.EmpID=EmpID
        self.StartDateTime=StartDateTime
        self.EndDateTime=EndDateTime
        self.SerialNumber=SerialNumber
        self.selectedge=selectedge


class clsSetupdataupload(object):
    """__init__() functions as the class constructor"""
    def __init__(self,MachineID=None,StartDateTime=None,EndDateTime=None):        
        self.MachineID=MachineID
        self.StartDateTime=StartDateTime
        self.EndDateTime=EndDateTime
        
        
class clsPart(object):
    """__init__() functions as the class constructor"""
    
    def __init__(self,ProdID=None,ITEMNAME=None, ITEMCODE1=None,PROD_VER_NO=None,PROD_VER=None,SEQ_NO=None,ENG_CYCLE_TIME=None, ENG_TARGET=None,PROCESS_ID=None,LineID=None,MachineID=None,PROCESS_NAME=None, Indexval=None):        
        self.ProdID=ProdID
        self.ITEMNAME=ITEMNAME
        self.ITEMCODE1=ITEMCODE1
        self.PROD_VER_NO=PROD_VER_NO
        self.PROD_VER=PROD_VER
        self.SEQ_NO=SEQ_NO  
        self.ENG_CYCLE_TIME=ENG_CYCLE_TIME
        self.ENG_TARGET=ENG_TARGET
        self.PROCESS_ID=PROCESS_ID
        self.LineID=LineID  
        self.MachineID=MachineID 
        self.PROCESS_NAME=PROCESS_NAME 
        self.Indexval=Indexval 
        
class clsTool(object):
    """__init__() functions as the class constructor"""
    def __init__(self,ToolID=None,ToolName=None, ToolCode=None, ITEMNAME=None, PROCESS_NAME=None, PROD_VER_NO=None, PROCESS_ID=None, Edges=None, SerialNumber=None, CategoryType=None):        
        self.ToolID=ToolID
        self.ToolName=ToolName
        self.ToolCode=ToolCode        
        self.ITEMNAME=ITEMNAME        
        self.PROCESS_NAME=PROCESS_NAME
        self.PROD_VER_NO=PROD_VER_NO
        self.PROCESS_ID=PROCESS_ID
        #~ self.edge=edge 
        self.Edges=Edges 
        self.SerialNumber=SerialNumber 
        self.CategoryType=CategoryType
             
        
class clsMachineID(object):
    """__init__() functions as the class constructor"""
    def __init__(self,MachineID=None):        
        self.MachineID=MachineID


class clsMachineOffTime(object):
    """__init__() functions as the class constructor"""
    def __init__(self,MachineOffTimeinminutes=None):        
        self.MachineOffTimeinminutes=MachineOffTimeinminutes        

class clsMachineOffTimeseconds(object):
    """__init__() functions as the class constructor"""
    def __init__(self,MachineOffTimeinminutes=None):        
        self.MachineOffTimeinminutes=MachineOffTimeinminutes        


        
class clsEmpCheckInOut(object):
    """__init__() functions as the class constructor"""
    def __init__(self,CheckInOutID=None, CheckInOutStartDateTime=None, CheckInOutEndDateTime=None,EmpID=None, MachineID=None):
      self.CheckInOutID=CheckInOutID
      self.CheckInOutStartDateTime=CheckInOutStartDateTime
      self.CheckInOutEndDateTime=CheckInOutEndDateTime
      self.EmpID=EmpID
      self.MachineID=MachineID
                  
class clsPartCheckInOut(object):
    """__init__() functions as the class constructor"""
    def __init__(self,CheckInOutID=None, CheckInOutStartDateTime=None, CheckInOutEndDateTime=None,PartID=None, MachineID=None):
      self.CheckInOutID=CheckInOutID
      self.CheckInOutStartDateTime=CheckInOutStartDateTime
      self.CheckInOutEndDateTime=CheckInOutEndDateTime
      self.PartID=PartID
      self.MachineID=MachineID

class clsReasonList(object):
    """__init__() functions as the class constructor"""
    def __init__(self,ReasonID=None,ReasonName=None):        
        self.ReasonID=ReasonID
        self.ReasonName=ReasonName
        
   
class clsRejJob(object):
    """__init__() functions as the class constructor"""
    def __init__(self,MachineID=None, EmpID=None, PartID=None,RejectionJobCount=None, RejJobDateTime=None):
        self.MachineID = MachineID
        self.EmpID = EmpID
        self.PartID = PartID
        self.RejectionJobCount = RejectionJobCount
        self.RejJobDateTime = RejJobDateTime
        
class clsshift(object):
    """__init__() functions as the class constructor"""
    def __init__(self,ToTime=None): 
      self.ToTime=ToTime
 
class clsToolCheckInOut(object):
    """__init__() functions as the class constructor"""
    def __init__(self,ToolInOutID=None, CheckInOutStartDateTime=None, CheckInOutEndDateTime=None,ToolID=None, MachineID=None):
      self.ToolInOutID=ToolInOutID
      self.CheckInOutStartDateTime=CheckInOutStartDateTime
      self.CheckInOutEndDateTime=CheckInOutEndDateTime
      self.ToolID=ToolID
      self.MachineID=MachineID 
 
def internet_on():
  try:
  #~ if 1==1:
    #urllib.request.urlopen('https://www.google.com', timeout=3)
    ##urllib.request.urlopen('http://dummy.sanmin.in', timeout=1)
    #~ urllib.request.urlopen('https://www.bing.com', timeout=5)   
    urllib.request.urlopen('http://192.168.103.60:88', timeout=8)   
    #~ urllib.request.urlopen('https12://www2.bifdihgngbinghsdfjhsdkf.com', timeout=3)   
    return True
  except Exception:
    return False        


def internet_oncheckagain():
  try:
    
    urllib.request.urlopen('http://bajajsonsproductionapi.webeye.cloud/service.asmx', timeout=5) 
    
    #urllib.request.urlopen('https://www.google.com', timeout=3)
    ##urllib.request.urlopen('http://dummy.sanmin.in', timeout=1)
    #~ urllib.request.urlopen('https://www.bing.com', timeout=5)   
    #~ urllib.request.urlopen('https12://www2.bifdihgngbinghsdfjhsdkf.com', timeout=3)   
    return True
  except Exception:
    return False        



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


def reworkcheck():
  global Rework
  Rework=1
  print('rework checking')
  with open ('Reworkon.json', 'r') as myfile:
    Reworkhere=myfile.read()
    print(' Reworkhere '+str(Reworkhere))
    if Reworkhere=='1':
      print(' Reworkhere Rework Rework'+str(Reworkhere))
      ReasonMessageReworkText.set("Rework in Progress")
    if Reworkhere=='0':
      ReasonMessageReworkText.set("")

reworkcheck()    

  


def UrlCall2(data,method):
  try:
    encodeddata = urllib.parse.urlencode(data).encode('UTF-8')
    req = urllib.request.Request(url2+method, encodeddata)
    #~ print('url ' +str(url))
    #~ print('method ' +str(method))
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
  


OfflineFlag=1
ProgramStartFlag=0

with open ('ProgramRunTime.json', 'r') as myfile:
  ProgramStartTime=myfile.read()
  myfile.close()
  if ProgramStartTime!="":
    ProgramStartFlag=1
    
    
InternetMessage=StringVar()
MachineStatus=StringVar()
HeaderText=StringVar()
KeyPress=StringVar()
 
NetCheckTime=datetime.now()
NetCheckTime = NetCheckTime+timedelta(minutes = 1)



print("ProgramStartFlag "+str(ProgramStartFlag)) 


ethMAC=getMAC('eth0')
print("eth0 "+str(ethMAC))
wlanMAC=getMAC('wlan0')
print("wlan0 "+str(wlanMAC))

   
MachineID=0
EmpID=0
SerialNumber=0
selectedge=0
InspEmpID=0
PartID=0
EmpName=""
PartName=""
ToolID=0
ToolCode=0
def SelectMachineID():
    global wlanMAC
    global MachineID
    if  1==2:
        
      if internet_on()== True:
        try:
          print("Mac ="+str(wlanMAC))
          data = {'DeviceMacID':str(wlanMAC)}
          method="SelectMachineID"
          data=UrlCall(data,method)
          MachineIDList=[]
          for i in data['Machine']:
            MachineIDList.append(clsMachineID(i['MachineID']))
            print (i['MachineID'])
          MachineID_json = json.dumps([ob.__dict__ for ob in MachineIDList])
          print(MachineID_json)
          with open('MachineIDData.json','w') as f:
            f.write("%s" % (MachineID_json))

          return data['Machine'][0]['MachineID']
        except Exception:

          pass

      else:
        with open ('MachineIDData.json', 'r') as myfile:
          position=myfile.read()
          myfile.close()
           
          if position!="":
            jsondata  = json.loads(position)
            MachineIDList=[]
            for i in jsondata:
              print(i['MachineID'])
              return i['MachineID']

    with open ('MachineIDDataOffline.json', 'r') as myfile:
    
      MachineID=myfile.read()
      print('MachineIDDataOffline ' +str(MachineID))
      myfile.close()
    
 

NetworkCheck=internet_on()

print("NetworkCheck "+str(NetworkCheck))

running = True
##if internet_on()== True:
#~ MachineID=SelectMachineID()   
#~ MachineID=131
SelectMachineID()
Macaddre=wlanMAC
##else:
##  pass
##  python = sys.executable
##  os.execl(python, python, * sys.argv)

offlinemodecheck=1

shiftend1=""
shiftend2=""

print("MachineID  " +str(MachineID))

##MachineID=23

print("MachineID  " +str(MachineID))




def SelectShift():
    global shiftend1
    global shiftend2
    if internet_on()== True:
      try:
        
        data =""
        method="SelectShift"
        data=UrlCall(data,method)
        shiftList=[]
        for i in data['ShiftList']:
          shiftList.append(clsshift(i['ToTime']))
          if len(shiftList)==1:
            shiftend1=i['ToTime']
          else:
            shiftend2=i['ToTime']
          
        shift_json = json.dumps([ob.__dict__ for ob in shiftList])
        print(shift_json)
        with open('shifttimedata.json','w') as f:
          f.write("%s" % (shift_json))

         
      except Exception:

        pass

    else:
      with open ('shifttimedata.json', 'r') as myfile:
        position=myfile.read()
        myfile.close()
         
        if position!="":
          jsondata  = json.loads(position)
          shiftList=[]
          for i in jsondata:
            shiftList.append(clsshift(i['ToTime']))
            if len(shiftList)==1:
              shiftend1=i['ToTime']
            else:
              shiftend2=i['ToTime']
            



SelectShift()

print("shiftend1 "+str(shiftend1))
print("shiftend2 "+str(shiftend2))
 


def SelectMachineOffTime():
  global MachineReasonMin
  global MachineID
   
  try:
      
    if internet_on()== True:
      ##if MachineID== 0:
        ##MachineID=SelectMachineID() 
        #~ MachineID=131
      try:
        data = {'MachineID': MachineID}
        method="SelectMachineOffTime"
        data=UrlCall(data,method)
        MachineOffTimeList=[]
        for i in data['MachineOffTime']:
          MachineOffTimeList.append(clsMachineOffTime(i['MachineOffTimeinminutes']))
          print (i['MachineOffTimeinminutes'])
        MachineOffTime_json = json.dumps([ob.__dict__ for ob in MachineOffTimeList])
        print(MachineOffTime_json)
        with open('MachineOffTime.json','w') as f:
          f.write("%s" % (MachineOffTime_json))
        MachineReasonMin=data['MachineOffTime'][0]['MachineOffTimeinminutes']
        print("MachineOffTime  " +str(MachineReasonMin))
      except Exception:
        #~ python = sys.executable
        #~ os.execl(python, python, * sys.argv)
        pass
    else:
      with open ('MachineOffTime.json', 'r') as myfile:
        position=myfile.read()
        myfile.close()
        
        if position!="":
          jsondata  = json.loads(position)
          MachineIDList=[]
          print("MachineOffTime  " +str(MachineReasonMin))
          #~ MachineReasonMin=i['MachineOffTime  ']
          for i in jsondata:
            print("MachineOffTimeinminutes"+str(i['MachineOffTimeinminutes']))
            MachineReasonMin=i['MachineOffTimeinminutes']
  except Exception:
    pass
     
SelectMachineOffTime()

MachineReasonMinsecond=50 

def SelectMachineOffTimesecond():
  global MachineReasonMinsecond
  global MachineID
   
  try:
  #~ if 1==1:
      
    if internet_on()== True:
      ##if MachineID== 0:
        ##MachineID=SelectMachineID() 
        #~ MachineID=131
      try:
        data = {'MachineID': MachineID}
        method="SelectMachineOffTimesecond"
        data=UrlCall(data,method)
        MachineOffTimeList=[]
        for i in data['MachineOffTime']:
          MachineOffTimeList.append(clsMachineOffTimeseconds(i['MachineOffTimeinminutes']))
          print (i['MachineOffTimeinminutes'])
        MachineOffTime_json = json.dumps([ob.__dict__ for ob in MachineOffTimeList])
        print(MachineOffTime_json)
        with open('MachineOffTimesecond.json','w') as f:
          f.write("%s" % (MachineOffTime_json))
        MachineReasonMinsecond=data['MachineOffTime'][0]['MachineOffTimeinminutes']
        # ~ print("MachineReason Min second  " +str(MachineReasonMinsecond))
      except Exception:
        #~ python = sys.executable
        #~ os.execl(python, python, * sys.argv)
        pass
    else:
      with open ('MachineOffTimesecond.json', 'r') as myfile:
        position=myfile.read()
        myfile.close()
        
        if position!="":
          jsondata  = json.loads(position)
          MachineIDList=[]
          print("Machine Reason Min second  " +str(MachineReasonMinsecond))
          #~ MachineReasonMin=i['MachineOffTime']
          for i in jsondata:
            print("MachineOffTimeinminutes"+str(i['MachineOffTimeinminutes']))
            MachineReasonMinsecond=i['MachineOffTimeinminutes']
  except Exception:
    pass
  
SelectMachineOffTimesecond()

 

def Refresh():
  try:
  #~ if 1==1:
      
      
   SelectMachineOffTime()
   if internet_on()== True:
     print("Internet is on ")
     data = {'MachineID': MachineID}
     method="SelectEmployee"
     data=UrlCall(data,method)
     #~ print("EMP data"+str(data))
     EmployeeList=[]
     for i in data['EmployeeList']:
       EmployeeList.append(clsEmp(i['EmpID'],i['EmpName'],i['CheckInOutCode']))
      

     Employee_json = json.dumps([ob.__dict__ for ob in EmployeeList])
    

     with open('EmployeeData.json','w') as f:
       f.write("%s" % (Employee_json))



     data = {'MachineID': MachineID}
     method="SelectItemProductnew"
     data=UrlCall(data,method)
     print("Item data here")
     PartList=[]
     for i in data['ItemProduct']:
       PartList.append(clsPart(i['ProdID'],i['ITEMNAME'],i['ITEMCODE1'],i['PROD_VER_NO'],i['PROD_VER'],i['SEQ_NO'],i['ENG_CYCLE_TIME'],i['ENG_TARGET'],i['PROCESS_ID'],i['LineID'],i['MachineID'],i['PROCESS_NAME'],i['Indexval']))
     
     Part_json = json.dumps([ob.__dict__ for ob in PartList])
    

     with open('PartData.json','w') as f:
       f.write("%s" % (Part_json))   
       print("Item data here")

     data = {'MachineID': MachineID}
     method="SelectItemProductnewall"
     data=UrlCall(data,method)
     print("Item data here")
     PartList=[]
     for i in data['ItemProduct']:
       PartList.append(clsPart(i['ProdID'],i['ITEMNAME'],i['ITEMCODE1'],i['PROD_VER_NO'],i['PROD_VER'],i['SEQ_NO'],i['ENG_CYCLE_TIME'],i['ENG_TARGET'],i['PROCESS_ID'],i['LineID'],i['MachineID'],i['PROCESS_NAME'],i['Indexval']))
     
     Part_json = json.dumps([ob.__dict__ for ob in PartList])
    

     with open('PartDataall.json','w') as f:
       f.write("%s" % (Part_json))   
       print("Item data here")

     
     data = ""
     method="SelectReason"
     data=UrlCall(data,method)
   
     SelectReasonList=[]
     for i in data['Reason']:
       SelectReasonList.append(clsReasonList(i['ReasonID'],i['ReasonName']))
      

     Reason_json = json.dumps([ob.__dict__ for ob in SelectReasonList])
    
        
     with open('ReasonListData.json','w') as f:
       f.write("%s" % (Reason_json))
       
      
      

     data = {'MachineID': MachineID}
     #~ method="SelectToolsnew"
     #~ method="SelectTool29032023"
     method="SelectTool21062023"
     #~ print("Reason listtt "+str(data)) 
     print('hi 23')
     data=UrlCall(data,method)
     if data!="Error":
       ToolsList=[]
       for i in data['ToolsList']:
         ToolsList.append(clsTool(i['ToolID'],i['ToolName'],i['ToolCode'],i['ITEMNAME'] ,i['PROCESS_NAME'], i['PROD_VER_NO'], i['PROCESS_ID'], i['Edges'], i['SerialNumber'], i['CategoryType']))
      

       Tool_json = json.dumps([ob.__dict__ for ob in ToolsList])
    

       with open('ToolData.json','w') as f:
         f.write("%s" % (Tool_json))
         


## for prod version
     data = {'MachineID': MachineID}
     method="SelectProdVersion"
     data=UrlCall(data,method)
     PartList=[]
     for i in data['ItemProduct']:
       PartList.append(clsPart(i['ProdID'],i['ITEMNAME'],i['ITEMCODE1'],i['PROD_VER_NO'],i['PROD_VER'],i['SEQ_NO'],i['ENG_CYCLE_TIME'],i['ENG_TARGET'],i['PROCESS_ID'],i['LineID'],i['MachineID'],i['PROCESS_NAME']))
     
     Part_json = json.dumps([ob.__dict__ for ob in PartList])

     with open('Prodversion.json','w') as f:
       f.write("%s" % (Part_json))   
       print("prod ver data here")
     



## for process name
     data = {'MachineID': MachineID}
     #~ method="SelectVersionProcess"
     method="SelectItemProductnewall"
     data=UrlCall(data,method)
     print("Item data here SelectVersionProcess")
     PartList=[]
     for i in data['ItemProduct']:
       PartList.append(clsPart(i['ProdID'],i['ITEMNAME'],i['ITEMCODE1'],i['PROD_VER_NO'],i['PROD_VER'],i['SEQ_NO'],i['ENG_CYCLE_TIME'],i['ENG_TARGET'],i['PROCESS_ID'],i['LineID'],i['MachineID'],i['PROCESS_NAME']))
     
     Part_json = json.dumps([ob.__dict__ for ob in PartList])

     with open('Processname.json','w') as f:
       f.write("%s" % (Part_json))   
       print("process data here")
     
         
            
  except Exception:
    pass
     

Refresh()

##11/05/2023

def toolstartend():
  global ToolID
  global MachineID
  global EmpID
  global SerialNumber
  global selectedge
  

  #~ EmpID=1432

  with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
    PartID=myfile.read()
    myfile.close()

  with open ('CheckInOut/Toolcheckinout.json', 'r') as myfile:
    ToolIDfile=myfile.read()
    myfile.close()
  

  Itemnameadded=""
  Itemnveradded=""
  Itemprocadded=""
  print('thispartname in the toolstartend  ' +str(PartID))
  print('thispartname in the ToolIDfile  ' +str(ToolIDfile))
  with open('PartDataall.json') as myfile:
    position = myfile.read()
    if position!="":
      jsondata  = json.loads(position)
      for i in jsondata:
        if i['ProdID']==int(PartID):
          Itemnameadded= i['ITEMNAME']
          Itemnveradded= i['PROD_VER_NO']
          Itemprocadded= i['PROCESS_ID']
          print('thispartname in the Itemnameadded  ' +str(Itemnameadded))
          print('thispartname in the Itemnveradded  ' +str(Itemnveradded))
          print('thispartname in the Itemprocadded  ' +str(Itemprocadded))
  
  with open('ToolData.json') as myfile:
    position = myfile.read()
    if position!="":
      jsondata  = json.loads(position)
      atoll=1

      for i in jsondata:
        if i['ITEMNAME']==Itemnameadded and Itemnveradded== i['PROD_VER_NO'] and Itemprocadded==i['PROCESS_ID']:


          if ToolIDfile!="10":
            print('only 1 tool selected')
            print('thispartname in the ToolIDfile  ' +str(ToolIDfile))
            ToolLifeList=[]
            ToolLifeList.append(clsToolLife(PartID,ToolIDfile,MachineID,EmpID,time.strftime("%Y-%m-%d %H:%M:%S"),time.strftime("%Y-%m-%d %H:%M:%S"),SerialNumber,selectedge))
            ToolLifeList_json = json.dumps([ob.__dict__ for ob in ToolLifeList])
            ToolLifeFileName=str(time.strftime("%Y%m%d%H%M%S"))

            with open('ToolData/'+ToolLifeFileName+'.json','w') as f:
              f.write("%s" % (ToolLifeList_json))
              print('file write')
            
            break
            
          print('atolll '+str(atoll))
          ToolID=i['ToolID']
          print('ToolID ' +str(ToolID))
          time.sleep(1)
          #~ if internet_on()== True:
          ToolLifeList=[]
          ToolLifeList.append(clsToolLife(PartID,ToolID,MachineID,EmpID,time.strftime("%Y-%m-%d %H:%M:%S"),time.strftime("%Y-%m-%d %H:%M:%S"),SerialNumber,selectedge))
          ToolLifeList_json = json.dumps([ob.__dict__ for ob in ToolLifeList])
          ToolLifeFileName=str(time.strftime("%Y%m%d%H%M%S"))


          with open('ToolData/'+ToolLifeFileName+'.json','w') as f:
            f.write("%s" % (ToolLifeList_json))
            print('file write')

#~ toolstartend()

  
time.strftime("%Y-%m-%d %H:%M:%S")


spindleOffFlag=1
MachineOffFlag=1
dataimeaddingminuts = datetime.now()
dataimeaddingminuts = dataimeaddingminuts - timedelta(minutes = MachineReasonMin)

signalwaittime= datetime.now()
signalwaittime= signalwaittime + timedelta (seconds =10)


datetimeLastUpdate=datetime.now()
datetimeLastUpdate = datetimeLastUpdate+timedelta(minutes = 1)

datetimeLastUpdate2=datetime.now()
datetimeLastUpdate2 = datetimeLastUpdate2+timedelta(seconds = 20)
print("time is",str(datetimeLastUpdate2))

def clearscrrentxt():
  
      MessageText.set("")
      CheckinoutStatusText1.set("")
      CheckinoutStatusText.set("")
      CheckinoutStatusEmpText.set("")
      ReasonMessageText.set("")
      SplibdleStatusText.set("")
      NetworkText.set("")
      TargetedJobText.set("")
      JobDoneText.set("")
      

NetworkkText=StringVar()  
NetworkkText.set("Test1Test1")         
CheckinoutStatusEmpTextt=StringVar()      
CheckinoutStatusEmpTextt.set("Test1   Test1")
ITEMCODE1 ="011304" 
PROCESS_NAME ="" 
ITEMNAME=""
ProcessName=""
explanation=""
explanation1=""
explanation2=""
explanation3=""
explanation4=""
explanation5=""
explanation6=""
explanation7=""
explanation8=""
explanation9=""
explanation10=""
explanation11=""
explanation12=""
explanation13=""
explanation14=""
explanation15=""
explanation16=""
explanation17=""
explanation18=""
explanation19=""
explanation20=""
explanation21=""
explanation31=""
explanation32=""
explanation33=""
explanation34=""
explanation35=""
explanation36=""
explanation37=""
explanation38=""
explanation39=""
explanation40=""
explanation41=""
explanation42=""
explanation43=""
explanation44=""
explanation45=""
explanation46=""
explanation47=""
explanation48=""
explanation49=""
explanation50=""
explanation51=""
explanation52=""
explanation53=""
explanation54=""
explanation55=""
explanation56=""
explanation57=""
explanation58=""
explanation59=""
explanation60=""
newitemid1=""
newitemid2=""
newitemid3=""
newitemid4=""
newitemid5=""
newitemid6=""
newitemid7=""
newitemid8=""
newitemid9=""
newitemid10=""
newitemid11=""
newitemid12=""
newitemid13=""
newitemid14=""
newitemid15=""
newitemid16=""
newitemid17=""
newitemid18=""
newitemid19=""
newitemid20=""
newitemid21=""
newitemid22=""
newitemid23=""
newitemid24=""
newitemid25=""
newitemid26=""
newitemid27=""
newitemid28=""
newitemid29=""
newitemid30=""
newitemid31=""
newitemid32=""
newitemid33=""
newitemid34=""
newitemid35=""
newitemid36=""
newitemid37=""
newitemid38=""
newitemid39=""
newitemid40=""
newitemid41=""
newitemid42=""
newitemid43=""
newitemid44=""
newitemid45=""
newitemid46=""
newitemid47=""
newitemid48=""
newitemid49=""
newitemid50=""

newitemidall=""


combinechar=""
WinCategorycheck=""
WinCategorycheckflag=0
combinetoolchar=""
combinetoolchart=""
forprocessc=""
test=""
toolproces=""
processpass1=""
processpass2=""
processpass3=""
processpass4=""
processpass5=""
processpass6=""
processpass7=""
processpass8=""
processpass9=""
processpass10=""
processpass11=""

procesfind=""
procesfind2=""
processfind1=""
processfind2=""
processfind3=""
processfind4=""
processfind5=""
processfind6=""
processfind7=""
processfind8=""
processfind9=""
processfind10=""
processfind11=""



processpass12=""
processpass13=""
processpass14=""
processpass15=""
processpass16=""
processpass17=""
processpass18=""
processpass19=""
processpass20=""
processpass21=""
processpass22=""
processpass23=""
processpass24=""
processpass25=""
processpass26=""
processpass27=""
processpass28=""
processpass29=""
processpass30=""
processpass31=""
processpass32=""
processpass33=""
processpass34=""
processpass35=""
processpass36=""
processpass37=""
processpass38=""
processpass39=""
processpass40=""
processpass41=""
processpass42=""
processpass43=""
processpass44=""
processpass45=""
processpass46=""
processpass47=""
processpass48=""
processpass49=""
processpass50=""
processpass=""
increasproces=1
increasetool=1
increaseupdatedtool=1

toolpass1=""
toolpass2=""
toolpass3=""
toolpass4=""
toolpass5=""
toolpass6=""
toolpass7=""
toolpass8=""
toolpass9=""
toolpass10=""
toolpassall=""
toolprocesspass=""
processtest=""

updateditemname=""
updateditemid=""
updatedtoolname=""
updatedtoolid=""
updatedprocessname=""
toolchar=""
passtoolchar=""
destroywinflag=0

multitool1=""
multitool2=""
multitool3=""
multitool4=""
multitool5=""
multitool6=""
multitool7=""
multitool8=""
multitool9=""
multitool10=""
multitool11=""
multitool12=""
multitool13=""
multitool14=""
multitool15=""
multitool16=""
multitool17=""
multitool18=""
multitool19=""
multitool20=""
multitoolall=""

multitoolid1=""
multitoolid2=""
multitoolid3=""
multitoolid4=""
multitoolid5=""
multitoolid6=""
multitoolid7=""
multitoolid8=""
multitoolid9=""
multitoolid10=""
multitoolid11=""
multitoolid12=""
multitoolid13=""
multitoolid14=""
multitoolid15=""
multitoolid16=""
multitoolid17=""
multitoolid18=""
multitoolid19=""
multitoolid20=""
multitoolid21=""
multitoolid22=""
multitoolid23=""
multitoolid24=""
multitoolid25=""
multitoolid26=""
multitoolid27=""
multitoolid28=""
multitoolid29=""
multitoolid30=""
multitoolid31=""
multitoolid32=""
multitoolid33=""
multitoolid34=""
multitoolid35=""
multitoolid36=""
multitoolid37=""
multitoolid38=""
multitoolid39=""
multitoolid40=""
multitoolid41=""
multitoolid42=""
multitoolid43=""
multitoolid44=""
multitoolid45=""
multitoolid46=""
multitoolid47=""
multitoolid48=""
multitoolid49=""
multitoolid50=""
multitoolidall=""
temptoolname=""


prodver1=""
prodver2=""
prodver3=""
prodver4=""
prodver5=""
prodver6=""
prodver7=""
prodver8=""

processforid1=""
processforid2=""
processforid3=""
processforid4=""
processforid5=""
processforid6=""
processforid7=""
processforid8=""
processforid9=""



charpro=""
passcharpro=""
            

shubhamtest=""
toolflaglast=0
tolseleflag=0
lastlydestroy=0
prodverflag=0
saveanddestroyflag=0
onceenterflag=0
onceenterflag2=0
 
ProText=StringVar()
ProText.set("hi ProText")
ReworkFlag=0
singlever=0


prodvera=""
prodverb=""
prodverc=""
prodverd=""
prodvere=""

seconfitemwin=0
nextval=0
blokitemwin=0
rajlaxmi=1
increasetoolnext=0
entertheser=0
Serialnumberenter=0
minuskeypress=0
subtractkeyprs=0
startfromreasonenterflag=0
def sleep(event):
    global ReasonMessageReworkText
    global keyButton
    global PartKey
    global MachineID
##    global CheckinoutStatusText
    global MessageText
    global ProText
    global Settingkey
    global nojobflag    
    global Inspectionkey
    global InspectionFlag   
    global OnlysetupFlag 
    global ToolFlag
    global ProcessName
    global ITEMNAME
    global ITEMCODE1
    global explanation
    global explanation1
    global explanation2
    global explanation3
    global explanation4
    global explanation5
    global explanation6
    global explanation7
    global explanation8
    global explanation9
    global explanation10
    global explanation11
    global explanation12
    global explanation13
    global explanation14
    global explanation15
    global explanation16
    global explanation17
    global explanation18
    global explanation19
    global explanation20
    global explanation21
    global explanation31
    global explanation32
    global explanation33
    global explanation34
    global explanation35
    global explanation36
    global explanation37
    global explanation38
    global explanation39
    global explanation40
    global explanation41
    global explanation42
    global explanation43
    global explanation44
    global explanation45
    global explanation46
    global explanation47
    global explanation48
    global explanation49
    global explanation50
    global explanation51
    global explanation52
    global explanation53
    global explanation54
    global explanation55
    global explanation56
    global explanation57
    global explanation58
    global explanation59
    global explanation60
    global newitemid1
    global newitemid2
    global newitemid3
    global newitemid4
    global newitemid5
    global newitemid6
    global newitemid7
    global newitemid8
    global newitemid9
    global newitemid10
    global newitemid11
    global newitemid12
    global newitemid13
    global newitemid14
    global newitemid15
    global newitemid16
    global newitemid17
    global newitemid18
    global newitemid19
    global newitemid20
    global newitemid21
    global newitemid22
    global newitemid23
    global newitemid24
    global newitemid25
    global newitemid26
    global newitemid27
    global newitemid28
    global newitemid29
    global newitemid30
    global newitemid31
    global newitemid32
    global newitemid33
    global newitemid34
    global newitemid35
    global newitemid36
    global newitemid37
    global newitemid38
    global newitemid39
    global newitemid40
    global newitemid41
    global newitemid42
    global newitemid43
    global newitemid44
    global newitemid45
    global newitemid46
    global newitemid47
    global newitemid48
    global newitemid49
    global newitemid50
    global newitemidall
    
    global ProText
    global processpass1
    global processpass2
    global processpass3
    global processpass4
    global processpass5
    global processpass6
    global processpass7
    global processpass8
    global processpass9
    global processpass10
    global processpass11
    global processpass12
    global processpass13
    global processpass14
    global processpass15
    global processpass16
    global processpass17
    global processpass18
    global processpass19
    global processpass20
    global processpass21
    global processpass22
    global processpass23
    global processpass24
    global processpass25
    global processpass26
    global processpass27
    global processpass28
    global processpass29
    global processpass30
    global processpass31
    global processpass32
    global processpass33
    global processpass34
    global processpass35
    global processpass36
    global processpass37
    global processpass38
    global processpass39
    global processpass40
    global processpass41
    global processpass42
    global processpass43
    global processpass44
    global processpass45
    global processpass46
    global processpass47
    global processpass48
    global processpass49
    global processpass50
    global processpass
    global increasproces
    global toolflaglast
    global tolseleflag
    global lastlydestroy
    global prodverflag
    global toolproces
    global toolpass1
    global toolpass2
    global toolpass3
    global toolpass4
    global toolpass5
    global toolpass6
    global toolpass7
    global toolpass8
    global toolpass9
    global toolpass10
    global toolpassall
    global toolpassall
    global toolprocesspass
    global increasetool
    global shubhamtest
    global processtest
    global PartID
    global ToolID
    global updateditemname
    global updatedtoolname
    global updatedprocessname
    global toolchar
    global passtoolchar
    global destroywinflag
    global multitool1
    global multitool2
    global multitool3
    global multitool4
    global multitool5
    global multitool6
    global multitool7
    global multitool8
    global multitool9
    global multitool10
    global multitool11
    global multitool12
    global multitool13
    global multitool14
    global multitool15
    global multitool16
    global multitool17
    global multitool18
    global multitool19
    global multitool20
    global multitoolall
    global multitoolid1
    global multitoolid2
    global multitoolid3
    global multitoolid4
    global multitoolid5
    global multitoolid6
    global multitoolid7
    global multitoolid8
    global multitoolid9
    global multitoolid10
    global multitoolid11
    global multitoolid12
    global multitoolid13
    global multitoolid14
    global multitoolid15
    global multitoolid16
    global multitoolid17
    global multitoolid18
    global multitoolid19
    global multitoolid20
    global multitoolid21
    global multitoolid22
    global multitoolid23
    global multitoolid24
    global multitoolid25
    global multitoolid26
    global multitoolid27
    global multitoolid28
    global multitoolid29
    global multitoolid30
    global multitoolid31
    global multitoolid32
    global multitoolid33
    global multitoolid34
    global multitoolid35
    global multitoolid36
    global multitoolid37
    global multitoolid38
    global multitoolid39
    global multitoolid40
    global multitoolid41
    global multitoolid42
    global multitoolid43
    global multitoolid44
    global multitoolid45
    global multitoolid46
    global multitoolid47
    global multitoolid48
    global multitoolid49
    global multitoolid50
    global multitoolidall
    global updatedtoolid
    global temptoolname
    global increaseupdatedtool
    global updateditemid
    global onceenterflag
    global onceenterflag2
    global procesfind
    global procesfind2
    global processfind1
    global processfind2
    global processfind3
    global processfind4
    global processfind5
    global processfind6
    global processfind7
    global processfind8
    global processfind9
    global processfind10
    global processfind11
    global ReworkFlag
    global stratprodver
    global charpro
    global passcharpro
    global prodvera
    global prodverb
    global prodverc
    global prodverd
    global prodvere
    global seconfitemwin
    global nextval
    global prodver1
    global prodver2
    global prodver3
    global prodver4
    global prodver5
    global prodver6
    global prodver7
    global prodver8
    global processforid1
    global processforid2
    global processforid3
    global processforid4
    global processforid5
    global processforid6
    global processforid7
    global processforid8
    global processforid9
    global blokitemwin
    global rajlaxmi
    global WinCategorycheck
    global WinCategorycheckflag
    global increasetoolnext
    global edge
    global startfromreasonenterflag
    global reasoncategory
    global subtractkeyprs
    print(event.keysym)
     
    increas=1
    #~ MachineID=112
    checkinmsg=MessageText.get()
    if event.keysym=="KP_Subtract" and keyButton==0  and OnlysetupFlag==0:
      Refresh()
      ReasonMessageReworkText.set("")
      subtractkeyprs=1
      with open ('Jobcounttemp.json', 'w') as f:
        Currentjobheretemp=0
        f.write("%s" % (Currentjobheretemp))
        f.close()
      with open ('Reworkon.json', 'w') as f:
        Rework=0
        Reworktemp=0
        f.write("%s" % (Reworktemp))
        f.close()
        
        currentjob()


    if (subtractkeyprs==1) or (startfromreasonenterflag==1):
      print('subtractkeyprs subtractkeyprs'+str(subtractkeyprs)) 
      print('startfromreasonenterflag startfromreasonenterflag'+str(startfromreasonenterflag)) 
      print('startfromreasonenterflag'+str(startfromreasonenterflag)) 
    #~ if startfromreasonenterflag==1:
      rajlaxmi=1
      nextval=0
      increasproces=1
      increasetool=1
      blokitemwin=0

      onceenterflag=0
      with open('PartData.json') as myfile:
        position = myfile.read()
        if position!="":
          jsondata  = json.loads(position)
          for i in jsondata:
            #~ print("jsondata ITEMNAME" +str(jsondata))
            #~ print("jsondata ITEMCODE1" +str(ITEMCODE1))
            explanation="explanation"
            if i['MachineID']==122 or i['MachineID']==112 or i['MachineID']==113 :
              
              explanation=explanation+ str(increas)
              
              #~ print("explanation   "+str(explanation))
              explanation=i['ITEMNAME']
              processpas=i['ITEMNAME']
              toolprocesspass=i['ITEMNAME']
              procesfind=i['PROCESS_NAME']
              #~ toolprocesspass=i['PROCESS_NAME']
              ITEMNAME=i['ITEMNAME']
              if increas==1:
                 explanation1= "0" + str(increas) + ".  " + explanation
                 processpass1=processpas
                 toolpass1=toolprocesspass
                 processfind1=procesfind
                 PartID==i['ProdID']
                 newitemid1=i['ProdID']
              if increas==2:
                 explanation2="0" + str(increas) + ".  " + explanation
                 processpass2=processpas
                 processfind2=procesfind
                 PartID==i['ProdID']
                 newitemid2=i['ProdID']
              if increas==3:
                 explanation3= "0" + str(increas) + ".  " + explanation
                 processpass3=processpas
                 processfind3=procesfind
                 PartID==i['ProdID']
                 newitemid3=i['ProdID']
              if increas==4:
                 explanation4= "0" + str(increas) + ".  " +  explanation
                 processpass4=processpas
                 processfind4=procesfind
                 PartID==i['ProdID']
                 newitemid4=i['ProdID']
              if increas==5:
                 explanation5= "0" + str(increas) + ".  " +  explanation
                 processpass5=processpas
                 processfind5=procesfind
                 PartID==i['ProdID']
                 newitemid5=i['ProdID']
              if increas==6:
                 explanation6= "0" + str(increas) + ".  " + explanation
                 processpass6=processpas
                 processfind6=procesfind
                 PartID==i['ProdID']
                 newitemid6=i['ProdID']
              if increas==7:
                 explanation7= "0" + str(increas) + ".  " +explanation
                 processpass7=processpas
                 processfind7=procesfind
                 PartID==i['ProdID']
                 newitemid7=i['ProdID']
              if increas==8:
                 explanation8= "0" + str(increas) + ".  " +explanation
                 processpass8=processpas
                 processfind8=procesfind
                 PartID==i['ProdID']
                 newitemid8=i['ProdID']
              if increas==9:
                 explanation9="0" + str(increas) + ".  " + explanation
                 processpass9=processpas
                 processfind9=procesfind
                 PartID==i['ProdID']
                 newitemid9=i['ProdID']
              if increas==10:
                 explanation10= str(increas) + ".  " +explanation
                 processpass10=processpas
                 processfind10=procesfind
                 PartID==i['ProdID']
                 newitemid10=i['ProdID']
              if increas==11:
                 explanation11= str(increas) + ".  " +explanation
                 processpass11=processpas
                 processfind11=procesfind
                 PartID==i['ProdID']
                 newitemid11=i['ProdID']
              if increas==12:
                 explanation12=str(increas) + ".  " +explanation
                 processpass12=processpas
                 PartID==i['ProdID']
                 newitemid12=i['ProdID']
              if increas==13:
                 explanation13=str(increas) + ".  " +explanation
                 processpass13=processpas
                 PartID==i['ProdID']
                 newitemid13=i['ProdID']
              if increas==14:
                 explanation14=str(increas) + ".  " +explanation
                 processpass14=processpas
                 PartID==i['ProdID']
                 newitemid14=i['ProdID']
              if increas==15:
                 explanation15=str(increas) + ".  " +explanation
                 processpass15=processpas
                 PartID==i['ProdID']
                 newitemid15=i['ProdID']
                 #~ print("process 15     "+str(processpass15))
              if increas==16:
                 explanation16=str(increas) + ".  " +explanation
                 processpass16=processpas
                 PartID==i['ProdID']
                 newitemid16=i['ProdID']
              if increas==17:
                 explanation17=str(increas) + ".  " +explanation
                 processpass17=processpas
                 PartID==i['ProdID']
                 newitemid17=i['ProdID']
              if increas==18:
                 explanation18=str(increas) + ".  " +explanation
                 processpass18=processpas
                 PartID==i['ProdID']
                 newitemid18=i['ProdID']
              if increas==19:
                 explanation19=str(increas) + ".  " +explanation
                 processpass19=processpas
                 PartID==i['ProdID']
                 newitemid19=i['ProdID']
              if increas==20:
                 explanation20=str(increas) + ".  " +explanation
                 processpass20=processpas
                 PartID==i['ProdID']
                 newitemid20=i['ProdID']

              if increas==21:
                 explanation31=str(increas) + ".  " +explanation
                 processpass21=processpas
                 PartID==i['ProdID']
                 newitemid21=i['ProdID']
              if increas==22:
                 explanation32=str(increas) + ".  " +explanation
                 processpass22=processpas
                 PartID==i['ProdID']
                 newitemid22=i['ProdID']
              if increas==23:
                 explanation33=str(increas) + ".  " +explanation
                 processpass23=processpas
                 PartID==i['ProdID']
                 newitemid23=i['ProdID']
              if increas==24:
                 explanation34=str(increas) + ".  " +explanation
                 processpass24=processpas
                 PartID==i['ProdID']
                 newitemid24=i['ProdID']
              if increas==25:
                 explanation35=str(increas) + ".  " +explanation
                 processpass25=processpas
                 PartID==i['ProdID']
                 newitemid25=i['ProdID']
              if increas==26:
                 explanation36=str(increas) + ".  " +explanation
                 processpass26=processpas
                 PartID==i['ProdID']
                 newitemid26=i['ProdID']
              if increas==27:
                 explanation37=str(increas) + ".  " +explanation
                 processpass27=processpas
                 PartID==i['ProdID']
                 newitemid27=i['ProdID']
              if increas==28:
                 explanation38=str(increas) + ".  " +explanation
                 processpass28=processpas
                 PartID==i['ProdID']
                 newitemid28=i['ProdID']
              if increas==29:
                 explanation39=str(increas) + ".  " +explanation
                 processpass29=processpas
                 PartID==i['ProdID']
                 newitemid29=i['ProdID']
              if increas==30:
                 explanation40=str(increas) + ".  " +explanation
                 processpass30=processpas
                 PartID==i['ProdID']
                 newitemid30=i['ProdID']

              if increas==31:
                 explanation41=str(increas) + ".  " +explanation
                 processpass31=processpas
                 PartID==i['ProdID']
                 newitemid31=i['ProdID']
              if increas==32:
                 explanation42=str(increas) + ".  " +explanation
                 processpass32=processpas
                 PartID==i['ProdID']
                 newitemid32=i['ProdID']
              if increas==33:
                 explanation43=str(increas) + ".  " +explanation
                 processpass33=processpas
                 PartID==i['ProdID']
                 newitemid33=i['ProdID']
              if increas==34:
                 explanation44=str(increas) + ".  " +explanation
                 processpass34=processpas
                 PartID==i['ProdID']
                 newitemid34=i['ProdID']
              if increas==35:
                 explanation45=str(increas) + ".  " +explanation
                 processpass35=processpas
                 PartID==i['ProdID']
                 newitemid35=i['ProdID']
              if increas==36:
                 explanation46=str(increas) + ".  " +explanation
                 processpass36=processpas
                 PartID==i['ProdID']
                 newitemid36=i['ProdID']
              if increas==37:
                 explanation47=str(increas) + ".  " +explanation
                 processpass37=processpas
                 PartID==i['ProdID']
                 newitemid37=i['ProdID']
              if increas==38:
                 explanation48=str(increas) + ".  " +explanation
                 processpass38=processpas
                 PartID==i['ProdID']
                 newitemid38=i['ProdID']
              if increas==39:
                 explanation49=str(increas) + ".  " +explanation
                 processpass39=processpas
                 PartID==i['ProdID']
                 newitemid39=i['ProdID']
              if increas==40:
                 explanation50=str(increas) + ".  " +explanation
                 processpass40=processpas
                 PartID==i['ProdID']
                 newitemid40=i['ProdID']
              if increas==41:
                 explanation51=str(increas) + ".  " +explanation
                 processpass41=processpas
                 PartID==i['ProdID']
                 newitemid41=i['ProdID']
              if increas==42:
                 explanation52=str(increas) + ".  " +explanation
                 processpass42=processpas
                 PartID==i['ProdID']
                 newitemid42=i['ProdID']
              if increas==43:
                 explanation53=str(increas) + ".  " +explanation
                 processpass43=processpas
                 PartID==i['ProdID']
                 newitemid43=i['ProdID']
              if increas==44:
                 explanation54=str(increas) + ".  " +explanation
                 processpass44=processpas
                 PartID==i['ProdID']
                 newitemid44=i['ProdID']
              if increas==45:
                 explanation55=str(increas) + ".  " +explanation
                 processpass45=processpas
                 PartID==i['ProdID']
                 newitemid45=i['ProdID']
              if increas==46:
                 explanation56=str(increas) + ".  " +explanation
                 processpass46=processpas
                 PartID==i['ProdID']
                 newitemid46=i['ProdID']
              if increas==47:
                 explanation57=str(increas) + ".  " +explanation
                 processpass47=processpas
                 PartID==i['ProdID']
                 newitemid47=i['ProdID']
              if increas==48:
                 explanation58=str(increas) + ".  " +explanation
                 processpass48=processpas
                 PartID==i['ProdID']
                 newitemid48=i['ProdID']
              if increas==49:
                 explanation59=str(increas) + ".  " +explanation
                 processpass49=processpas
                 PartID==i['ProdID']
                 newitemid49=i['ProdID']
              if increas==50:
                 explanation60=str(increas) + ".  " +explanation
                 processpass50=processpas
                 PartID==i['ProdID']
                 newitemid50=i['ProdID']


              #~ print("PartID PartID PartID PartID PartID"+str(PartID))   
              #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                #~ f.write("%s" % (PartID))
                #~ f.close()
					  

              
              increas=int(increas)+1

  
             
      # Search data based on key and value using filter and list method
      #~ print(list(filter(lambda x:x["PROCESS_ID"]=="000692",data)))
      

      
      def second_win():
        
        global NetworkkText
        global increasetoolnext
        global CheckinoutStatusEmpTextt
        global startfromreasonenterflag
        global subtractkeyprs
        global onceenterflag2
        #~ global ProText
        roott = Tk()
        roott.title("Item Data")
        roott.geometry("400x400")

        Header = Label( roott, text="Web IOT",font = "Helvetica 21 bold",width=100, height=1, fg="white", bg="blue")

        toppadding = Label( roott, width=100, height=1)
        Networkk = Label( roott,font = "Helvetica 18 bold italic",width=100, height=1,fg="red", textvariable=NetworkkText)
        CheckinoutStatusEmpp = Label( roott,font = "Helvetica 18 bold italic",width=100, height=1, textvariable=CheckinoutStatusEmpTextt)
        ProcessM21 = Label(roott,text=explanation1,font=("arial", 12,"bold")).place(x=10,y=10)
        ProcessM22 = Label(roott,text=explanation2,font=("arial", 12,"bold")).place(x=10,y=35)
        ProcessM23 = Label(roott,text=explanation3,font=("arial", 12,"bold")).place(x=10,y=60)
        ProcessM24 = Label(roott,text=explanation4,font=("arial", 12,"bold")).place(x=10,y=85)
        ProcessM25 = Label(roott,text=explanation5,font=("arial", 12,"bold")).place(x=10,y=110)
        ProcessM26 = Label(roott,text=explanation6,font=("arial", 12,"bold")).place(x=10,y=135)
        ProcessM27 = Label(roott,text=explanation7,font=("arial", 12,"bold")).place(x=10,y=160)
        ProcessM28 = Label(roott,text=explanation8,font=("arial", 12,"bold")).place(x=10,y=185)
        ProcessM29 = Label(roott,text=explanation9,font=("arial", 12,"bold")).place(x=10,y=210)
        ProcessM30 = Label(roott,text=explanation10,font=("arial", 12,"bold")).place(x=10,y=235)
        #~ ProcessM31 = Label(roott,text=explanation11,font=("arial", 12,"bold")).place(x=10,y=260)
        #~ ProcessM32 = Label(roott,text=explanation12,font=("arial", 12,"bold")).place(x=10,y=285)
        #~ ProcessM33 = Label(roott,text=explanation13,font=("arial", 12,"bold")).place(x=10,y=310)
        #~ ProcessM34 = Label(roott,text=explanation14,font=("arial", 12,"bold")).place(x=10,y=335)
        #~ ProcessM35 = Label(roott,text=explanation15,font=("arial", 12,"bold")).place(x=10,y=360)
        #~ ProcessM51 = Label(roott,text=explanation16,font=("arial", 12,"bold")).place(x=10,y=385)
        #~ ProcessM52 = Label(roott,text=explanation17,font=("arial", 12,"bold")).place(x=10,y=410)
        #~ ProcessM53 = Label(roott,text=explanation18,font=("arial", 12,"bold")).place(x=10,y=435)
        #~ ProcessM54 = Label(roott,text=explanation19,font=("arial", 12,"bold")).place(x=10,y=460)
        #~ ProcessM55 = Label(roott,text=explanation20,font=("arial", 12,"bold")).place(x=10,y=485)
        #~ ProcessM56 = Label(roott,text=explanation21,font=("arial", 12,"bold")).place(x=200,y=520)
        
        ProcessMf5na3 = Label(roott,text="Please Select Item no.",font=("arial", 15,"bold"),fg="red").place(x=150,y=360)
        
        ProcessMf5na3 = Label(roott,text=explanation21,font=("arial", 15,"bold")).place(x=200,y=540)
        

        #~ Proc = Label( roott, font = "Helvetica 18 bold italic",width=100, height=1 ,textvariable=ProText,fg="red").place(x=180,y=580)

        def seletitem():
          global explanation21
          #~ explanation21="12"
          #~ print("explanation21 in selectitem" +str(explanation21))
          ProcessMf5na3 =Label(roott,text=explanation21,font=("arial", 15,"bold")).place(x=200,y=340)
        
        def seletool():
          global combinetoolchar
          global explanation21
          #~ explanation21="12"
          #~ print("explanation21 in combinetoolchar" +str(combinetoolchar))
          explanation21=combinetoolchar
          ProcessMf5na3 =Label(roott,text=explanation21,font=("arial", 15,"bold")).place(x=200,y=340)
        

        def clearlabelall():
            Header = Label( roott, text="Web IOT",font = "Helvetica 21 bold",width=100, height=1, fg="white", bg="blue")
            ProcessM21 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=10)
            ProcessM22 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=35)
            ProcessM23 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=60)
            ProcessM24 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=85)
            ProcessM25 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=110)
            ProcessM26 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=135)
            ProcessM27 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=160)
            ProcessM28 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=185)
            ProcessM29 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=210)
            ProcessM30 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=235)
            ProcessM31 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=260)
            ProcessM32 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=285)
            ProcessM33 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=310)
            ProcessM34 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=335)
            ProcessM35 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=360)
            ProcessM51 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=385)
            ProcessM52 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=410)
            ProcessM53 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=435)
            ProcessM54 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=460)
            ProcessM55 = Label(roott,text="                                                                                               ",font=("arial", 12,"bold")).place(x=10,y=485)
            

        def toolnewwin():
          global increasetoolnext
          global startfromreasonenterflag
          global subtractkeyprs
          print('here in the toolnewwin ')
          with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
            PartID=myfile.read()
            myfile.close()
          
          
          Itemnameadded=""
          Itemnveradded=""
          Itemprocadded=""
          print('thispartname in the PartID PartID ' +str(PartID))
          #~ with open('PartData.json') as myfile:
          with open('PartDataall.json') as myfile:
            position = myfile.read()

            if position!="":
              jsondata  = json.loads(position)
              for i in jsondata:
                if i['ProdID']==int(PartID):
                  Itemnameadded= i['ITEMNAME']
                  Itemnveradded= i['PROD_VER_NO']
                  Itemprocadded= i['PROCESS_ID']
                  
                  print('thispartname in the PartID ' +str(PartID))
                  print('thispartname in the Itemnameadded ' +str(Itemnameadded))
                  print('thispartname in the Itemnveradded ' +str(Itemnveradded))
                  print('thispartname in the Itemprocadded ' +str(Itemprocadded))

          increa=1
          with open('ToolData.json') as myfile:
            position = myfile.read()
            if position!="":
              jsondata  = json.loads(position)
              for i in jsondata:
                print('test ToolData')
                if i['ITEMNAME']==Itemnameadded and Itemnveradded== i['PROD_VER_NO'] and Itemprocadded==i['PROCESS_ID']:
                #~ if i['PROCESS_NAME']==procesfind2:
                  print('her after compairing item') 
                  toolprocesspass=i['ToolName']
                  #~ print("jsondata of process test  processtest"+str(toolprocesspass))
                  #~ print("jsondata of process test  processtest"+str(procesfind2))
                  blokitemwin=1
                  ToolID=i['ToolID']
                  with open('CheckInOut/Toolcheckinout.json','w') as f:
                    f.write("%s" % (ToolID))
                    f.close()
                  print('increasetoolnext is'+str(increasetoolnext))
                  #~ print('for loop is'+str(i))
                  
                  
                  print('increa' +str(increa))
                  if increasetoolnext==21 and increa < 21:
                    increa=increa+1
                    print('less than 20')
                    continue
                  
                    
                  #~ if increasetoolnext==11 or increasetoolnext==21 or increasetoolnext==31 or increasetoolnext==41 :
                  if increasetoolnext==11 or increasetoolnext==21 or increasetoolnext==31 or increasetoolnext==41 :
                    #~ test="0"+str(increasproces)+". " + test
                    toolprocesspass= str(increasetoolnext) + ". " + toolprocesspass
                    ProcessM21 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=10)
                    multitoolid1=ToolID
                    print("multitoolid1 multitoolid1 multitoolid1"+str(multitoolid1))
                  if increasetoolnext==12 or increasetoolnext==22 or increasetoolnext==32 or increasetoolnext==42:
                    toolprocesspass=str(increasetoolnext) + ". "+ toolprocesspass
                    ProcessM22 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=35)
                    multitoolid2=ToolID
                    print("multitoolid2 multitoolid2 multitoolid2"+str(multitoolid2))
                  if increasetoolnext==13 or increasetoolnext==23 or increasetoolnext==33  or increasetoolnext==43:
                    toolprocesspass=str(increasetoolnext) + ". "+ toolprocesspass
                    ProcessM23 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=60)
                    multitoolid3=ToolID
                  if increasetoolnext==14 or increasetoolnext==24  or increasetoolnext==34 or increasetoolnext==44:
                    toolprocesspass=str(increasetoolnext) + ". " + toolprocesspass
                    ProcessM24 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=85)
                    multitoolid4=ToolID
                  if increasetoolnext==15 or increasetoolnext==25  or increasetoolnext==35  or increasetoolnext==45:
                    toolprocesspass=str(increasetoolnext) + ". " + toolprocesspass
                    ProcessM25 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=110)  
                    multitoolid5=ToolID                                             
                  if increasetoolnext==16 or increasetoolnext==26 or increasetoolnext==36   or increasetoolnext==46:
                    toolprocesspass=str(increasetoolnext) + ". "+ toolprocesspass
                    ProcessM26 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=135)
                    multitoolid6=ToolID
                  if increasetoolnext==17 or increasetoolnext==27 or increasetoolnext==37  or increasetoolnext==47:
                    toolprocesspass=str(increasetoolnext) + ". " + toolprocesspass
                    ProcessM27 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=160)
                    multitoolid7=ToolID
                  if increasetoolnext==18 or increasetoolnext==28 or increasetoolnext==38 or increasetoolnext==48:
                    toolprocesspass=str(increasetoolnext) + ". " + toolprocesspass
                    ProcessM28 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=185)
                    multitoolid8=ToolID
                  if increasetoolnext==19 or increasetoolnext==29 or increasetoolnext==39  or increasetoolnext==49:
                    toolprocesspass=str(increasetoolnext) + ". "+ toolprocesspass
                    ProcessM29 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=210)
                    multitoolid9=ToolID
                  if increasetoolnext==20 or increasetoolnext==30 or increasetoolnext==40 or increasetoolnext==50:
                    toolprocesspass=str(increasetoolnext) + ". " + toolprocesspass
                    ProcessM30 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=235) 
                    multitoolid10=ToolID        
                  processtest=""          
                  ProcessM21 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=10)                  
                  #~ increasetoolnext = increasetoolnext+1 ;          
                  CheckinoutStatusText1.set("" +str(toolprocesspass))
                  #~ print(" Item  at last setting in text "+str(test))
                  CheckinoutStatusText.set(""+str(test))
                  with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
                    temppartid=myfile.read()
                    myfile.close()
              ##      print("temppartid "+str(temppartid))
                    if temppartid!="":
                      with open ('PartData.json', 'r') as myfile:
                        position=myfile.read()
                        myfile.close()
                        if position!="":
                          jsondata  = json.loads(position)             
                          for i in jsondata:
              ##              print("i['PartID'] "+str(i['PartID']))
                            if int(temppartid)==int(i['ProdID']):
                              PartName=i['ITEMNAME']
                              CheckinoutStatusText.set(str(PartName))
                              ProcessName=i['PROCESS_NAME']
                              ProdName=i['PROD_VER_NO']
                              ProcessName=ProcessName.encode("UTF-8")
                              #~ CheckinoutStatusText.set(str(PartName))
                              ProcessText.set(str(ProcessName)+" Ver:"+str(ProdName))



                  if increasetoolnext==20 or increasetoolnext==30 or increasetoolnext==40 or increasetoolnext==50:
                    break
                  increasetoolnext = increasetoolnext+1 ;          

        ##this is might not be useful selecttooldata
        def selecttooldata():
          global processpas    
          global explanation
          global test 
          global processtest 
          global increasetool
          global toolpassall
          global PartID
          global startfromreasonenterflag
          global subtractkeyprs
          global onceenterflag2
          #~ with open('ToolDatate.json') as jsondata:
            #~ data = json.load(jsondata)

          #~ with open('ToolData.json') as myfile:
          with open('ToolDatate.json') as myfile:
            position = myfile.read()
            if position!="":
              jsondata  = json.loads(position)
              for i in jsondata:
                #~ print("test test PROCESS_NAME"+str(test))
                #~ print("test test processtest"+str(processtest))
                if i['PROCESS_NAME']==processtest:
                #~ if i['ITEMNAME']==test:
                  processtest=i['ToolName']
                  #~ print("jsondata of process test"+str(processtest))
                  if increasetool==1:
                    #~ test="0"+str(increasproces)+". " + test
                    toolpassall="01. " + toolpassall
                    ProcessM21 = Label(roott,text=toolpassall,font=("arial", 12,"bold")).place(x=10,y=10)
                    increasetool = increasetool+1 ;          
                  if increasetool==2:
                    toolpassall="02. " + toolpassall
                    ProcessM22 = Label(roott,text=toolpassall,font=("arial", 12,"bold")).place(x=10,y=35)
                    increasetool = increasetool+1 ; 
                  if increasetool==3:
                    toolpassall="03. " + toolpassall
                    ProcessM23 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=60)
                    increasetool = increasetool+1 ; 
                  if increasetool==4:
                    toolpassall="04. " + toolpassall
                    ProcessM24 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=85)
                    increasetool = increasetool+1 ; 
                  if increasetool==5:
                    toolpassall="05. " + toolpassall
                    ProcessM25 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=110)                                                
                    increasetool = increasetool+1 ; 
                  if increasetool==6:
                    toolpassall="06. " + toolpassall
                    ProcessM26 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=135)
                    increasetool = increasetool+1 ; 
                  if increasetool==7:
                    toolpassall="07. " + toolpassall
                    ProcessM27 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=160)
                    increasetool = increasetool+1 ; 
                  if increasetool==8:
                    toolpassall="08. " + toolpassall
                    ProcessM28 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=185)
                    increasetool = increasetool+1 ; 
                  if increasetool==9:
                    toolpassall="09. " + toolpassall
                    ProcessM29 = Label(roott,text=toolpassall,font=("arial", 12,"bold")).place(x=10,y=210)
                    increasetool = increasetool+1 ; 
                  if increasetool==10:
                    toolpassall="10. " + toolpassall
                    ProcessM30 = Label(roott,text=toolpassall,font=("arial", 12,"bold")).place(x=10,y=235)                                                
                  
                  
                  ProcessMf5na3 = Label(roott,text="Please Select Tools no.          ",font=("arial", 15,"bold"),fg="red").place(x=150,y=360)
                  ProcessMf5na3 = Label(roott,text="                                ",font=("arial", 15,"bold")).place(x=150,y=540)
                                  
                  
                  increasetool = increasetool+1 ;          
        
        
        def selecttooolldaata():
          global onceenterflag2
          global ToolID
          global toolpassall
          global toolpass1
          global toolpass2
          global toolpass3
          global toolpass4
          global toolpass5
          global toolpass6
          global toolpass7
          global toolpass8
          global toolpass9
          global toolpass10
          global shubhamtest
          global toolprocesspass
          global increasetool
          global processtest
          global multitoolid1
          global multitoolid2
          global multitoolid3
          global multitoolid4
          global multitoolid5
          global multitoolid6
          global multitoolid7
          global multitoolid8
          global multitoolid9
          global multitoolid10 
          global updatedtoolid           
          global toolproces
          global procesfind2
          global PartID
          global prodver1
          global prodver2
          global prodver3
          global prodver4
          global prodver5
          global prodver6
          global prodver7
          global prodver8
          global processforid1
          global processforid2
          global processforid3
          global processforid4
          global processforid5
          global processforid6
          global processforid7
          global processforid8
          global processforid9
          global blokitemwin
          global rajlaxmi
          global WinCategorycheck
          global WinCategorycheckflag
          global startfromreasonenterflag
          global subtractkeyprs
          global increasetoolnext

          if toolproces=="01":
            toolpassall=processpass1
            #~ print("new valuw toolproces 01 toolpassall "+str(toolpassall))

          if toolproces=="02":
            toolpassall=processpass2
            #~ print("new valuw toolproces 02 "+str(toolpassall))
          if toolproces=="03":
            toolpassall=processpass3
            #~ print("new valuw toolproces 03 "+str(toolpassall))
          if toolproces=="04":
            toolpassall=processpass4
            #~ print("new valuw toolproces 04 "+str(toolpassall))
          if toolproces=="05":
            toolpassall=processpass5
            #~ print("new valuw toolproces 05 "+str(toolpassall))
          if toolproces=="06":
            toolpassall=processpass6
            #~ print("new valuw toolproces 06 "+str(toolpassall))
          if toolproces=="07":
            toolpassall=processpass7
            #~ print("new valuw toolproces 07 "+str(toolpassall))
          if toolproces=="08":
            toolpassall=processpass8
            #~ print("new valuw toolproces 08 "+str(toolpassall))
          if toolproces=="09":
            toolpassall=processpass9
            #~ print("new valuw toolproces 09 "+str(toolpassall))
          if toolproces=="10":
            toolpassall=processpass10
            #~ print("new valuw toolproces 10 "+str(toolpassall))
          
          #~ with open('ToolData.json') as jsondata:
            #~ data = json.load(jsondata)
          
          with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
            PartID=myfile.read()
            myfile.close()

          
          
          partnameadded=""
          partnveradded=""
          partprocadded=""
          print('thispartname in the PartID PartID ' +str(PartID))
          #~ with open('PartData.json') as myfile:
          with open('PartDataall.json') as myfile:
            position = myfile.read()

            if position!="":
              jsondata  = json.loads(position)
              for i in jsondata:
                if i['ProdID']==int(PartID):
                  partnameadded= i['ITEMNAME']
                  partnveradded= i['PROD_VER_NO']
                  partprocadded= i['PROCESS_ID']
                  
                  print('thispartname in the PartID ' +str(PartID))
                  print('thispartname in the partnameadded ' +str(partnameadded))
                  print('thispartname in the partnveradded ' +str(partnveradded))
                  print('thispartname in the partprocadded ' +str(partprocadded))




          with open('ToolData.json') as myfile:
            position = myfile.read()
            if position!="":
              jsondata  = json.loads(position)
              for i in jsondata:
                if i['ITEMNAME']==partnameadded:
                  print('here in the checking of itemname' +str(partnameadded))
                  #~ print('i value here is ' +str(i))
                  if i['PROD_VER_NO']==partnveradded:
                    print('here in the checking of part ver added' +str(partnveradded))
                    print('here file open of part pro added' +str(partprocadded))
                    print('here file temp open rt pro added' +str(i['PROCESS_ID']))

                    if i['PROCESS_ID']==partprocadded:
                      print('here in the checking of partprocadded' +str(partprocadded))

                #~ if i['ITEMNAME']==partnameadded and partnveradded== i['PROD_VER_NO'] and partprocadded==i['PROCESS_ID']:
                if i['ITEMNAME']==partnameadded and  i['PROD_VER_NO']==partnveradded and  i['PROCESS_ID']==partprocadded:
                #~ if i['PROCESS_NAME']==procesfind2:
                  print('here in the 1st loop of tool')
                  toolprocesspass=i['ToolName']
                  #~ print("jsondata of process test  processtest"+str(toolprocesspass))
                  #~ print("jsondata of process test  processtest"+str(procesfind2))
                  blokitemwin=1
                  ToolID=i['ToolID']
                  with open('CheckInOut/Toolcheckinout.json','w') as f:
                    f.write("%s" % (ToolID))
                    f.close()
                  
                  if increasetool==1:
                    #~ test="0"+str(increasproces)+". " + test
                    toolprocesspass="01. " + toolprocesspass
                    ProcessM21 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=10)
                    multitoolid1=ToolID
                    print("multitoolid1 multitoolid1 multitoolid1"+str(multitoolid1))
                  if increasetool==2:
                    toolprocesspass="02. " + toolprocesspass
                    ProcessM22 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=35)
                    multitoolid2=ToolID
                    print("multitoolid2 multitoolid2 multitoolid2"+str(multitoolid2))
                  if increasetool==3:
                    toolprocesspass="03. " + toolprocesspass
                    ProcessM23 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=60)
                    multitoolid3=ToolID
                  if increasetool==4:
                    toolprocesspass="04. " + toolprocesspass
                    ProcessM24 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=85)
                    multitoolid4=ToolID
                  if increasetool==5:
                    toolprocesspass="05. " + toolprocesspass
                    ProcessM25 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=110)  
                    multitoolid5=ToolID                                             
                  if increasetool==6:
                    toolprocesspass="06. " + toolprocesspass
                    ProcessM26 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=135)
                    multitoolid6=ToolID
                  if increasetool==7:
                    toolprocesspass="07. " + toolprocesspass
                    ProcessM27 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=160)
                    multitoolid7=ToolID
                  if increasetool==8:
                    toolprocesspass="08. " + toolprocesspass
                    ProcessM28 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=185)
                    multitoolid8=ToolID
                  if increasetool==9:
                    toolprocesspass="09. " + toolprocesspass
                    ProcessM29 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=210)
                    multitoolid9=ToolID
                  if increasetool==10:
                    toolprocesspass="10. " + toolprocesspass
                    ProcessM30 = Label(roott,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=235) 
                    multitoolid10=ToolID        
                  processtest=""          
                  ProcessM21 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=10)                  
                  increasetool = increasetool+1 ;          
                  CheckinoutStatusText1.set("" +str(toolprocesspass))
                  #~ print(" Item  at last setting in text "+str(test))
                  CheckinoutStatusText.set(""+str(test))
                  with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
                    temppartid=myfile.read()
                    myfile.close()
              ##      print("temppartid "+str(temppartid))
                    if temppartid!="":
                      with open ('PartData.json', 'r') as myfile:
                        position=myfile.read()
                        myfile.close()
                        if position!="":
                          jsondata  = json.loads(position)             
                          for i in jsondata:
              ##              print("i['PartID'] "+str(i['PartID']))
                            if int(temppartid)==int(i['ProdID']):
                              PartName=i['ITEMNAME']
                              CheckinoutStatusText.set(str(PartName))
                              ProcessName=i['PROCESS_NAME']
                              ProdName=i['PROD_VER_NO']
                              ProcessName=ProcessName.encode("UTF-8")
                              #~ CheckinoutStatusText.set(str(PartName))
                              ProcessText.set(str(ProcessName)+" Ver:"+str(ProdName))



        def edgeselection():
          global Itemnametool
          global Processnametool
          global Versnametool
          global onceenterflag2
          clearlabelall()
          WinToolheck=""
          WinProcesscheck=""
          WinTooledgeheck=""
          WinSerialcheck=""
          WinCategorycheck=""
          entertheser=0  
          toolchar=""      
          passtoolchar=""      
          destroywinflag=0

          with open('CheckInOut/Toolcheckinout.json') as myfile:
            datatool = myfile.read()
            print("data of edgeselection "+str(datatool))  
          
          with open('ToolData.json') as myfile:
              position = myfile.read()
              if position!="":
                jsondata  = json.loads(position)
                #~ print("jsondata " +str(jsondata))
                for i in jsondata:
                  #~ print("jsondata " +str(datatool))
                  if i['ToolID']==int(datatool):
                    WinToolheck=i['ToolName']   
                    WinTooledgeheck=i['Edges']   
                    WinSerialcheck=i['SerialNumber']
                    WinCategorycheck=i['CategoryType']
                    myfile.close()
                    print("Tool Name check " +str(WinToolheck))
                    print("Tool Edge check " +str(WinTooledgeheck))
                    print("Tool WinSerialcheck check " +str(WinSerialcheck))
                    print("Tool WinCategorycheck check " +str(WinCategorycheck))
                    #~ print("Tool ver check " +str(WinVercheck))
          
          Header = Label( roott, text="Web IOT",font = "Helvetica 21 bold",width=100, height=1, fg="white", bg="blue")
          toppadding = Label( roott, width=100, height=1)

          if WinCategorycheck=="O":
            ToolM21 = Label(roott,text="If Tool Changed Press 00 else Press 01 ",font=("arial", 12,"bold")).place(x=10,y=10)
            seletitem()
            with open('CheckInOut/ToolOtherFlag.json','w') as f:
              f.write("1")
              f.close()

            #~ print("Tool WinCategorycheck check " +str(WinCategorycheck))
            #~ with open('CheckInOut/ToolFlagOther.json','w') as f:
              #~ f.write("1")
              #~ f.close()
            
          if WinCategorycheck=="M":
            with open('CheckInOut/ToolFlag.json','w') as f:
              f.write("1")
              f.close()
            WinCategorycheckflag=1
            onceenterflag2=1
            print("Tool WinCategorycheck check " +str(WinCategorycheck))
            srltxt="Please Enter Serial No"
            
          if WinCategorycheck=="E":
            print("Tool WinCategorycheck check " +str(WinCategorycheck))
            with open('CheckInOut/ToolEdgeFlag.json','w') as f:
              f.write("1")
              f.close()
          
          if WinCategorycheck=="O":
            print("Tool WinCategorycheck check " +str(WinCategorycheck))
              
          if WinTooledgeheck==0 and WinCategorycheck=="M":
            print('hi serail no')
            WinCategorycheckflag=1
            onceenterflag2=1
            print('WinCategorycheckflag WinCategorycheckflag WinCategorycheckflag' +str(WinCategorycheckflag))
            srltxt="Serial No for: " + WinToolheck
            ToolM21 = Label(roott,text=srltxt,font=("arial", 12,"bold")).place(x=10,y=10)


          if WinTooledgeheck==1:
            print('hi WinTooledgeheck=1')
            ToolM21 = Label(roott,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)

          
          if WinTooledgeheck==2:
            ToolM21 = Label(roott,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
            ToolM22 = Label(roott,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
            

          if WinTooledgeheck==3:
            ToolM21 = Label(roott,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
            ToolM22 = Label(roott,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
            Tool23 =  Label(roott,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)

          if WinTooledgeheck==4:
            ToolM21 = Label(roott,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
            ToolM22 = Label(roott,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
            Tool23 =  Label(roott,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
            ToolM24 = Label(roott,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)


          if WinTooledgeheck==5:
            ToolM21 = Label(roott,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
            ToolM22 = Label(roott,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
            Tool23 =  Label(roott,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
            ToolM24 = Label(roott,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)
            ToolM25 = Label(roott,text="5. Edge 05",font=("arial", 12,"bold")).place(x=10,y=110)

          if WinTooledgeheck==6:
            ToolM21 = Label(roott,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
            ToolM22 = Label(roott,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
            Tool23 =  Label(roott,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
            ToolM24 = Label(roott,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)
            ToolM25 = Label(roott,text="5. Edge 05",font=("arial", 12,"bold")).place(x=10,y=110)
            ToolM26 = Label(roott,text="6. Edge 06",font=("arial", 12,"bold")).place(x=10,y=135)


          if WinTooledgeheck==7:
            ToolM21 = Label(roott,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
            ToolM22 = Label(roott,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
            Tool23 =  Label(roott,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
            ToolM24 = Label(roott,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)
            ToolM25 = Label(roott,text="5. Edge 05",font=("arial", 12,"bold")).place(x=10,y=110)
            ToolM26 = Label(roott,text="6. Edge 06",font=("arial", 12,"bold")).place(x=10,y=135)
            ToolM27 = Label(roott,text="7. Edge 07",font=("arial", 12,"bold")).place(x=10,y=160)
          

          if WinTooledgeheck==8:
            ToolM21 = Label(roott,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
            ToolM22 = Label(roott,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
            Tool23 =  Label(roott,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
            ToolM24 = Label(roott,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)
            ToolM25 = Label(roott,text="5. Edge 05",font=("arial", 12,"bold")).place(x=10,y=110)
            ToolM26 = Label(roott,text="6. Edge 06",font=("arial", 12,"bold")).place(x=10,y=135)
            ToolM27 = Label(roott,text="7. Edge 07",font=("arial", 12,"bold")).place(x=10,y=160)
            ToolM28 = Label(roott,text="8. Edge 08",font=("arial", 12,"bold")).place(x=10,y=185)
          
          


        def selectprocess():
          global onceenterflag2
          global forprocessc
          global explanation
          global test
          global increasproces
          global processtest
          global charpro
          global passcharpro
          global processforid1
          global processforid2
          global processforid3
          global processforid4
          global processforid5
          global processforid6
          global processforid7
          global processforid8
          global processforid9
          global blokitemwin
          global rajlaxmi
          global WinCategorycheck
          global WinCategorycheckflag
          global startfromreasonenterflag
          global subtractkeyprs
          global edge
    
          #~ with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
            #~ selectprodvername=myfile.read()
            #~ myfile.close()
    
          selectprodvernam=""
          print('selectprodver     nam')
          with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
            selectprodvername=myfile.read()
            myfile.close()
            if selectprodvername!="":
              with open ('Processname.json', 'r') as myfile:
                position=myfile.read()
                myfile.close()
                if position!="":
                  jsondata  = json.loads(position)             
                  for i in jsondata:
                    if int(selectprodvername)==int(i['ProdID']):
                      PartNameofcheck=i['ITEMNAME']
                      selectprodvernam=i['PROD_VER_NO']
                      print('selectprodvernam '+str(selectprodvernam))
                      ProcessName=i['PROCESS_NAME']
                      ProdName=i['PROD_VER_NO']
                      ProcessName=ProcessName.encode("UTF-8")
                      ProcessText.set(str(ProcessName)+" Ver:"+str(ProdName))
                      



          with open('Processname.json') as myfile:
            position = myfile.read()

            if position!="":
              jsondata  = json.loads(position)
              for i in jsondata:
                #~ print("toolpass1 ITEMNAME ITEMNAME ITEMNAME test"+str(test))
                #~ print(" ITEMNAME test"+str(i['ITEMNAME']))
                #~ print('version from previios passcharpro ' +str(passcharpro))
                
                
                if i['ITEMNAME']==test and selectprodvernam==i['PROD_VER_NO']:
                  processtest=i['PROCESS_NAME']
                  PartID=i['ProdID']
                  #~ print("jsondata of process test"+str(processtest))
                  #~ print("PartIckInOut/Partcheckin rtcheck artID PartID"+str(PartID))   
                  #~ print("PartIckInOut/Partcheckin rtcheck artID PartID processtest"+str(processtest))   
                  #~ print("PartIckInOut/Partcheckin rtcheck artID PartID test "+str(test))   
                  #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                    #~ f.write("%s" % (PartID))
                    #~ f.close()
                  if increasproces==1:
                    #~ test="0"+str(increasproces)+". " + test
                    toolpass1=processtest
                    shubhamtest=processtest
                    #~ print("item in the item selection PartprocessData " +str(toolpass1))
                    
                    processtest="01. " + processtest
                    ProcessM21 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=10)
                    processforid1=PartID
                    print('processforid1 '+str(processforid1))
                    print('processforid1 PartID '+str(PartID))
                  if increasproces==2:
                    toolpass2=processtest
                    processtest="02. " + processtest
                    ProcessM22 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=35)
                    processforid2=PartID
                  if increasproces==3:
                    toolpass3=processtest
                    processtest="03. " + processtest
                    ProcessM23 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=60)
                    processforid3=PartID
                  if increasproces==4:
                    toolpass4=processtest
                    processtest="04. " + processtest
                    ProcessM24 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=85)
                    processforid4=PartID
                  if increasproces==5:
                    toolpass5=processtest
                    processtest="05. " + processtest
                    ProcessM25 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=110)                                                
                    processforid5=PartID
                  if increasproces==6:
                    toolpass6=processtest
                    processtest="06. " + processtest
                    ProcessM26 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=135)
                    processforid6=PartID
                  if increasproces==7:
                    toolpass7=processtest
                    processtest="07. " + processtest
                    ProcessM27 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=160)
                    processforid7=PartID
                  if increasproces==8:
                    toolpass8=processtest
                    processtest="08. " + processtest
                    ProcessM28 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=185)
                    processforid8=PartID
                  if increasproces==9:
                    toolpass9=processtest
                    processtest="09. " + processtest
                    ProcessM29 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=210)
                    processforid9=PartID
                  if increasproces==10:
                    toolpass10=processtest
                    processtest="10. " + processtest
                    ProcessM30 = Label(roott,text=processtest,font=("arial", 12,"bold")).place(x=10,y=235)                                                
                  increasproces = increasproces+1 ;          
                    
        
        WinCategoryEdgeflag=""
        def sleepe(event):
          global onceenterflag2
          global NetworkkText
          global CheckinoutStatusEmpTextt
          global combinechar
          global WinCategorycheck
          global WinCategorycheckflag
          global combinetoolchar
          global combinetoolchart
          global forprocessc
          global test
          global increas
          global explanation21
          global toolflaglast
          global tolseleflag
          global lastlydestroy
          global prodverflag
          global toolproces
          global toolpass1
          global saveanddestroyflag
          global newitemid1
          global newitemid2
          global newitemid3
          global newitemid4
          global newitemid5
          global newitemid6
          global newitemid7
          global newitemid8
          global newitemid9
          global newitemid10
          global newitemid11
          global newitemid12
          global newitemid13
          global newitemid14
          global newitemid15
          global newitemid16
          global newitemid17
          global newitemid18
          global newitemid19
          global newitemid20
          global newitemid21
          global newitemid22
          global newitemid23
          global newitemid24
          global newitemid25
          global newitemid26
          global newitemid27
          global newitemid28
          global newitemid29
          global newitemid30
          global newitemid31
          global newitemid32
          global newitemid33
          global newitemid34
          global newitemid35
          global newitemid36
          global newitemid37
          global newitemid38
          global newitemid39
          global newitemid40
          global newitemid41
          global newitemid42
          global newitemid43
          global newitemid44
          global newitemid45
          global newitemid46
          global newitemid47
          global newitemid48
          global newitemid49
          global newitemid50
          global newitemidall
          global onceenterflag
          global onceenterflag2
          global multitoolid1
          global multitoolid2
          global multitoolid3
          global multitoolid4
          global multitoolid5
          global multitoolid6
          global multitoolid7
          global multitoolid8
          global multitoolid9
          global multitoolid10 
          global updatedtoolid 
          global ToolID 
          global PartID 
          global temptoolname 
          global procesfind
          global procesfind2
          global processfind1
          global processfind2
          global processfind3
          global processfind4
          global processfind5
          global processfind6
          global processfind7
          global processfind8
          global processfind9
          global processfind10
          global processfind11
          global stratprodver
          global charpro
          global passcharpro
          global seconfitemwin
          global nextval
          global prodver1
          global prodver2
          global prodver3
          global prodver4
          global prodver5
          global prodver6
          global prodver7
          global prodver8
          global processforid1
          global processforid2
          global processforid3
          global processforid4
          global processforid5
          global processforid6
          global processforid7
          global processforid8
          global processforid9
          global blokitemwin
          global rajlaxmi
          global WinCategorycheck
          global WinCategorycheckflag
          global WinCategoryEdgeflag
          global startfromreasonenterflag
          global subtractkeyprs
          global increasetoolnext
          global reasoncategory
          global SerialNumber
          global selectedge
          global edge

          print(event.keysym)
          print('startfromreasonenterflag sleepe'+str(startfromreasonenterflag))
          print('subtractkeyprs sleepe'+str(subtractkeyprs))
          if event.keysym=="KP_Subtract" :
            #~ NetworkkText.set("test123")
            print("in the inner keypad")
            #~ NetText.set("tesuings")
            saveanddestroyflag=0
            toolflaglast=0
            combinechar =""
            combinetoolchar=""
            combinetoolchart=""
            explanation21=""
            forprocessc=""
            subtractkeyprs=0 
            roott.destroy()

          elif event.keysym=="KP_Multiply":
            #~ seletitem()
            print("the inner keypad multi")


          #~ this is for tool master selection only
          print('startfromreasonenterflag   startfromreasonenterflag '+str(startfromreasonenterflag))
          print('subtractkeyprs   subtractkeyprs '+str(subtractkeyprs))
          if toolflaglast==1:
              print('keypad 1')
              if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
                  if len(combinetoolchar)<2:
                    combinetoolchar=combinetoolchar+event.char
                    print("combine tool char all "+combinetoolchar)
                    #~ print("charpro charpro " +str(processforid1)) 
                    seletool()
                    if combinetoolchar=='01':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        #~ print("charpro charpro " +str(combinetoolchar))  
                        #~ print("charpro charpro " +str(processforid1))  
                        f.write("%s" % (processforid1))
                        PartID=processforid1
                        f.close()

                    if combinetoolchar=='02':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        #~ print("charpro charpro " +str(combinetoolchar))  
                        #~ print("charpro charpro " +str(processforid2))  
                        PartID=processforid2
                        f.write("%s" % (processforid2))
                        f.close()

                    if combinetoolchar=='03':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        #~ print("charpro charpro " +str(processforid3))
                        PartID=processforid3  
                        f.write("%s" % (processforid3))
                        f.close()

                    if combinetoolchar=='04':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        #~ print("charpro processforid3 " +str(processforid4)) 
                        PartID=processforid4 
                        f.write("%s" % (processforid4))
                        f.close()

                    if combinetoolchar=='05':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        #~ print("charpro charpro " +str(processforid5))  
                        PartID=processforid5
                        f.write("%s" % (processforid5))
                        f.close()

                    
                    #~ print("toolpass1 after selectool data in" +str(toolpass1))
              
              def toolselctiondata():
                global tolseleflag
                global onceenterflag2
                global startfromreasonenterflag
                global subtractkeyprs
                Header = Label( roott, text="Web IOT",font = "Helvetica 21 bold",width=100, height=1, fg="white", bg="blue")
                ProcessM21 = Label(roott,text="1. Select All Tool",font=("arial", 12,"bold")).place(x=10,y=10)
                ProcessM22 = Label(roott,text="2. Select Indivual Tool",font=("arial", 12,"bold")).place(x=10,y=35)
                
              
              
              if event.keysym=="KP_Enter" and len(combinetoolchar)==2 :
                print("at the last of the tool combinetoolchar" +str(combinetoolchar))
                combinechar=""
                roott.title("TOOL DATA")
                roott.geometry("400x400")
                #~ print("toolpass1 before clear" +str(toolpass1))
                clearlabelall()
                #~ print("toolpass1 after clear" +str(toolpass1))

##here directly call all tool  "toolselctiondata" used for selection
                #~ toolselctiondata()
                
                #~ selecttooolldaata()
                ##Not required selecttooldata
                #~ selecttooldata()    


                #~ if tolseleflag==1:
                  #~ selecttooolldaata()
                 
                saveanddestroyflag=1
                print('startfromreasonenterflag '+str(startfromreasonenterflag))
                print('startfromreasonenterflag '+str(startfromreasonenterflag))
                print('subtractkeyprs '+str(subtractkeyprs))
                print('subtractkeyprs '+str(subtractkeyprs))
          
          
          if prodverflag==1:
              print('keypad 2')
              if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
                  print('hi charprocharpro')
                  if len(charpro)<2 :
                    charpro=charpro+event.char
                    print('charpro  prodverflag ' +str(charpro))
                    ProcessMf5na3 = Label(roott,text=charpro,font=("arial", 15,"bold")).place(x=200,y=340)
                    if charpro=='01':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        print("charpro charpro " +str(prodver1))  
                        f.write("%s" % (prodver1))
                        PartID=prodver1
                        f.close()
                       
                    if charpro=='02':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        print("charpro charpro " +str(prodver2))  
                        f.write("%s" % (prodver2))
                        PartID=prodver2
                        f.close()
                      
                    if charpro=='03':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        print("charpro charpro " +str(prodver3))  
                        f.write("%s" % (prodver3))
                        PartID=prodver3
                        f.close()
                      
                    if charpro=='04':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        print("charpro charpro " +str(prodver4))  
                        f.write("%s" % (prodver4))
                        PartID=prodver4
                        f.close()
                      
                    if charpro=='05':
                      with open('CheckInOut/Partcheckinout.json','w') as f:
                        print("charpro charpro " +str(prodver5))  
                        f.write("%s" % (prodver5))
                        PartID=prodver5
                        f.close()
                      
                      
                      
              if event.keysym=="BackSpace" :
                    charpro = charpro[:-1]
                    #~ ProcessMf5na3 = Label(roott,text=charpro,font=("arial", 15,"bold")).place(x=200,y=340)
                    ProcessMf5na3 = Label(roott,text="    ",font=("arial", 15,"bold")).place(x=200,y=340)
                    ProcessMf5na3 = Label(roott,text=charpro,font=("arial", 15,"bold")).place(x=200,y=340)

              if event.keysym=="KP_Enter" and len(charpro)==2:
                
                #~ print('hi charpro KP_Enter')
                prodverflag=0
                print('prodverflag prodverflag ' +str(prodverflag) )
          print('final rajlaxmi ' +str(subtractkeyprs))      
          if startfromreasonenterflag == 1 or subtractkeyprs==1:     
            #~ startfromreasonenterflag=0
            if saveanddestroyflag==1 or saveanddestroyflag==2 or saveanddestroyflag==3 or saveanddestroyflag==4 or saveanddestroyflag==5:
              ProcessMf5na3 = Label(roott,text="            ",font=("arial", 15,"bold")).place(x=200,y=540)
              print('subtractkeyprs 3' +str(subtractkeyprs))  
              if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
                  if len(combinetoolchart)<2:
                    combinetoolchart=combinetoolchart+event.char
                    print("combine tool char all "+combinetoolchart)
              
              #~ if event.keysym=="KP_Enter" and len(combinetoolchart)==2 and tolseleflag==0 and lastlydestroy==0 :
              
              if rajlaxmi==1:
                print('hi tool selection type')
                
                if combinetoolchart=="02" or 1==1:
                  rajlaxmi=0
                  combinetoolchart=""
                  tolseleflag=1
                  selecttooolldaata()

##here removing due to all tool selected not happening              
                if combinetoolchart=="01"  and 1==2:
                  print('in the all tool selction')
                  ToolID=10
                  combinetoolchart=""
                  tolseleflag=1
                  with open('CheckInOut/Toolcheckinout.json','w') as f:
                     f.write("%s" % (ToolID))
                  f.close()
                  CheckinoutStatusText1.set("All Tools Selected")
                  saveanddestroyflag=0
                  toolflaglast=0
                  blokitemwin=0
                  increasetoolnext=0
                  combinechar =""
                  combinetoolchar=""
                  combinetoolchart=""
                  explanation21=""
                  forprocessc=""
                  print('blokitemwin blokitemwin '+str(blokitemwin))
                  roott.destroy()
                  stratprodver=1
              
                    
              if event.keysym=="KP_Enter" and len(combinetoolchart)==2 and tolseleflag==1 and lastlydestroy==0 :
                #~ print("at the last of the tool")
                print('in the tool enter after selection type')
                
                
                if 1==2:  
                  if combinetoolchart=="01":
                    print("updatedtool1  1" +str(updatedtoolid))
                    updatedtoolid= multitoolid1
                    print("multitoolid 1" +str(multitoolid1))
                    print("updatedtooldgds 2 gdfbid 1" +str(updatedtoolid))
                  if combinetoolchart=="02":
                    updatedtoolid= multitoolid2 
                    print("multitoolid 2" +str(multitoolid2))
                    print("updatedtoolid 2" +str(updatedtoolid))
                  if combinetoolchart=="03":
                    updatedtoolid= multitoolid3 
                  if combinetoolchart=="04":
                    updatedtoolid= multitoolid4 
                  if combinetoolchart=="05":
                    updatedtoolid= multitoolid5
                  if combinetoolchart=="06":
                    updatedtoolid= multitoolid6
                  if combinetoolchart=="07":
                    updatedtoolid= multitoolid7 
                  if combinetoolchart=="08":
                    updatedtoolid= multitoolid8 
                  if combinetoolchart=="09":
                    updatedtoolid= multitoolid9
                  if combinetoolchart=="10":
                    updatedtoolid= multitoolid10


                  with open('ToolData.json') as myfile:
                    position = myfile.read()
                    if position!="":
                      jsondata  = json.loads(position)
                      for i in jsondata:
                        print(" updatedtoolid updatedtoolid" +str(updatedtoolid))
                        if i['ToolID']==int(updatedtoolid):
                          temptoolname=i['ToolName']
                          ToolID=i['ToolID']
                          #~ print(" temptoolname "+str(temptoolname))
                          CheckinoutStatusText1.set(""+str(temptoolname))
                          #~ print("updatedtoolid updatedtoolid "+str(updatedtoolid))   
                          with open('CheckInOut/Toolcheckinout.json','w') as f:
                            f.write("%s" % (updatedtoolid))
                            f.close()
                  
                tolseleflag=0
                Itemnameadded=""
                Itemnveradded=""
                Itemprocadded=""
                print('thispartname in the PartID PartID ' +str(PartID))
                #~ with open('PartData.json') as myfile:
                with open('PartDataall.json') as myfile:
                  position = myfile.read()

                  if position!="":
                    jsondata  = json.loads(position)
                    for i in jsondata:
                      if i['ProdID']==int(PartID):
                        Itemnameadded= i['ITEMNAME']
                        Itemnveradded= i['PROD_VER_NO']
                        Itemprocadded= i['PROCESS_ID']
                        
                        print(' in the PartID ' +str(PartID))
                        print(' in the Itemnameadded ' +str(Itemnameadded))
                        print(' in the Itemnveradded ' +str(Itemnveradded))
                        print(' in the Itemprocadded ' +str(Itemprocadded))

                
                with open('ToolData.json') as myfile:
                  position = myfile.read()
                  if position!="":
                    jsondata  = json.loads(position)
                    print('combinetoolchart here is the match combinetoolchart'+str(combinetoolchart))
                    
                    atoll=1
                    for i in jsondata:
                      if i['ITEMNAME']==Itemnameadded and Itemnveradded== i['PROD_VER_NO'] and Itemprocadded==i['PROCESS_ID']:
                        print('atolll '+str(atoll))
                        compareatool="0" +str(atoll)
                        print('compareatool '+str(compareatool))
                        atoll=atoll+1
                        if combinetoolchart==compareatool:
                          print('atoll here is the match thispartname'+str(atoll))
                          ToolID=i['ToolID']
                          temptoolname=i['ToolName']
                          with open('CheckInOut/Toolcheckinout.json','w') as f:
                            f.write("%s" % (ToolID))
                            print('ToolID here is the match ToolID'+str(ToolID))
                            f.close()
                            CheckinoutStatusText1.set(""+str(temptoolname))

                      #~ if i['PROCESS_NAME']==procesfind2:



                print('now calling the edgeselection method ')
                ToolID=updatedtoolid  
                saveanddestroyflag=0
                toolflaglast=0
                blokitemwin=0
                increasetoolnext=0
                combinechar =""
                combinetoolchar=""
                combinetoolchart=""
                explanation21=""
                forprocessc=""
                print('blokitemwin blokitemwin '+str(blokitemwin))
                lastlydestroy=1
                edgeselection()
                #~ roott.destroy()
                #~ stratprodver=1
                #~ print('hi tool data destru')
                

              if event.keysym=="KP_Enter" and len(combinetoolchart)==2 and tolseleflag==1 and lastlydestroy==1 :
                print('destry her all')


              if event.keysym=="BackSpace":
                ProcessMf5na3 = Label(roott,text="Please Select Tool no.          ",font=("arial", 15,"bold"),fg="red").place(x=150,y=560)
                combinetoolchart=combinetoolchart[:-1]
                ProcessMf5na3 = Label(roott,text=combinetoolchart,font=("arial", 15,"bold")).place(x=150,y=540)
                saveanddestroyflag=1

                #~ print("hi in the last tool backspaces ")
                
          if event.keysym=="KP_Enter" and int(WinCategorycheckflag) ==1:
            print ('herr is entered no')
            SerialNumber=combinechar
            combinechar=""
            lastlydestroy=0
            subtractkeyprs=0
            with open('CheckInOut/ToolFlag.json','w') as f:
              f.write("0")
              f.close()
            toolstartend()
            
            if saveanddestroyflag==5 :
              startfromreasonenterflag=0
              toolflaglast=0
              roott.destroy()
              stratprodver=1
            
            

          
          if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
              with open('CheckInOut/ToolFlag.json') as f:
                WinCategorycheckflag=f.read()
                f.close()
              
              print('keypad 4')
              print('WinCategorycheck '+str(WinCategorycheck))
              print('WinCategorycheckflag WinCategorycheckflag WinCategorycheckflag '+str(WinCategorycheckflag))
              print('onceenterflag2 '+str(onceenterflag2))
              print('WinCategorycheckflag '+str(WinCategorycheckflag))                
              if WinCategorycheckflag=="1":
                #~ print('hi WinCategorycheckflag 1')
                combinechar=combinechar+event.char
                print("combinechar all WinCategorycheckflag " +combinechar)
                explanation21=combinechar
                forprocessc=explanation21
                seletitem()


              if len(combinechar)<2 and int(WinCategorycheckflag) !=1:
                
                combinechar=combinechar+event.char
                print("combinechar all " +combinechar)
                explanation21=combinechar
                forprocessc=explanation21
                seletitem()
              
              if len(combinechar)==2 and onceenterflag==0:
                onceenterflag=1
                if combinechar=="01":
                  updateditemid= newitemid1
                  print("newitemid1" +str(newitemid1))
                if combinechar=="02":
                  updateditemid= newitemid2 
                  print("newitemid3 2" +str(newitemid2))
                if combinechar=="03":
                  updateditemid= newitemid3 
                  print("newitemid3 2" +str(newitemid3))                  
                if combinechar=="04":
                  updateditemid= newitemid4 
                  print("newitemid4 2" +str(newitemid4))                  
                  print("updateditemid 4 2" +str(updateditemid))                  
                if combinechar=="05":
                  updateditemid= newitemid5
                  print("newitemid5 2" +str(newitemid5))                  
                if combinechar=="06":
                  updateditemid= newitemid6
                  print("newitemid6 2" +str(newitemid6))                  
                if combinechar=="07":
                  updateditemid= newitemid7 
                  print("newitemid7 2" +str(newitemid7))                  
                if combinechar=="08":
                  updateditemid= newitemid8 
                  print("newitemid8 2" +str(newitemid8))                  
                if combinechar=="09":
                  updateditemid= newitemid9
                  print("newitemid9 2" +str(newitemid9))                  
                if combinechar=="10":
                  updateditemid= newitemid10
                  print("newitemid10 2" +str(newitemid10))
                if combinechar=="11":
                  updateditemid= newitemid11
                  print("newitemid11" +str(newitemid11))
                if combinechar=="12":
                  updateditemid= newitemid12 
                  print("newitemid12 2" +str(newitemid12))
                if combinechar=="13":
                  updateditemid= newitemid13 
                  print("newitemid13 2" +str(newitemid13))                  
                if combinechar=="14":
                  updateditemid= multitoolid14 
                  print("newitemid14 2" +str(newitemid14))                  
                if combinechar=="15":
                  updateditemid= multitoolid15
                  print("newitemid15 2" +str(newitemid15))                  
                if combinechar=="16":
                  updateditemid= multitoolid16
                  print("newitemid16 2" +str(newitemid16))                  
                if combinechar=="17":
                  updateditemid= multitoolid17 
                  print("newitemid18 2" +str(newitemid17))                  
                if combinechar=="18":
                  updateditemid= multitoolid18 
                  print("newitemid18 2" +str(newitemid18))                  
                if combinechar=="19":
                  updateditemid= multitoolid19
                  print("newitemid19 2" +str(newitemid19))                  
                if combinechar=="20":
                  updateditemid= multitoolid20
                  print("newitemid20 2" +str(newitemid20))                  
                if combinechar=="21":
                  updateditemid= multitoolid21
                  print("newitemid20 2" +str(newitemid21))                  
                if combinechar=="22":
                  updateditemid= multitoolid22
                  print("newitemid20 2" +str(newitemid22))                  
                if combinechar=="23":
                  updateditemid= multitoolid23
                  print("newitemid20 2" +str(newitemid23))                  
                if combinechar=="24":
                  updateditemid= multitoolid24
                  print("newitemid20 2" +str(newitemid24))                  
                if combinechar=="25":
                  updateditemid= multitoolid25
                  print("newitemid20 2" +str(newitemid25))                  
                if combinechar=="26":
                  updateditemid= multitoolid26
                  print("newitemid20 2" +str(newitemid26))                  
                if combinechar=="27":
                  updateditemid= multitoolid27
                  print("newitemid20 2" +str(newitemid27))                  
                if combinechar=="28":
                  updateditemid= multitoolid28
                  print("newitemid28 2" +str(newitemid28))                  
                if combinechar=="29":
                  updateditemid= multitoolid29
                  print("newitemid29 2" +str(newitemid29))                  
                if combinechar=="30":
                  updateditemid= multitoolid30
                  print("newitemid30 2" +str(newitemid30))                  
                if combinechar=="31":
                  updateditemid= multitoolid31
                  print("newitemid31 2" +str(newitemid31))                  
                if combinechar=="32":
                  updateditemid= multitoolid32
                  print("newitemid32 2" +str(newitemid32))                  
                if combinechar=="33":
                  updateditemid= multitoolid33
                  print("newitemid33 2" +str(newitemid33))                  
                if combinechar=="34":
                  updateditemid= multitoolid34
                  print("newitemid34 2" +str(newitemid34))                  
                if combinechar=="35":
                  updateditemid= multitoolid35
                  print("newitemid35 2" +str(newitemid35))                  
                if combinechar=="36":
                  updateditemid= multitoolid36
                  print("newitemid36 2" +str(newitemid36))                  
                if combinechar=="37":
                  updateditemid= multitoolid37
                  print("newitemid37 2" +str(newitemid37))                  
                if combinechar=="38":
                  updateditemid= multitoolid38
                  print("newitemid38 2" +str(newitemid38))                  
                if combinechar=="39":
                  updateditemid= multitoolid39
                  print("newitemid39 2" +str(newitemid39))                  
                if combinechar=="40":
                  updateditemid= multitoolid40
                  print("newitemid40 2" +str(newitemid40))                  
                if combinechar=="41":
                  updateditemid= multitoolid41
                  print("newitemid41 2" +str(newitemid41))                  
                if combinechar=="42":
                  updateditemid= multitoolid42
                  print("newitemid42 2" +str(newitemid42))                  
                if combinechar=="43":
                  updateditemid= multitoolid43
                  print("newitemid43 2" +str(newitemid43))                  
                if combinechar=="44":
                  updateditemid= multitoolid44
                  print("newitemid44 " +str(newitemid44))                  
                if combinechar=="45":
                  updateditemid= multitoolid45
                  print("newitemid45 2" +str(newitemid45))                  
                if combinechar=="46":
                  updateditemid= multitoolid46
                  print("newitemid46 2" +str(newitemid46))                  
                if combinechar=="47":
                  updateditemid= multitoolid47
                  print("newitemid47 2" +str(newitemid47))                  
                if combinechar=="48":
                  updateditemid= multitoolid48
                  print("newitemid48 2" +str(newitemid48))                  
                if combinechar=="49":
                  updateditemid= multitoolid49
                  print("newitemid49 2" +str(newitemid49))                  
                if combinechar=="50":
                  updateditemid= multitoolid50
                  print("newitemid50 2" +str(newitemid50))                  

                
                with open('PartData.json') as myfile:
                  position = myfile.read()
                  #~ print('combinechar here  PartData '+str(combinechar))

                  if position!="":
                    jsondata  = json.loads(position)
                    for i in jsondata:
                      print('combinechar here  PartData '+str(i['Indexval']))
                      if i['Indexval']==int(combinechar):
                        print('hib ')
                        updateditemid=i['ProdID']
                        
                print('combinechar here  PartData combinechar'+str(combinechar)) 
                print('combinechar here  PartData combinechar23'+str(i['Indexval']))       
                PartID=updateditemid
                with open('CheckInOut/Partcheckinout.json','w') as f:
                  print("updateditemid updateditemid " +str(updateditemid))  
                  f.write("%s" % (updateditemid))
                  PartID=updateditemid
                  f.close()
                
              if lastlydestroy==1 and int(WinCategorycheckflag) !=1 :
                if  combinechar=="00" or combinechar=="01" or combinechar=="02" or combinechar=="03" or combinechar=="04" or combinechar=="05" or combinechar=="06" or combinechar=="07" or combinechar=="09" :
                  with open('CheckInOut/ToolOtherFlag.json') as f:
                    WinCategoryotherflag=f.read()
                    f.close()
                  if int(WinCategoryotherflag)==1 and combinechar=="01":
                    print('the code by other type of part')  
                  if combinechar=="00":
                    selectedge=0

                  if combinechar=="01":
                    edge=1  
                    selectedge=1
                  if combinechar=="02":
                    selectedge=2
                  if combinechar=="03":
                    selectedge=3
                  if combinechar=="04":
                    selectedge=4
                  if combinechar=="05":
                    selectedge=5
                  if combinechar=="06":
                    selectedge=6
                  if combinechar=="07":
                    selectedge=7
                  if combinechar=="08":
                    selectedge=8
                  
                  combinechar=""
                  print('hi there lastlydestroy lastlydestroy')
                  lastlydestroy=0
                  startfromreasonenterflag=0
                  subtractkeyprs=0
                  toolstartend()
                  roott.destroy()
                  stratprodver=1
                

              if lastlydestroy==2 :
                if  combinechar=="01" or combinechar=="02" or combinechar=="03" or combinechar=="04" or combinechar=="05" or combinechar=="06" or combinechar=="07" or combinechar=="09":
                  combinechar=""
                  print('hi there lastlydestroy lastlydestroy')
                  lastlydestroy=0
                  startfromreasonenterflag=0
                  subtractkeyprs=0
                  toolstartend()
                  roott.destroy()
                  stratprodver=1

          
          #~ singlever=0      
          if event.keysym=="KP_Enter" and len(combinechar)==2 and toolflaglast==0:
            toolproces=combinechar
            startprocess=0
            print('kp from above prodverwin')
            ## this is for prod ver
            def prodverwin():
              global onceenterflag2
              global updateditemid
              global test
              global PartID
              global combinechar
              global charpro
              global passcharpro
              global prodverflag
              global singlever
              global prodver1
              global prodver2
              global prodver3
              global prodver4
              global prodver5
              global prodver6
              global prodver7
              global prodver8
              global processforid1
              global processforid2
              global processforid3
              global processforid4
              global processforid5
              global processforid6
              global processforid7
              global processforid8
              global processforid9
              global blokitemwin
              global startfromreasonenterflag
              global subtractkeyprs

              print('hi singlever' +str(singlever))
              
              thispartname=0
              roott.title("Version Data")
              roott.geometry("500x600")
              clearlabelall()       
                     
              with open('Prodversion.json') as myfile:
                position = myfile.read()

                if position!="":
                  jsondata  = json.loads(position)
                  for i in jsondata:
                    if i['ProdID']==PartID:
                      thispartname= i['ITEMNAME']
                      #~ print('thispartname ' +str(thispartname))

              
              with open('Prodversion.json') as myfile:
                position = myfile.read()
                increasetool=1
                if position!="":
                  jsondata  = json.loads(position)
                  for i in jsondata:
                    #~ print('test the version data' +str(jsondata))
                    if i['PROD_VER_NO']=='A' or i['PROD_VER_NO']=='B' or i['PROD_VER_NO']=='C' or i['PROD_VER_NO']=='D' or i['PROD_VER_NO']=='E' or i['PROD_VER_NO']=='F' or i['PROD_VER_NO']=='G' or i['PROD_VER_NO']=='H' or i['PROD_VER_NO']=='I' or i['PROD_VER_NO']=='J' or i['PROD_VER_NO']=='K':
                      #~ print('test the version data' +str(jsondata))
                      tempProdver=i['PROD_VER_NO']
                      tempitem=i['ITEMNAME']
                      thisversionID=i['ProdID']
                      
                      #~ print('test the version data ' +str(tempProdver))
                      #~ print('test the version tempitem ' +str(tempitem))
                      #~ print('test the version updateditemid ' +str(updateditemid))
                      if tempitem==thispartname:
                        print('thisversion ID ' +str(thisversionID))
                        #~ print('hi comapre' +str(tempitem))
                        #~ print('test the version data ' +str(tempProdver))                        
                        #~ print('hi version data')
                        
                        if increasetool==1:
                          tempProdver="01. " + tempProdver
                          ProcessM21 = Label(roott,text=tempProdver,font=("arial", 12,"bold")).place(x=10,y=10)
                          prodverflag=0       
                          prodver1=i['ProdID']
                          #~ print('prodver1 '+str(prodver1))
                        if increasetool==2:
                          tempProdver="02. " + tempProdver
                          #~ print('hi 2nd version')
                          prodverflag=1
                          ProcessM22 = Label(roott,text=tempProdver,font=("arial", 12,"bold")).place(x=10,y=35)
                          prodver2=i['ProdID']
                          #~ print('prodver2 '+str(prodver2))
                        if increasetool==3:
                          tempProdver="03. " + tempProdver
                          ProcessM23 = Label(roott,text=tempProdver,font=("arial", 12,"bold")).place(x=10,y=60)
                          prodver3=i['ProdID']
                          print('prodver3 '+str(prodver3))
                        if increasetool==4:
                          tempProdver="04. " + tempProdver
                          ProcessM24 = Label(roott,text=tempProdver,font=("arial", 12,"bold")).place(x=10,y=85)
                          #~ print('prodver4 '+str(prodver4))
                        if increasetool==5:
                          tempProdver="05. " + tempProdver
                          ProcessM25 = Label(roott,text=tempProdver,font=("arial", 12,"bold")).place(x=10,y=110)
                          #~ print('prodver5 '+str(prodver5))

                        increasetool = increasetool+1 ; 

                        
                    
              ProcessMf5na3 = Label(roott,text="Please Select Version no.",font=("arial", 15,"bold"),fg="red").place(x=150,y=360)
              #~ prodverflag=1
              print('prodverflag is ' +str(prodverflag))
              print('singlever is ' +str(singlever))
              if singlever==10:
                prodverflag=0
                singlever=1
              print('prodverflag is now' +str(prodverflag))
              print('singlever is now' +str(singlever))
              #~ ProcessMf5na3 = Label(roott,text="            ",font=("arial", 15,"bold")).place(x=200,y=540)
              #~ print("test test test test procesfind2 "+str(procesfind2))
              #~ CheckinoutStatusText.set(""+str(test))
              #~ roott.bind('<Key>', sleepeprod)
              
            def sleepeprod(event):
              global onceenterflag2
              global charpro
              global startprocess
              if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
                  print('hi charprocharpro')
                  if len(charpro)<2 :
                    charpro=charpro+event.char
                    print('charpro  ' +str(charpro))
                    ProcessMf5na3 = Label(roott,text=charpro,font=("arial", 15,"bold")).place(x=200,y=340)
              
              if event.keysym=="BackSpace" :
                    charpro = charpro[:-1]
                    #~ ProcessMf5na3 = Label(roott,text=charpro,font=("arial", 15,"bold")).place(x=200,y=340)
                    ProcessMf5na3 = Label(roott,text="    ",font=("arial", 15,"bold")).place(x=200,y=340)
                    ProcessMf5na3 = Label(roott,text=charpro,font=("arial", 15,"bold")).place(x=200,y=340)

              if event.keysym=="KP_Enter" and len(charpro)==2:
                #~ print('hi charpro KP_Enter')
                startprocess=1
                print('startprocess value' +str(startprocess) )
                
                #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                  #~ f.write("%s" % (updateditemid))
                  #~ f.close()
                roott.unbind('<Key>')
         
                    
                    
            prodverwin()
            
            print('prodverflag ' +str(prodverflag) )
            
            if prodverflag==1:
                print('charpro is' +str(charpro))
                if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
                    print('hi charprocharpro')
                    if len(charpro)<2 :
                      charpro=charpro+event.char
                      print('charpro  prodverflag' +str(charpro))
                      ProcessMf5na3 = Label(roott,text=charpro,font=("arial", 15,"bold")).place(x=200,y=340)
                
                if event.keysym=="BackSpace" :
                      charpro = charpro[:-1]
                      #~ ProcessMf5na3 = Label(roott,text=charpro,font=("arial", 15,"bold")).place(x=200,y=340)
                      ProcessMf5na3 = Label(roott,text="    ",font=("arial", 15,"bold")).place(x=200,y=340)
                      ProcessMf5na3 = Label(roott,text=charpro,font=("arial", 15,"bold")).place(x=200,y=340)

                if event.keysym=="KP_Enter" and len(charpro)==2:
                  print('charpro is enter'  +str(charpro))
                  passcharpro=charpro
                  charpro=""
                  #~ print('hi charpro KP_Enter')
                  prodverflag=0
                  print('prodverflag prodverflag ' +str(prodverflag) )
                  
            
            print('prodverflag prodverflagabove check ' +str(prodverflag) )
            if 1==1 and prodverflag==0:
              #~ prodverflag=1
              print('hkds')
              startprocess=0
              roott.title("Process Data")
              roott.geometry("500x600")
              clearlabelall()
              toolflaglast=1
              #~ forprocessc="processpass"+str(forprocessc)
              #~ print("forprocessc inthe two"+str(forprocessc) )
              if forprocessc=="01":
                test=processpass1
                procesfind2=processfind1
                print("new valuw forprocessc 01 "+str(test))
              if forprocessc=="02":
                test=processpass2
                procesfind2=processfind2
                print("new valuw forprocessc 02 "+str(test))
              if forprocessc=="03":
                test=processpass3
                procesfind2=processfind3
                print("new valuw forprocessc 03 "+str(test))
              if forprocessc=="04":
                test=processpass4
                procesfind2=processfind4
                print("new valuw forprocessc 04 "+str(test))
                                                  
              if forprocessc=="05":
                test=processpass5
                procesfind2=processfind5
                #~ print("new valuw forprocessc 05 "+str(test))
              if forprocessc=="06":
                test=processpass6
                procesfind2=processfind6
                #~ print("new valuw forprocessc 06 "+str(test))
              if forprocessc=="07":
                test=processpass7
                procesfind2=processfind7
                #~ print("new valuw forprocessc 07 "+str(test))
              if forprocessc=="08":
                test=processpass8
                procesfind2=processfind8
                #~ print("new valuw forprocessc 08 "+str(test))
              if forprocessc=="09":
                test=processpass9
                procesfind2=processfind9
                #~ print("new valuw forprocessc 09 "+str(test))
              if forprocessc=="10":
                test=processpass10
                procesfind2=processfind10
                #~ print("new valuw forprocessc 10 "+str(test))
              if forprocessc=="11":
                test=processpass11
                procesfind2=processfind11
                #~ print("new valuw forprocessc 11 "+str(test))

              if forprocessc=="12":
                test=processpass12
                #~ print("new valuw forprocessc 12 "+str(test))
              if forprocessc=="13":
                test=processpass13
                #~ print("new valuw forprocessc 13 "+str(test))

              if forprocessc=="14":
                test=processpass14
                #~ print("new valuw forprocessc 14 "+str(test))
              if forprocessc=="15":
                test=processpass15
                #~ print("new valuw forprocessc 15 "+str(test))

              if forprocessc=="16":
                test=processpass16
                #~ print("new valuw forprocessc 16 "+str(test))
              if forprocessc=="17":
                test=processpass17
                #~ print("new valuw forprocessc 17 "+str(test))
                                                              
              if forprocessc=="18":
                test=processpass18
                #~ print("new valuw forprocessc 18 "+str(test))
              if forprocessc=="19":
                test=processpass19
                #~ print("new valuw forprocessc 19 "+str(test))
              if forprocessc=="20":
                test=processpass20
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="21":
                test=processpass21
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="22":
                test=processpass22
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="23":
                test=processpass23
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="24":
                test=processpass24
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="25":
                test=processpass25
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="26":
                test=processpass26
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="27":
                test=processpass27
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="28":
                test=processpass28
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="29":
                test=processpass29
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="30":
                test=processpass30
                #~ print("new valuw forprocessc 20 "+str(test))
              if forprocessc=="31":
                test=processpass31
              if forprocessc=="32":
                test=processpass32
              if forprocessc=="33":
                test=processpass33
              if forprocessc=="34":
                test=processpass34
              if forprocessc=="35":
                test=processpass35
              if forprocessc=="36":
                test=processpass36
              if forprocessc=="37":
                test=processpass37
              if forprocessc=="38":
                test=processpass38
              if forprocessc=="39":
                test=processpass39
              if forprocessc=="40":
                test=processpass40
              if forprocessc=="41":
                test=processpass41
              if forprocessc=="42":
                test=processpass42
              if forprocessc=="43":
                test=processpass43
              if forprocessc=="44":
                test=processpass44
              if forprocessc=="45":
                test=processpass45
              if forprocessc=="46":
                test=processpass46
              if forprocessc=="47":
                test=processpass47
              if forprocessc=="48":
                test=processpass48
              if forprocessc=="49":
                test=processpass49
              if forprocessc=="50":
                test=processpass50




              
              ProcessMf5na3 = Label(roott,text="Please Select Process no.",font=("arial", 15,"bold"),fg="red").place(x=150,y=360)
              ProcessMf5na3 = Label(roott,text="            ",font=("arial", 15,"bold")).place(x=200,y=540)
              forprocessc="explanation" +str(forprocessc)
              #~ print("test test test test procesfind2 "+str(procesfind2))
              #~ print("test test test test processpass11 "+str(processpass11))
              #~ print("testesttesttest "+str(test))
              #~ print("here second plus window "+str(test))
              print("here charpro plus charpro "+str(charpro))
              CheckinoutStatusText.set(""+str(test))
              parID=0
              with open('PartData.json') as myfile:
                  position = myfile.read()
                  if position!="":
                    jsondata  = json.loads(position)
                    #~ print("jsondata " +str(jsondata))
                    for i in jsondata:
                      #~ print("jsondata " +str(datatool))
                      if i['ITEMNAME']==test:
                        parID=i['ProdID']

              
              
              #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                #~ f.write("%s" % (parID))
                #~ print('hi parID NOT PARTID' +str(parID))
                #~ f.close()
              #~ SelectPartCheckInOut()
              #~ with open('CheckInOut/Partcheckinout.json','r') as f:
                #~ f.write("%s" % (parID))


              
              roott.bind('<Key>', sleepe)  
              selectprocess()            


          print('seconfitemwin' +str(seconfitemwin))
          def  secoditemwin():
            global seconfitemwin
            global onceenterflag2
            global nextval
            global startfromreasonenterflag
            global subtractkeyprs
            
            with open('PartData.json') as myfile:
              position = myfile.read()
              if position!="":
                jsondata  = json.loads(position)
                lessnext=nextval+10
                print('lessnext '+str(lessnext))
                print('nextval '+str(nextval))
                for i in jsondata:
                  if i['Indexval']> nextval and i['Indexval'] <= lessnext:
                    roott.title("Item Data")
                    roott.geometry("400x400")
                    combinindexname=""
                    if i['Indexval']==11:
                      combinindexname=  "11. " + i['ITEMNAME']
                      ProcessM21 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=10)
        
                    if i['Indexval']==12:
                      combinindexname=  "12. " + i['ITEMNAME']
                      ProcessM22 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=35)
        
                      
                    if i['Indexval']==13:
                      combinindexname=  "13. " + i['ITEMNAME']
                      ProcessM23 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=60)
        
                      
                    if i['Indexval']==14:
                      combinindexname=  "14. " + i['ITEMNAME']
                      ProcessM24 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=85)
        
                      
                    if i['Indexval']==15:
                      combinindexname=  "15. " + i['ITEMNAME']
                      ProcessM25 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=110)
                      
                    if i['Indexval']==16:
                      combinindexname=  "16. " + i['ITEMNAME']
                      ProcessM26 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=135)
        
                      
                    if i['Indexval']==17:
                      combinindexname=  "17. " + i['ITEMNAME']
                      ProcessM27 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=160)
        
                      
                    if i['Indexval']==18:
                      combinindexname=  "18. " + i['ITEMNAME']
                      ProcessM28 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=185)
        
                      
                    if i['Indexval']==19:
                      combinindexname=  "19. " + i['ITEMNAME']
                      ProcessM29 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=210)
        
                    if i['Indexval']==20:
                      combinindexname=  "20. " + i['ITEMNAME']
                      ProcessM30 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=235)

                    if i['Indexval']==21:
                      combinindexname=  "21. " + i['ITEMNAME']
                      ProcessM21 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=10)

                    if i['Indexval']==22:
                      combinindexname=  "22. " + i['ITEMNAME']
                      ProcessM22 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=35)
        
                      
                    if i['Indexval']==23:
                      combinindexname=  "23. " + i['ITEMNAME']
                      ProcessM23 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=60)
        
                      
                    if i['Indexval']==24:
                      combinindexname=  "24. " + i['ITEMNAME']
                      ProcessM24 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=85)
        
                      
                    if i['Indexval']==25:
                      combinindexname=  "25. " + i['ITEMNAME']
                      ProcessM25 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=110)
                      
                    if i['Indexval']==26:
                      combinindexname=  "26. " + i['ITEMNAME']
                      ProcessM26 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=135)
        
                      
                    if i['Indexval']==27:
                      combinindexname=  "27. " + i['ITEMNAME']
                      ProcessM27 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=160)
        
                      
                    if i['Indexval']==28:
                      combinindexname=  "28. " + i['ITEMNAME']
                      ProcessM28 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=185)
        
                      
                    if i['Indexval']==29:
                      combinindexname=  "29. " + i['ITEMNAME']
                      ProcessM29 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=210)
        
                    if i['Indexval']==30:
                      combinindexname=  "30. " + i['ITEMNAME']
                      ProcessM30 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=235)

                    if i['Indexval']==31:
                      combinindexname=  "31. " + i['ITEMNAME']
                      ProcessM21 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=10)

                    if i['Indexval']==32:
                      combinindexname=  "32. " + i['ITEMNAME']
                      ProcessM22 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=35)
        
                      
                    if i['Indexval']==33:
                      combinindexname=  "33. " + i['ITEMNAME']
                      ProcessM23 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=60)
        
                      
                    if i['Indexval']==34:
                      combinindexname=  "34. " + i['ITEMNAME']
                      ProcessM24 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=85)
        
                      
                    if i['Indexval']==35:
                      combinindexname=  "35. " + i['ITEMNAME']
                      ProcessM25 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=110)
                      
                    if i['Indexval']==36:
                      combinindexname=  "36. " + i['ITEMNAME']
                      ProcessM26 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=135)
        
                      
                    if i['Indexval']==37:
                      combinindexname=  "37. " + i['ITEMNAME']
                      ProcessM27 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=160)
        
                      
                    if i['Indexval']==38:
                      combinindexname=  "38. " + i['ITEMNAME']
                      ProcessM28 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=185)
        
                      
                    if i['Indexval']==39:
                      combinindexname=  "39. " + i['ITEMNAME']
                      ProcessM29 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=210)
        
                    if i['Indexval']==40:
                      combinindexname=  "40. " + i['ITEMNAME']
                      ProcessM30 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=235)


                    if i['Indexval']==41:
                      combinindexname=  "41. " + i['ITEMNAME']
                      ProcessM21 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=10)

                    if i['Indexval']==42:
                      combinindexname=  "42. " + i['ITEMNAME']
                      ProcessM22 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=35)
        
                      
                    if i['Indexval']==43:
                      combinindexname=  "43. " + i['ITEMNAME']
                      ProcessM23 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=60)
        
                      
                    if i['Indexval']==44:
                      combinindexname=  "44. " + i['ITEMNAME']
                      ProcessM24 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=85)
        
                      
                    if i['Indexval']==45:
                      combinindexname=  "45. " + i['ITEMNAME']
                      ProcessM25 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=110)
                      
                    if i['Indexval']==46:
                      combinindexname=  "46. " + i['ITEMNAME']
                      ProcessM26 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=135)
        
                      
                    if i['Indexval']==47:
                      combinindexname=  "47. " + i['ITEMNAME']
                      ProcessM27 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=160)
        
                      
                    if i['Indexval']==48:
                      combinindexname=  "48. " + i['ITEMNAME']
                      ProcessM28 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=185)
        
                      
                    if i['Indexval']==49:
                      combinindexname=  "49. " + i['ITEMNAME']
                      ProcessM29 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=210)
        
                    if i['Indexval']==50:
                      combinindexname=  "50. " + i['ITEMNAME']
                      ProcessM30 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=235)


                    if i['Indexval']==51:
                      combinindexname=  "51. " + i['ITEMNAME']
                      ProcessM21 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=10)

                    if i['Indexval']==52:
                      combinindexname=  "52. " + i['ITEMNAME']
                      ProcessM22 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=35)
        
                      
                    if i['Indexval']==53:
                      combinindexname=  "53. " + i['ITEMNAME']
                      ProcessM23 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=60)
        
                      
                    if i['Indexval']==54:
                      combinindexname=  "54. " + i['ITEMNAME']
                      ProcessM24 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=85)
        
                      
                    if i['Indexval']==55:
                      combinindexname=  "55. " + i['ITEMNAME']
                      ProcessM25 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=110)
                      
                    if i['Indexval']==56:
                      combinindexname=  "56. " + i['ITEMNAME']
                      ProcessM26 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=135)
        
                      
                    if i['Indexval']==57:
                      combinindexname=  "57. " + i['ITEMNAME']
                      ProcessM27 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=160)
        
                      
                    if i['Indexval']==58:
                      combinindexname=  "58. " + i['ITEMNAME']
                      ProcessM28 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=185)
        
                      
                    if i['Indexval']==59:
                      combinindexname=  "59. " + i['ITEMNAME']
                      ProcessM29 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=210)
        
                    if i['Indexval']==60:
                      combinindexname=  "60. " + i['ITEMNAME']
                      ProcessM30 = Label(roott,text=combinindexname,font=("arial", 12,"bold")).place(x=10,y=235)


                    #~ print('here is th Item name' +str(i['Indexval']))
                    #~ print('here is th Item name' +str(i['ITEMNAME']))

           
          if event.keysym=="KP_Add" and blokitemwin==0:
            print('here in the nextval') 
            nextval=nextval+10
            clearlabelall()
            secoditemwin()
            #~ seconfitemwin=1
            #~ print('seconfitemwin' +str(seconfitemwin))            

          if event.keysym=="KP_Add" and blokitemwin==1:
            #~ nextval=nextval+10
            print('here in the blockwin ' +str(blokitemwin))
            increasetoolnext =increasetoolnext +1;
            print('increasetoolnext in the increasetoolnext ' +str(increasetoolnext))
            clearlabelall()
            toolnewwin()

            print('increasetoolnext in the increasetoolnext ' +str(increasetoolnext))        
          #~ if event.keysym=="KP_Add" :
            #~ print('here is the wi')        

          if event.keysym=="BackSpace" :
            explanation21 = explanation21[:-1];
            combinechar = combinechar[:-1];
            combinetoolchart=combinetoolchart[:-1];
            #~ explanation21=combinechar

            ProcessMf5na3 =Label(roott,text="                             ",font=("arial", 15,"bold")).place(x=200,y=340)
            ProcessMf5na3 =Label(roott,text=explanation21,font=("arial", 15,"bold")).place(x=200,y=340) 
            #~ seletitem()
            #~ print("Hi remove item selection")
          
        roott.bind('<Key>', sleepe)  
        #~ Proc.pack()
        #~ ProcessM21.pack()

        roott.mainloop()     
        
      second_win()
      
      
        
      
      #~ clearscrrentxt()
      


    elif event.keysym=="KP_Multiply" and 1==2 :
      print('select edge')

      Itemnametool=""
      Processnametool=""
      Versnametool=""
      def toolwindo():
        global Itemnametool
        global onceenterflag2
        global Processnametool
        global Versnametool
        #~ print('hi in the toolwindo')
        with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
          PartID=myfile.read()
          myfile.close()
          print('PartID' +str(PartID))
          with open('PartDataall.json') as myfile:
              position = myfile.read()
              if position!="":
                jsondata  = json.loads(position)
                for i in jsondata:
                  if i['ProdID']==int(PartID):
                    Itemnametool=i['ITEMNAME']   
                    print('Itemnametool' +str(Itemnametool))
                    Processnametool=i['PROCESS_ID']   
                    print('Processnametool ' +str(Processnametool))
                    Versnametool=i['PROD_VER_NO']   
                    print('PROD_VER_NO ' +str(Versnametool))
                    myfile.close()
          
  
      def newwindow():
        global onceenterflag2
        global Itemnametool
        global Processnametool
        global Versnametool
        
        roottwo = Tk()

        roottwo.title("TOOL DATA")
        roottwo.geometry("500x600")
        
        toolwindo()

        increasetooln=1
        toolprocesspass=""
        with open('ToolData.json') as myfile:
          position = myfile.read()
          if position!="":
            jsondata  = json.loads(position)
            for i in jsondata:
              if i['ITEMNAME']==Itemnametool and  i['PROCESS_ID']==Processnametool and  i['PROD_VER_NO']==Versnametool:
                print('here in the 1st loop of tool  of the  PROCESS_NAME PROCESS_NAME' +str(Itemnametool))
                toolprocesspass=i['ToolName']
                if increasetooln==1:
                  toolprocesspass="01. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=10)

                if increasetooln==2:
                  toolprocesspass="02. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=35)
                  
                if increasetooln==3:
                  toolprocesspass="03. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=60)

                if increasetooln==4:
                  toolprocesspass="04. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=85)

                if increasetooln==5:
                  toolprocesspass="05. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=110)

                if increasetooln==6:
                  toolprocesspass="06. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=135)

                if increasetooln==7:
                  toolprocesspass="07. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=160)

                if increasetooln==8:
                  toolprocesspass="08. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=185)

                if increasetooln==9:
                  toolprocesspass="09. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=210)

                if increasetooln==10:
                  toolprocesspass="10. " + toolprocesspass
                  ProcessM21 = Label(roottwo,text=toolprocesspass,font=("arial", 12,"bold")).place(x=10,y=235)
                
                increasetooln=increasetooln+1  
        

        
        WinToolheck=""
        WinProcesscheck=""
        WinTooledgeheck=""
        WinSerialcheck=""
        entertheser=0  
        toolchar=""      
        passtoolchar=""      
        destroywinflag=0
        with open('CheckInOut/Toolcheckinout.json') as myfile:
          datatool = myfile.read()
          print("data of CheckInOut/Toolcheckinout.json "+str(datatool))  
        
        with open('ToolData.json') as myfile:
            position = myfile.read()
            if position!="":
              jsondata  = json.loads(position)
              #~ print("jsondata " +str(jsondata))
              for i in jsondata:
                #~ print("jsondata " +str(datatool))
                if i['ToolID']==int(datatool):
                  WinToolheck=i['ToolName']   
                  WinTooledgeheck=i['Edges']   
                  WinSerialcheck=i['SerialNumber']
                  myfile.close()
                  print("Tool Name check " +str(WinToolheck))
                  print("Tool Edge check " +str(WinTooledgeheck))
                  print("Tool WinSerialcheck check " +str(WinSerialcheck))
                  #~ print("Tool ver check " +str(WinVercheck))

               
        
        Header = Label( roottwo, text="Web IOT",font = "Helvetica 21 bold",width=100, height=1, fg="white", bg="blue")
        toppadding = Label( roottwo, width=100, height=1)

        if WinTooledgeheck==0:
          ToolM21 = Label(roottwo,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)


        if WinTooledgeheck==1:
          ToolM21 = Label(roottwo,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)

        
        if WinTooledgeheck==2:
          ToolM21 = Label(roottwo,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
          ToolM22 = Label(roottwo,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
          

        if WinTooledgeheck==3:
          ToolM21 = Label(roottwo,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
          ToolM22 = Label(roottwo,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
          Tool23 =  Label(roottwo,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)

        if WinTooledgeheck==4:
          ToolM21 = Label(roottwo,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
          ToolM22 = Label(roottwo,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
          Tool23 =  Label(roottwo,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
          ToolM24 = Label(roottwo,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)


        if WinTooledgeheck==5:
          ToolM21 = Label(roottwo,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
          ToolM22 = Label(roottwo,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
          Tool23 =  Label(roottwo,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
          ToolM24 = Label(roottwo,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)
          ToolM25 = Label(roottwo,text="5. Edge 05",font=("arial", 12,"bold")).place(x=10,y=110)

        if WinTooledgeheck==6:
          ToolM21 = Label(roottwo,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
          ToolM22 = Label(roottwo,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
          Tool23 =  Label(roottwo,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
          ToolM24 = Label(roottwo,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)
          ToolM25 = Label(roottwo,text="5. Edge 05",font=("arial", 12,"bold")).place(x=10,y=110)
          ToolM26 = Label(roottwo,text="6. Edge 06",font=("arial", 12,"bold")).place(x=10,y=135)


        if WinTooledgeheck==7:
          ToolM21 = Label(roottwo,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
          ToolM22 = Label(roottwo,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
          Tool23 =  Label(roottwo,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
          ToolM24 = Label(roottwo,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)
          ToolM25 = Label(roottwo,text="5. Edge 05",font=("arial", 12,"bold")).place(x=10,y=110)
          ToolM26 = Label(roottwo,text="6. Edge 06",font=("arial", 12,"bold")).place(x=10,y=135)
          ToolM27 = Label(roottwo,text="7. Edge 07",font=("arial", 12,"bold")).place(x=10,y=160)
        

        if WinTooledgeheck==8:
          ToolM21 = Label(roottwo,text="1. Edge 01",font=("arial", 12,"bold")).place(x=10,y=10)
          ToolM22 = Label(roottwo,text="2. Edge 02",font=("arial", 12,"bold")).place(x=10,y=35)
          Tool23 =  Label(roottwo,text="3. Edge 03",font=("arial", 12,"bold")).place(x=10,y=60)
          ToolM24 = Label(roottwo,text="4. Edge 04",font=("arial", 12,"bold")).place(x=10,y=85)
          ToolM25 = Label(roottwo,text="5. Edge 05",font=("arial", 12,"bold")).place(x=10,y=110)
          ToolM26 = Label(roottwo,text="6. Edge 06",font=("arial", 12,"bold")).place(x=10,y=135)
          ToolM27 = Label(roottwo,text="7. Edge 07",font=("arial", 12,"bold")).place(x=10,y=160)
          ToolM28 = Label(roottwo,text="8. Edge 08",font=("arial", 12,"bold")).place(x=10,y=185)


        ToolMf5na3 = Label(roottwo,text="",font=("arial", 15,"bold")).place(x=200,y=540)
        ToolMf5na3 = Label(roottwo,text="Please Select Edge ",font=("arial", 15,"bold"),fg="red").place(x=150,y=340)
      

        def selecttoolitem():
          global toolchar
          global explanation21
          
          print("toolchar in TOOL DATA" +str(toolchar))
          ToolMf5na3 =Label(roottwo,text=toolchar,font=("arial", 15,"bold")).place(x=200,y=320)


        entertheser=0        
        def sleepetool(event):
          global toolchar
          global passtoolchar
          global destroywinflag
          global explanation21
          global multitoolid1
          global multitoolid2
          global multitoolid3
          global multitoolid4
          global multitoolid5
          global multitoolid6
          global multitoolid7
          global multitoolid8
          global multitoolid9
          global multitoolid10
          global multitoolid11
          global multitoolid12
          global multitoolid13
          global multitoolid14
          global multitoolid15
          global multitoolid16
          global multitoolid17
          global multitoolid18
          global multitoolid19
          global multitoolid20
          global multitoolid21
          global multitoolid22
          global multitoolid23
          global multitoolid24
          global multitoolid25
          global multitoolid26
          global multitoolid27
          global multitoolid28
          global multitoolid29
          global multitoolid30
          global updatedtoolid
          global temptoolname
          global ToolID
          global edge
          global WinCategorycheckflag
          global entertheser
          global Serialnumberenter
          global passtoolchar
          global destroywinflag
          print("in select  tool")
          print(event.keysym)
           
          #~ entertheser=0
          print("in select  entertheser " +str(entertheser))
          if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
              
              
              
              if len(toolchar)<2 and entertheser==0:
                toolchar=toolchar+event.char
                explanation21=toolchar
                print("combinechar all toolchar" +str(toolchar))
                selecttoolitem()

              if len(toolchar)<2 and entertheser==0:
                print('here in the tooldata')


              if len(toolchar)<5 and entertheser==1:
                toolchar=toolchar+event.char
                explanation21=toolchar
                Serialnumberenter=toolchar
                passtoolchar=toolchar
                destroywinflag=1
                print("combinechar all toolchar greater than " +str(toolchar))
                print("combinechar all Serialnumberenter are " +str(Serialnumberenter))
                selecttoolitem()

              if len(toolchar)==2:
                if toolchar=="01":
                  print("aal re")
                  updatedtoolid= multitoolid1
                  print("multitoolid1" +str(multitoolid1))
                  edge=1
                if toolchar=="02":
                  updatedtoolid= multitoolid2 
                  print("multitoolid 2" +str(multitoolid2))
                  edge=2
                if toolchar=="03":
                  updatedtoolid= multitoolid3 
                  print("multitoolid3 2" +str(multitoolid3))     
                  edge=3             
                if toolchar=="04":
                  updatedtoolid= multitoolid4 
                  print("multitoolid4 2" +str(multitoolid4))   
                  edge=4               
                if toolchar=="05":
                  updatedtoolid= multitoolid5
                  print("multitoolid5 2" +str(multitoolid5))   
                  edge=5               
                if toolchar=="06":
                  updatedtoolid= multitoolid6
                  print("multitoolid6 2" +str(multitoolid6))   
                  edge=6               
                if toolchar=="07":
                  updatedtoolid= multitoolid7 
                  print("multitoolid7 2" +str(multitoolid7))  
                  edge=7                
                if toolchar=="08":
                  updatedtoolid= multitoolid8 
                  print("multitoolid8 2" +str(multitoolid8))  
                  edge=8                

                                                                                                                           
          if event.keysym=="BackSpace":
            toolchar = toolchar[:-1]
            #~ ToolMf5na3 = Label(roottwo,text="          ",font=("arial", 15,"bold")).place(x=200,y=320)
            explanation21=toolchar
            ToolMf5na3 = Label(roottwo,text="          ",font=("arial", 15,"bold")).place(x=200,y=320)
            ToolMf5na3 = Label(roottwo,text=toolchar,font=("arial", 15,"bold")).place(x=200,y=320)
            print("toolchar  in backspases" +str(toolchar))
          
          
          if event.keysym=="KP_Enter" :

            explanation21=""
            #~ toolchar=""
            passtoolchar=toolchar
            entertheser=1
            if WinSerialcheck==1:
              print("hi witthout entering toolchar")
              ToolMf5na3 = Label(roottwo,text="              ",font=("arial", 15,"bold")).place(x=10,y=10)
              ToolMf5na3 = Label(roottwo,text="              ",font=("arial", 15,"bold")).place(x=10,y=30)
              ToolMf5na3 = Label(roottwo,text="              ",font=("arial", 15,"bold")).place(x=10,y=50)
              ToolMf5na3 = Label(roottwo,text="              ",font=("arial", 15,"bold")).place(x=10,y=70)
              print('hi in the toolchar of final')
              #~ toolchar=""
              ToolMf5na3 =Label(roottwo,text="test",font=("arial", 15,"bold")).place(x=200,y=325)
              ToolMf5na3 =Label(roottwo,text="     ",font=("arial", 15,"bold")).place(x=200,y=320)
              #~ ToolMf5na3 = Label(roottwo,text="",font=("arial", 15,"bold")).place(x=200,y=315)
              
              ToolMf5na3 = Label(roottwo,text="Please Enter Serial number ",font=("arial", 15,"bold"),fg="red").place(x=150,y=340)
              passtoolchar=toolchar
              toolchar=""
              if destroywinflag==1:
                destroywinflag=0
                roottwo.destroy()


              print('here in the serial nu')
            else:
              ToolMf5na3 =Label(roottwo,text="test",font=("arial", 15,"bold")).place(x=200,y=320)
              ToolMf5na3 =Label(roottwo,text="     ",font=("arial", 15,"bold")).place(x=200,y=320)
              passtoolchar=toolchar
              toolchar=""
              entertheser=0
              roottwo.destroy()
            #~ roottwo.destroy()

        roottwo.bind('<Key>', sleepetool)            
        roottwo.mainloop()     


      newwindow()
      
      
      
      
      

    elif event.keysym=="KP_Multiply" and 1==2 :
      
      
      increaseupdatedtool=1
      
      #~ this is for selecting current item and checking current toolname accordingly
      with open('CheckInOut/Partcheckinout.json') as myfile:
        datatool = myfile.read()
        print("data of CheckInOut/Partcheckinout.j "+str(datatool))  

        with open('PartData.json') as myfile:
            position = myfile.read()
            if position!="":
              jsondata  = json.loads(position)
              #~ print("jsondata " +str(jsondata))
              for i in jsondata:
                #~ print("jsondata " +str(datatool))
                if i['ProdID']==int(datatool):
                  #~ updateditemname=i['ITEMNAME']   
                  updateditemname=i['PROCESS_NAME']   
                  print("updateditemname" +str(updateditemname))
                  print("ye mil gaya from tool")
            
      
      print("hi first multiply ")
      with open('ToolData.json') as jsondata:
        data = json.load(jsondata)
        print("hi multiply")
        
      def newwindow():


        roottwo = Tk()

        roottwo.title("TOOL DATA")
        roottwo.geometry("500x600")
        
        Header = Label( roottwo, text="Web IOT",font = "Helvetica 21 bold",width=100, height=1, fg="white", bg="blue")

        toppadding = Label( roottwo, width=100, height=1)
        ToolM21 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=10)
        ToolM22 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=35)
        Tool23 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=60)
        ToolM24 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=85)
        ToolM25 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=110)
        ToolM26 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=135)
        ToolM27 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=160)
        ToolM28 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=185)
        ToolM29 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=210)
        ToolM30 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=235)
        ToolM31 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=260)
        #~ ToolM32 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=285)
        #~ ToolM33 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=310)
        #~ ToolM34 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=335)
        #~ ToolM35 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=360)
        #~ ToolM51 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=385)
        #~ ToolM52 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=410)
        #~ ToolM53 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=435)
        #~ ToolM54 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=460)
        #~ ToolM55 = Label(roottwo,text="",font=("arial", 12,"bold")).place(x=10,y=485)
        #~ ToolM56 = Label(roott,text=explanation21,font=("arial", 12,"bold")).place(x=200,y=520)
        ToolMf5na3 = Label(roottwo,text="",font=("arial", 15,"bold")).place(x=200,y=540)
        ToolMf5na3 = Label(roottwo,text="Please Select Tool No.",font=("arial", 15,"bold"),fg="red").place(x=150,y=340)
        

        def selecttooldatamulti():
          global increaseupdatedtool
          global multitoolid1
          global multitoolid2
          global multitoolid3
          global multitoolid4
          global multitoolid5
          global multitoolid6
          global multitoolid7
          global multitoolid8
          global multitoolid9
          global multitoolid10
          global multitoolid11
          global multitoolid12
          global multitoolid13
          global multitoolid14
          global multitoolid15
          global multitoolid16
          global multitoolid17
          global multitoolid18
          global multitoolid19
          global multitoolid20
          global multitoolid21
          global multitoolid22
          global multitoolid23
          global multitoolid24
          global multitoolid25
          global multitoolid26
          global multitoolid27
          global multitoolid28
          global multitoolid29
          global multitoolid30

          with open('ToolData.json') as jsondata:
            data = json.load(jsondata)

          with open('ToolData.json') as myfile:
            position = myfile.read()
            if position!="":
              jsondata  = json.loads(position)
              for i in jsondata:
                
                #~ if i['ITEMNAME']==updateditemname:
                if i['PROCESS_NAME']==updateditemname:
                  multitool1=i['ToolName']
                  multitoolidall=i['ToolID']
                  #~ print(" increaseupdatedtool increaseupdatedtool " +str(increaseupdatedtool))
                  if increaseupdatedtool==1:
                     multitool1="0" + str(increaseupdatedtool) + ". " + multitool1
                     ToolM21 = Label(roottwo,text=multitool1,font=("arial", 12,"bold")).place(x=10,y=10)
                     multitoolid1=multitoolidall
                     print("multitoolid1" +str(multitoolid1))
                  if increaseupdatedtool==2:
                     multitool2="0" + str(increaseupdatedtool) +  ". " + multitool1
                     ToolM22 = Label(roottwo,text=multitool2,font=("arial", 12,"bold")).place(x=10,y=35)
                     multitoolid2=multitoolidall
                  if increaseupdatedtool==3:
                     multitool3="0" + str(increaseupdatedtool) +  ". " + multitool1
                     Tool23 = Label(roottwo,text=multitool3,font=("arial", 12,"bold")).place(x=10,y=60)
                     multitoolid3=multitoolidall
                  if increaseupdatedtool==4:
                     multitool4="0" + str(increaseupdatedtool) +  ". " + multitool1
                     ToolM24 = Label(roottwo,text=multitool4,font=("arial", 12,"bold")).place(x=10,y=85)
                     multitoolid4=multitoolidall
                  if increaseupdatedtool==5:
                     multitool5="0" + str(increaseupdatedtool) +  ". " + multitool1
                     ToolM25 = Label(roottwo,text=multitool5,font=("arial", 12,"bold")).place(x=10,y=110)
                     multitoolid5=multitoolidall
                  if increaseupdatedtool==6:
                     multitool6="0" + str(increaseupdatedtool) +  ". " + multitool1
                     ToolM26 = Label(roottwo,text=multitool6,font=("arial", 12,"bold")).place(x=10,y=135)
                     multitoolid6=multitoolidall
                  if increaseupdatedtool==7:
                     multitool7="0" + str(increaseupdatedtool) +  ". " + multitool1
                     ToolM27 = Label(roottwo,text=multitool7,font=("arial", 12,"bold")).place(x=10,y=160)
                     multitoolid7=multitoolidall
                  if increaseupdatedtool==8:
                     multitool8="0" + str(increaseupdatedtool) +  ". " + multitool1
                     ToolM28 = Label(roottwo,text=multitool8,font=("arial", 12,"bold")).place(x=10,y=185)
                     multitoolid8=multitoolidall
                  if increaseupdatedtool==9:
                     multitool9="0" + str(increaseupdatedtool) +  ". " + multitool1
                     ToolM29 = Label(roottwo,text=multitool9,font=("arial", 12,"bold")).place(x=10,y=210)
                     multitoolid9=multitoolidall
                  if increaseupdatedtool==10:
                     multitool10=     str(increaseupdatedtool) +  ". " + multitool1
                     ToolM30 = Label(roottwo,text=multitool10,font=("arial", 12,"bold")).place(x=10,y=235)
                     multitoolid10=multitoolidall

                  if increaseupdatedtool==11:
                     multitool11=     str(increaseupdatedtool) +  ". " + multitool1
                     ToolM31 = Label(roottwo,text=multitool11,font=("arial", 12,"bold")).place(x=10,y=260)
                     multitoolid11=multitoolidall
                  #~ if increaseupdatedtool==12:
                     #~ multitool12=     str(increaseupdatedtool) +  ". " + multitool1
                     #~ ToolM32 = Label(roottwo,text=multitool12,font=("arial", 12,"bold")).place(x=10,y=285)
                     #~ multitoolid12=multitoolidall
                  #~ if increaseupdatedtool==13:
                     #~ multitool13=     str(increaseupdatedtool) +  ". " + multitool1
                     #~ ToolM33 = Label(roottwo,text=multitool13,font=("arial", 12,"bold")).place(x=10,y=310)
                     #~ multitoolid13=multitoolidall
                  #~ if increaseupdatedtool==14:
                     #~ multitool14=     str(increaseupdatedtool) +  ". " + multitool1
                     #~ ToolM34 = Label(roottwo,text=multitool14,font=("arial", 12,"bold")).place(x=10,y=335)
                     #~ multitoolid14=multitoolidall
                  #~ if increaseupdatedtool==15:
                     #~ multitool15=     str(increaseupdatedtool) +  ". " + multitool1
                     #~ ToolM35 = Label(roottwo,text=multitool15,font=("arial", 12,"bold")).place(x=10,y=360)
                     #~ multitoolid15=multitoolidall
                  #~ if increaseupdatedtool==16:
                     #~ multitool16=     str(increaseupdatedtool) +  ". " + multitool1
                     #~ ToolM51 = Label(roottwo,text=multitool16,font=("arial", 12,"bold")).place(x=10,y=385)
                     #~ multitoolid16=multitoolidall
                  #~ if increaseupdatedtool==17:
                     #~ multitool17=     str(increaseupdatedtool) +  ". " + multitool1
                     #~ ToolM52 = Label(roottwo,text=multitool17,font=("arial", 12,"bold")).place(x=10,y=410)
                     #~ multitoolid17=multitoolidall
                  #~ if increaseupdatedtool==18:
                     #~ multitool18=     str(increaseupdatedtool) +  ". " + multitool1
                     #~ ToolM53 = Label(roottwo,text=multitool18,font=("arial", 12,"bold")).place(x=10,y=435)
                     #~ multitoolid18=multitoolidall
                  #~ if increaseupdatedtool==19:
                     #~ multitool19=     str(increaseupdatedtool) +  ". " + multitool1
                     #~ ToolM54 = Label(roottwo,text=multitool19,font=("arial", 12,"bold")).place(x=10,y=460)
                     #~ multitoolid19=multitoolidall
                  #~ if increaseupdatedtool==20:
                     #~ multitool20=     str(increaseupdatedtool) +  ". " + multitool1
                     #~ ToolM55 = Label(roottwo,text=multitool20,font=("arial", 12,"bold")).place(x=10,y=485)
                     multitoolid20=multitoolidall




                  increaseupdatedtool= increaseupdatedtool+1  
                  print("multitoolid1" +str(multitoolid1))


        def selecttoolitem():
          global toolchar
          global explanation21
          
          print("toolchar in TOOL DATA" +str(toolchar))
          ToolMf5na3 =Label(roottwo,text=toolchar,font=("arial", 15,"bold")).place(x=200,y=320)

        selecttooldatamulti()
        
        def sleepetool(event):
          global toolchar
          global explanation21
          global multitoolid1
          global multitoolid2
          global multitoolid3
          global multitoolid4
          global multitoolid5
          global multitoolid6
          global multitoolid7
          global multitoolid8
          global multitoolid9
          global multitoolid10
          global multitoolid11
          global multitoolid12
          global multitoolid13
          global multitoolid14
          global multitoolid15
          global multitoolid16
          global multitoolid17
          global multitoolid18
          global multitoolid19
          global multitoolid20
          global multitoolid21
          global multitoolid22
          global multitoolid23
          global multitoolid24
          global multitoolid25
          global multitoolid26
          global multitoolid27
          global multitoolid28
          global multitoolid29
          global multitoolid30
          global updatedtoolid
          global temptoolname
          global ToolID
          print("in select  tool")
          print(event.keysym)
           
          
          if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
              
              if len(toolchar)<2 :
                toolchar=toolchar+event.char
                explanation21=toolchar
                print("combinechar all toolchar"+toolchar)
                selecttoolitem()
              if len(toolchar)==2:
                if toolchar=="01":
                  print("aal re")
                  updatedtoolid= multitoolid1
                  print("multitoolid1" +str(multitoolid1))
                if toolchar=="02":
                  updatedtoolid= multitoolid2 
                  print("multitoolid 2" +str(multitoolid2))
                if toolchar=="03":
                  updatedtoolid= multitoolid3 
                  print("multitoolid3 2" +str(multitoolid3))                  
                if toolchar=="04":
                  updatedtoolid= multitoolid4 
                  print("multitoolid4 2" +str(multitoolid4))                  
                if toolchar=="05":
                  updatedtoolid= multitoolid5
                  print("multitoolid5 2" +str(multitoolid5))                  
                if toolchar=="06":
                  updatedtoolid= multitoolid6
                  print("multitoolid6 2" +str(multitoolid6))                  
                if toolchar=="07":
                  updatedtoolid= multitoolid7 
                  print("multitoolid7 2" +str(multitoolid7))                  
                if toolchar=="08":
                  updatedtoolid= multitoolid8 
                  print("multitoolid8 2" +str(multitoolid8))                  
                if toolchar=="09":
                  updatedtoolid= multitoolid9
                  print("multitoolid9 2" +str(multitoolid9))                  
                if toolchar=="10":
                  updatedtoolid= multitoolid10
                  print("multitoolid10 2" +str(multitoolid10))
                  
                if toolchar=="11":
                  updatedtoolid= multitoolid11
                  print("multitoolid1" +str(multitoolid11))
                if toolchar=="12":
                  updatedtoolid= multitoolid12 
                  print("multitoolid 2" +str(multitoolid12))
                if toolchar=="13":
                  updatedtoolid= multitoolid13 
                  print("multitoolid3 2" +str(multitoolid13))                  
                if toolchar=="14":
                  updatedtoolid= multitoolid14 
                  print("multitoolid4 2" +str(multitoolid14))                  
                if toolchar=="15":
                  updatedtoolid= multitoolid15
                  print("multitoolid5 2" +str(multitoolid15))                  
                if toolchar=="16":
                  updatedtoolid= multitoolid16
                  print("multitoolid6 2" +str(multitoolid16))                  
                if toolchar=="17":
                  updatedtoolid= multitoolid17 
                  print("multitoolid7 2" +str(multitoolid17))                  
                if toolchar=="18":
                  updatedtoolid= multitoolid18 
                  print("multitoolid8 2" +str(multitoolid18))                  
                if toolchar=="19":
                  updatedtoolid= multitoolid19
                  print("multitoolid9 2" +str(multitoolid19))                  
                if toolchar=="20":
                  updatedtoolid= multitoolid20
                  print("multitoolid10 2" +str(multitoolid20))                  
                if toolchar=="21":
                  updatedtoolid= multitoolid21
                  print("multitoolid21 2" +str(multitoolid21))                  
                if toolchar=="22":
                  updatedtoolid= multitoolid22
                  print("multitoolid22 2" +str(multitoolid22))                  
                if toolchar=="23":
                  updatedtoolid= multitoolid23
                  print("multitoolid23 2" +str(multitoolid23))                  
                if toolchar=="24":
                  updatedtoolid= multitoolid24
                  print("multitoolid24 2" +str(multitoolid24))                  
                if toolchar=="25":
                  updatedtoolid= multitoolid25
                  print("multitoolid25 2" +str(multitoolid25))                  
                if toolchar=="26":
                  updatedtoolid= multitoolid26
                  print("multitoolid26 2" +str(multitoolid26))                  
                if toolchar=="27":
                  updatedtoolid= multitoolid27
                  print("multitoolid27 2" +str(multitoolid27))                  
                if toolchar=="28":
                  updatedtoolid= multitoolid28
                  print("multitoolid28 2" +str(multitoolid28))                  
                if toolchar=="29":
                  updatedtoolid= multitoolid29
                  print("multitoolid29 2" +str(multitoolid29))                  
                if toolchar=="30":
                  updatedtoolid= multitoolid30
                  print("multitoolid30 2" +str(multitoolid30))                  
                  
                  
                  
                  
                with open('ToolData.json') as myfile:
                  position = myfile.read()
                  if position!="":
                    jsondata  = json.loads(position)
                    for i in jsondata:
                      
                      if i['ToolID']==int(updatedtoolid):
                        temptoolname=i['ToolName']
                        ToolID=i['ToolID']
                        #~ print(" temptoolname "+str(temptoolname))
                        CheckinoutStatusText1.set(""+str(temptoolname))
                        #~ print("updatedtoolid updatedtoolid "+str(updatedtoolid))   
                        with open('CheckInOut/Toolcheckinout.json','w') as f:
                          f.write("%s" % (updatedtoolid))
                          f.close()
                       
                        with open ('ToolCheckInOutData.json', 'r') as myfile:
                          position=myfile.read()
                          myfile.close()
                          print("hi ToolCheckInOutData")
                          
                          if position!="":
                            print("hi ToolCheckInOutData again")
                            jsondata  = json.loads(position)
                            ToolsCheckInOutList=[]
                            for i in jsondata:
                              if i['CheckInOutEndDateTime']=="":
                                
                                print("checkout")
                                ToolsCheckInOutList.append(clsToolCheckInOut((i['ToolInOutID']),i['CheckInOutStartDateTime'],time.strftime("%Y-%m-%d %H:%M:%S"),i['ToolID'],i['MachineID']))  
                              else: 
                                print("checkin")
                                ToolsCheckInOutList.append(clsToolCheckInOut((i['ToolInOutID']),i['CheckInOutStartDateTime'],i['CheckInOutEndDateTime'],i['ToolID'],i['MachineID']))
                          else:
                             ToolsCheckInOutList=[]
                             ToolsCheckInOutList.append(clsToolCheckInOut((len(ToolsCheckInOutList)+1),"",time.strftime("%Y-%m-%d %H:%M:%S"),updatedtoolid,MachineID))
                             ToolsCheckInOut_json = json.dumps([ob.__dict__ for ob in ToolsCheckInOutList])
                             with open('ToolCheckInOutData.json','w') as f:
                               f.write("%s" % (ToolsCheckInOut_json))
                               f.close()
                                              
                
                                                                                                                           
          if event.keysym=="BackSpace":
            toolchar = toolchar[:-1]
            ToolMf5na3 = Label(roottwo,text="   ",font=("arial", 15,"bold")).place(x=200,y=540)
            explanation21=toolchar
            ToolMf5na3 = Label(roottwo,text=toolchar,font=("arial", 15,"bold")).place(x=200,y=540)
            print("toolchar  in backspases" +str(toolchar))
          
          
          if event.keysym=="KP_Enter":
            print("hi ")
            explanation21=""
            toolchar=""
            roottwo.destroy()

        roottwo.bind('<Key>', sleepetool)            
        roottwo.mainloop()     

      newwindow()
      
      
      
      
      

    elif event.keysym=="KP_Add" and PartKey==0 and OnlysetupFlag==0:
      #if internet_on()== True:
      with open ('Jobcounttemp.json', 'w') as f:
        Currentjobheretemp=0
        f.write("%s" % (Currentjobheretemp))
        f.close()
        currentjob()
      ReasonMessageReworkText.set("")
      SplibdleStatusText.set("")
      keyButton=1
      #~ MessageText.set("Please Enter Employee ID")
      MessageText.set(" "u'\u0906' + u'\u092a' + u'\u0915' + u'\u093e' +" ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
      CheckinoutStatusEmpText.set("Please Enter Employee ID")
      GPIO.output(machineStop, GPIO.LOW)
      nojobflag=1
    
    elif event.keysym=="KP_Divide" :
      Settingkey=1
      OnlysetupFlag=1
      MessageText.set("Please Enter Code")
      #~ MessageText.set("Please Enter Setup Code")
      ReasonMessageText.set("Please Enter Code") 
      #~ ReasonMessageText.set("Please Enter Setup Code") 
      nojobflag=1     

    elif event.keysym=="KP_Divide" and 1==2:
      MessageText.set("Please Rework Code")
      ReasonMessageText.set("Please Rework Code")
      ReworkFlag=1

          
       
           
root.bind('<Key>', sleep)  


EmpName=""

 
def ChekInOut(event):
    print(event.char)
    global MachineStatusText
    global multiEmpChar
    global keyButton
    global PartKey
    global MachineID
    global EmpID
    global MessageText
    global SplibdleStatusText
    global CheckEmpInOutFlag
    global PartID
    global EmpName
    global nojobflag
    global PartandEmpactive
    
    
    print("ChekInOut "+str(event.char))
   
    if event.keysym=="KP_Decimal":
      print("EmpID "+str(EmpID))
      if EmpID==0:
        keyButton=1
        PartandEmpactive=1
        #~ MessageText.set("Please Enter Employee ID")
        MessageText.set(" "u'\u0906' + u'\u092a' + u'\u0915' + u'\u093e' +" ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
        CheckinoutStatusEmpText.set("Please Enter Employee ID")
        root.unbind('<Key>')
        root.bind('<Key>', ChekInOut) 
        GPIO.output(machineStop, GPIO.LOW)          
      else:
        keyButton=0
        CheckinoutStatusEmpText.set(str(EmpName))
        PartandEmpactive=0
       
        multiEmpChar=""
        MessageText.set("") 
        root.unbind('<Key>') 
        root.bind('<Key>', sleep)  
        GPIO.output(machineStop, GPIO.HIGH)                
        
    if event.keysym=="BackSpace":        
        multiEmpChar = multiEmpChar[:-1];
        CheckinoutStatusEmpText.set(str(multiEmpChar))
        
         
    if event.keysym=="KP_Enter":
        if len(multiEmpChar)==8:
            print(multiEmpChar)


            CheckinoutStatusEmpText.set(str(multiEmpChar))


            print("LoadLocalChekInOutData")
            tempEmpID=0
            tempEmpFlag=0
            EmpCheckInOutList=[]
           
            with open ('EmployeeData.json', 'r') as myfile:
              position=myfile.read()
              myfile.close()
              if position!="":
                jsondata  = json.loads(position)
                EmployeeList=[]
                for i in jsondata:
                  if str(multiEmpChar)==i['EmpCode']:
                    try:
                      tempEmpID=int(i['EmpID'])
                    except Exception:
                      pass
                    EmpName=i['EmpName']
                    print("tempEmpID "+str(tempEmpID))
                    print(EmpName)
            if tempEmpID!=0:
              
              with open ('EmpCheckInOutData.json', 'r') as myfile:
                position=myfile.read()
                myfile.close()
                if position!="":
                  jsondata  = json.loads(position)
                  EmpCheckInOutList=[]
                  PartCheckInOutList=[]
                  for i in jsondata:                     
                    if i['CheckInOutEndDateTime']=="":
                      tempEmpFlag=1 
                      EmpCheckInOutList.append(clsEmpCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],time.strftime("%Y-%m-%d %H:%M:%S"),i['EmpID'],i['MachineID']))                   
                     
                    else:                     
                      EmpCheckInOutList.append(clsEmpCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],i['CheckInOutEndDateTime'],i['EmpID'],i['MachineID']))
                else:
                  if tempEmpID==EmpID:                     
                    EmpCheckInOutList=[] 
                    tempEmpFlag=1  
                   
                    EmpCheckInOutList.append(clsEmpCheckInOut((len(EmpCheckInOutList)+1),"",time.strftime("%Y-%m-%d %H:%M:%S"),EmpID,MachineID))  
                   
              #~ if tempEmpFlag==1:
                #~ PartCheckInOutList=[]    
                #~ with open ('PartCheckInOutData.json', 'r') as myfile:
                  #~ position=myfile.read()
                  #~ myfile.close()
                  #~ if position!="":
                    #~ jsondata  = json.loads(position)
                    #~ for i in jsondata:
                      #~ if i['CheckInOutEndDateTime']=="":
                        #~ tempOutPartID=i['PartID']
                        #~ print("checkout")
                        #~ PartCheckInOutList.append(clsPartCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],time.strftime("%Y-%m-%d %H:%M:%S"),i['PartID'],i['MachineID']))
                      #~ else:
                        #~ PartCheckInOutList.append(clsPartCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],i['CheckInOutEndDateTime'],i['PartID'],i['MachineID']))
                    #~ PartCheckInOut_json = json.dumps([ob.__dict__ for ob in PartCheckInOutList])
                    #~ with open('PartCheckInOutData.json','w') as f:
                      #~ f.write("%s" % (PartCheckInOut_json))
                      #~ f.close() 
                  #~ else:
                    #~ PartCheckInOutList=[]    
                    #~ PartCheckInOutList.append(clsPartCheckInOut((len(PartCheckInOutList)+1),"",time.strftime("%Y-%m-%d %H:%M:%S"),PartID,MachineID))
                    #~ PartCheckInOut_json = json.dumps([ob.__dict__ for ob in PartCheckInOutList])
                    #~ with open('PartCheckInOutData.json','w') as f:
                      #~ f.write("%s" % (PartCheckInOut_json))
                      #~ f.close()       
                           
              
              if tempEmpID!=EmpID:
                EmpID=int(tempEmpID)
                EmpCheckInOutList.append(clsEmpCheckInOut((len(EmpCheckInOutList)+1),time.strftime("%Y-%m-%d %H:%M:%S"),"",EmpID,MachineID))
                 
                  
                print(EmpName)
                CheckinoutStatusEmpText.set(str(EmpName))
                keyButton=0
                #~ EmpFlag=0
                MessageText.set("")
                GPIO.output(machineStop, GPIO.HIGH) 
                with open('CheckInOut/EmpCheckInOutData.json','w') as f:
                  f.write("%s" % (EmpID))
                  f.close()   
                #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                  #~ f.write("%s" % (""))
                  #~ f.close()
                print("Check In1")
                root.unbind('<Key>')    
                root.bind("<KeyPress>", sleep)             
##added for checking                keyButton=0
                #~ PartFlag=1
                #~ MessageText.set("Please Enter Route Code")
                #~ MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e'+" Item ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
                #~ CheckinoutStatusText.set("Please Enter Item Code")
                #~ root.unbind('<Key>')
                #~ root.bind('<Key>', InsertPart)
                CheckEmpInOutFlag=1
                PartandEmpactive=0
              
                multiEmpChar=""
##                GPIO.output(machineStop, GPIO.HIGH)

                
               
              elif tempEmpID==EmpID and tempEmpFlag==1:
                CheckEmpInOutFlag=0
                CheckinoutStatusEmpText.set("Thank You "+str(EmpName))
                print("Check Out")
                EmpFlag=1
                keyButton=1
                PartandEmpactive=1
                #~ PartFlag=0
                EmpID=0
                multiEmpChar=""
                #~ MessageText.set("Please Enter Route Code")
                #~ MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e'+" Item ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
                #~ CheckinoutStatusText.set("Please Enter Item Code")
                MessageText.set(" "u'\u0906' + u'\u092a' + u'\u0915' + u'\u093e' +" ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
                CheckinoutStatusEmpText.set("Please Enter Employee ID")
                SplibdleStatusText.set("Thank You, Checkout Successful")
                GPIO.output(machineStop, GPIO.LOW)
                with open('CheckInOut/EmpCheckInOutData.json','w') as f:
                  f.write("%s" % (""))
                  f.close()  
                #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                  #~ f.write("%s" % (""))
                  #~ f.close()
              else:
                EmpID=int(tempEmpID)
                print(EmpName)
                CheckinoutStatusEmpText.set(str(EmpName))
                print("Check In")
                EmpFlag=0
                #~ PartFlag=1
                keyButton=0
                PartandEmpactive=0
                MessageText.set("")
                #~ MessageText.set("Please Enter Route Code")
                #~ MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e'+" Item ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
                #~ CheckinoutStatusText.set("Please Enter Item Code")
                #~ root.unbind('<Key>')
                #~ root.bind('<Key>', InsertPart)
                CheckEmpInOutFlag=1
                multiEmpChar=""
                with open('CheckInOut/EmpCheckInOutData.json','w') as f:
                  f.write("%s" % (EmpID))
                  f.close()  
                #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                  #~ f.write("%s" % (""))
                  #~ f.close()
##                GPIO.output(machineStop, GPIO.HIGH)


              NumberOfJobs=0 
              #~ PartID=0
              #~ print("PartID "+str(PartID))
##              SelectJobCount()  
              EmpCheckInOut_json = json.dumps([ob.__dict__ for ob in EmpCheckInOutList])
              
              with open('EmpCheckInOutData.json','w') as f:
                f.write("%s" % (EmpCheckInOut_json))
                f.close()  
              
           
            else:
              #~ MessageText.set("Please Enter Correct Employee ID")
              MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 8"  +  " " + u'\u0938' + u'\u0939' + u'\u0940'  + " " +   u'\u0905' + u'\u0915'+" " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
              print("Please Enter Correct Employee ID")
           
        else:
            #~ MessageText.set("Please enter 5 digit")
            MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 8 digit No "+  " " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
            print("Please enter 5 digit")
            

        
    if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
        if len(multiEmpChar)<8:
            multiEmpChar=multiEmpChar+event.char
            CheckinoutStatusEmpText.set(str(multiEmpChar))
            print("len : "+ str(len(multiEmpChar)))

        else:
            #~ MessageText.set("Please enter 5 digit")
            MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 8"  +  " " + u'\u0938' + u'\u0939' + u'\u0940'  + " " +   u'\u0905' + u'\u0915'+" " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
              
            #~ MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 52 No "+  " " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
            print("Please enter 5 digit")
 
 
def ChekInOutold(event):
    print(event.char)
    global MachineStatusText
    global multiEmpChar
    global keyButton
    global PartKey
    global MachineID
    global EmpID
    global MessageText
    global SplibdleStatusText
    global CheckEmpInOutFlag
    global PartID
    global EmpName
    global nojobflag
    global PartandEmpactive
    
    
    print("ChekInOut "+str(event.char))
   
    if event.keysym=="KP_Decimal":
      print("EmpID "+str(EmpID))
      if EmpID==0:
        keyButton=1
        PartandEmpactive=1
        #~ MessageText.set("Please Enter Employee ID")
        MessageText.set(" "u'\u0906' + u'\u092a' + u'\u0915' + u'\u093e' +" ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
        CheckinoutStatusEmpText.set("Please Enter Employee ID")
        root.unbind('<Key>')
        root.bind('<Key>', ChekInOut) 
        GPIO.output(machineStop, GPIO.LOW)          
      else:
        keyButton=0
        CheckinoutStatusEmpText.set(str(EmpName))
        PartandEmpactive=0
       
        multiEmpChar=""
        MessageText.set("") 
        root.unbind('<Key>') 
        root.bind('<Key>', sleep)  
        GPIO.output(machineStop, GPIO.HIGH)                
        
    if event.keysym=="BackSpace":        
        multiEmpChar = multiEmpChar[:-1];
        CheckinoutStatusEmpText.set(str(multiEmpChar))
        
         
    if event.keysym=="KP_Enter":
        if len(multiEmpChar)>5:
            print(multiEmpChar)


            CheckinoutStatusEmpText.set(str(multiEmpChar))


            print("LoadLocalChekInOutData")
            tempEmpID=0
            tempEmpFlag=0
            EmpCheckInOutList=[]
           
            with open ('EmployeeData.json', 'r') as myfile:
              position=myfile.read()
              myfile.close()
              if position!="":
                jsondata  = json.loads(position)
                EmployeeList=[]
                for i in jsondata:
                  if str(multiEmpChar)==i['EmpCode']:
                    try:
                      tempEmpID=int(i['EmpID'])
                    except Exception:
                      pass
                    EmpName=i['EmpName']
                    print("tempEmpID "+str(tempEmpID))
                    print(EmpName)
            if tempEmpID!=0:
              
              with open ('EmpCheckInOutData.json', 'r') as myfile:
                position=myfile.read()
                myfile.close()
                if position!="":
                  jsondata  = json.loads(position)
                  EmpCheckInOutList=[]
                  PartCheckInOutList=[]
                  for i in jsondata:                     
                    if i['CheckInOutEndDateTime']=="":
                      tempEmpFlag=1 
                      EmpCheckInOutList.append(clsEmpCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],time.strftime("%Y-%m-%d %H:%M:%S"),i['EmpID'],i['MachineID']))                   
                     
                    else:                     
                      EmpCheckInOutList.append(clsEmpCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],i['CheckInOutEndDateTime'],i['EmpID'],i['MachineID']))
                else:
                  if tempEmpID==EmpID:                     
                    EmpCheckInOutList=[] 
                    tempEmpFlag=1  
                   
                    EmpCheckInOutList.append(clsEmpCheckInOut((len(EmpCheckInOutList)+1),"",time.strftime("%Y-%m-%d %H:%M:%S"),EmpID,MachineID))  
                   
              #~ if tempEmpFlag==1:
                #~ PartCheckInOutList=[]    
                #~ with open ('PartCheckInOutData.json', 'r') as myfile:
                  #~ position=myfile.read()
                  #~ myfile.close()
                  #~ if position!="":
                    #~ jsondata  = json.loads(position)
                    #~ for i in jsondata:
                      #~ if i['CheckInOutEndDateTime']=="":
                        #~ tempOutPartID=i['PartID']
                        #~ print("checkout")
                        #~ PartCheckInOutList.append(clsPartCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],time.strftime("%Y-%m-%d %H:%M:%S"),i['PartID'],i['MachineID']))
                      #~ else:
                        #~ PartCheckInOutList.append(clsPartCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],i['CheckInOutEndDateTime'],i['PartID'],i['MachineID']))
                    #~ PartCheckInOut_json = json.dumps([ob.__dict__ for ob in PartCheckInOutList])
                    #~ with open('PartCheckInOutData.json','w') as f:
                      #~ f.write("%s" % (PartCheckInOut_json))
                      #~ f.close() 
                  #~ else:
                    #~ PartCheckInOutList=[]    
                    #~ PartCheckInOutList.append(clsPartCheckInOut((len(PartCheckInOutList)+1),"",time.strftime("%Y-%m-%d %H:%M:%S"),PartID,MachineID))
                    #~ PartCheckInOut_json = json.dumps([ob.__dict__ for ob in PartCheckInOutList])
                    #~ with open('PartCheckInOutData.json','w') as f:
                      #~ f.write("%s" % (PartCheckInOut_json))
                      #~ f.close()       
                           
              
              if tempEmpID!=EmpID:
                EmpID=int(tempEmpID)
                EmpCheckInOutList.append(clsEmpCheckInOut((len(EmpCheckInOutList)+1),time.strftime("%Y-%m-%d %H:%M:%S"),"",EmpID,MachineID))
                 
                  
                print(EmpName)
                CheckinoutStatusEmpText.set(str(EmpName))
                keyButton=0
                #~ EmpFlag=0
                MessageText.set("")
                with open('CheckInOut/EmpCheckInOutData.json','w') as f:
                  f.write("%s" % (EmpID))
                  f.close()   
                #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                  #~ f.write("%s" % (""))
                  #~ f.close()
                print("Check In1")
                root.unbind('<Key>')    
                root.bind("<KeyPress>", sleep)             
##added for checking                keyButton=0
                #~ PartFlag=1
                #~ MessageText.set("Please Enter Route Code")
                #~ MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e'+" Item ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
                #~ CheckinoutStatusText.set("Please Enter Item Code")
                #~ root.unbind('<Key>')
                #~ root.bind('<Key>', InsertPart)
                CheckEmpInOutFlag=1
                PartandEmpactive=0
              
                multiEmpChar=""
##                GPIO.output(machineStop, GPIO.HIGH)

                
               
              elif tempEmpID==EmpID and tempEmpFlag==1:
                CheckEmpInOutFlag=0
                CheckinoutStatusEmpText.set("Thank You "+str(EmpName))
                print("Check Out")
                EmpFlag=1
                keyButton=1
                PartandEmpactive=1
                #~ PartFlag=0
                EmpID=0
                multiEmpChar=""
                #~ MessageText.set("Please Enter Route Code")
                #~ MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e'+" Item ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
                #~ CheckinoutStatusText.set("Please Enter Item Code")
                MessageText.set(" "u'\u0906' + u'\u092a' + u'\u0915' + u'\u093e' +" ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
                CheckinoutStatusEmpText.set("Please Enter Employee ID")
                SplibdleStatusText.set("Thank You, Checkout Successful")
                GPIO.output(machineStop, GPIO.LOW)
                with open('CheckInOut/EmpCheckInOutData.json','w') as f:
                  f.write("%s" % (""))
                  f.close()  
                #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                  #~ f.write("%s" % (""))
                  #~ f.close()
              else:
                EmpID=int(tempEmpID)
                print(EmpName)
                CheckinoutStatusEmpText.set(str(EmpName))
                print("Check In")
                EmpFlag=0
                #~ PartFlag=1
                keyButton=0
                PartandEmpactive=0
                MessageText.set("")
                #~ MessageText.set("Please Enter Route Code")
                #~ MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e'+" Item ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
                #~ CheckinoutStatusText.set("Please Enter Item Code")
                #~ root.unbind('<Key>')
                #~ root.bind('<Key>', InsertPart)
                CheckEmpInOutFlag=1
                multiEmpChar=""
                with open('CheckInOut/EmpCheckInOutData.json','w') as f:
                  f.write("%s" % (EmpID))
                  f.close()  
                #~ with open('CheckInOut/Partcheckinout.json','w') as f:
                  #~ f.write("%s" % (""))
                  #~ f.close()
##                GPIO.output(machineStop, GPIO.HIGH)


              NumberOfJobs=0 
              #~ PartID=0
              #~ print("PartID "+str(PartID))
##              SelectJobCount()  
              EmpCheckInOut_json = json.dumps([ob.__dict__ for ob in EmpCheckInOutList])
              
              with open('EmpCheckInOutData.json','w') as f:
                f.write("%s" % (EmpCheckInOut_json))
                f.close()  
              
           
            else:
              #~ MessageText.set("Please Enter Correct Employee ID")
              MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 5"  +  " " + u'\u0938' + u'\u0939' + u'\u0940'  + " " +   u'\u0905' + u'\u0915'+" " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
              print("Please Enter Correct Employee ID")
           
        else:
            #~ MessageText.set("Please enter 5 digit")
            MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 5"  +  " " + u'\u0938' + u'\u0939' + u'\u0940'  + " " +   u'\u0905' + u'\u0915'+" " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")

            #~ MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 51 No "+  " " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
            print("Please enter 5 digit")
            

        
    if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
        if len(multiEmpChar)<5:
            multiEmpChar=multiEmpChar+event.char
            CheckinoutStatusEmpText.set(str(multiEmpChar))
            print("len : "+ str(len(multiEmpChar)))

        else:
            #~ MessageText.set("Please enter 5 digit")
            MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 5"  +  " " + u'\u0938' + u'\u0939' + u'\u0940'  + " " +   u'\u0905' + u'\u0915'+" " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
              
            #~ MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 52 No "+  " " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
            print("Please enter 5 digit")

 
 








def SelectCheckInOut():
    global keyButton
    global PartKey
    global CheckinoutStatusEmpText
    global CheckEmpInOutFlag
    global MachineID
    global EmpID
    global EmpFlag
    global PartFlag
    global EmpName
    
    
    with open ('CheckInOut/EmpCheckInOutData.json', 'r') as myfile:
      tempempid=myfile.read()
      myfile.close()
      if tempempid!="":           
        with open ('EmployeeData.json', 'r') as myfile:
          position=myfile.read()
          myfile.close()
          if position!="":
            jsondata  = json.loads(position)
              
            for i in jsondata:
              if int(tempempid)==int(i['EmpID']):
                EmpID=int(i['EmpID'])
                EmpName=i['EmpName']
    print("EmpID "+str(EmpID))             
    if EmpID==0:
      #~ MessageText.set("Please Enter Employee ID")
      MessageText.set(" "u'\u0906' + u'\u092a' + u'\u0915' + u'\u093e' +" ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
      CheckinoutStatusEmpText.set("Please Enter Employee ID")
##      keyButton=1
##      PartKey=0
      CheckEmpInOutFlag=0
      root.unbind('<Key>')
      root.bind('<Key>', ChekInOut)  
      GPIO.output(machineStop, GPIO.LOW)  
    else:
##      EmpFlag=0
##      PartFlag=1        
      CheckEmpInOutFlag=1
      CheckinoutStatusEmpText.set(str(EmpName))
      GPIO.output(machineStop, GPIO.HIGH) 

SelectCheckInOut()






NumberOfJobs=0
TargetedJobs=0




def SelectPartCheckInOut():
    global keyButton
    global PartKey
    global CheckinoutStatusText
    global CheckEmpInOutFlag
    global MachineID
    global PartID
    global MessageText
    global TargetedJobs
    global PartName
    global Cavity
    StandardTime=""
    PartName=""
    ProcessName=""
    ProdName=""
    with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
      temppartid=myfile.read()
      myfile.close()
##      print("temppartid "+str(temppartid))
      if temppartid!="":
        #~ with open ('PartData.json', 'r') as myfile:
        with open ('PartDataall.json', 'r') as myfile:
          position=myfile.read()
          myfile.close()
          if position!="":
            jsondata  = json.loads(position)             
            for i in jsondata:
##              print("i['PartID'] "+str(i['PartID']))
              if int(temppartid)==int(i['ProdID']):
                PartID=int(i['ProdID'])
                PartName=i['ITEMNAME']
                ProcessName=i['PROCESS_NAME']
                ProdName=i['PROD_VER_NO']
                TargetedJobs=0  
                Cavity=1
                #~ print("Cavity here"+str(i['Cavity']))
                
    print("PartID "+str(PartID))
    if PartID==0:
      #~ MessageText.set("Please Enter Tool Code")        
      CheckinoutStatusText.set("Please Enter Item Code")  
      GPIO.output(machineStop, GPIO.LOW) 
    else:
      CheckEmpInOutFlag=1
      ProcessName=ProcessName.encode("UTF-8")
      CheckinoutStatusText.set(str(PartName))
      ProcessText.set(str(ProcessName)+" Ver:"+str(ProdName))      
      TargetedJobText.set("Target Qty: "+str(TargetedJobs))
      root.bind('<KeyPress>', sleep)
      GPIO.output(machineStop, GPIO.HIGH) 

##try:
SelectPartCheckInOut()


ToolName=""


def SelectToolCheckInOut():
    global keyButton
    global ToolKey
    global CheckinoutStatusText1
    global CheckEmpInOutFlag
    global MachineID
    global ToolID
    global ToolName
    global StandardTime
    global ToolFlag
    global ToolCode
     
    
    if MachineID== 0:
        MachineID=SelectMachineID()
    with open ('CheckInOut/Toolcheckinout.json', 'r') as myfile:
      temptoolid=myfile.read()
      myfile.close()
 
      if temptoolid!="":
        with open ('ToolData.json', 'r') as myfile:
          position=myfile.read()
          myfile.close()
          if position!="":
            jsondata  = json.loads(position)             
            for i in jsondata:
 
              if int(temptoolid)==int(i['ToolID']):
                ToolID=int(i['ToolID'])
                ToolName=i['ToolName']
                ToolCode=i['ToolCode']
##                StandardTime=i['StandardTime']
    print("ToolName "+str(ToolName))
    if ToolName==0:
      CheckEmpInOutFlag=0
      ToolFlag=1
##      StandardTime=""
      ToolName=""
##      MessageText.set("Please Press + to check in")
      CheckinoutStatusText1.set("Please Enter Tool Code")
      GPIO.output(machineStop, GPIO.HIGH)
 
         
    else:
      ToolFlag=0
      CheckEmpInOutFlag=1
      CheckinoutStatusText1.set(str(ToolName))
##      GPIO.output(machineStop, GPIO.LOW)
      GPIO.output(machineStop, GPIO.HIGH)
      print("machineStop1 "+str(GPIO.input(machineStop)))

SelectToolCheckInOut()
 

if ToolID==0:
  CheckinoutStatusText1.set("Enter ToolID")


def settingmodeReapet(event):
    print(event.char)
    global  MachineStatusText
    global multiChar
    global PartKey
    global toolkey
    global CheckEmpInOutFlag
    global MachineID
    global PartID
    global MessageText
    global MachineOffFlag
    global PartandEmpactive
    global NumberOfJobs
    global TargetedJobs
    global ReasonActiveFlag
    global PartName
    global Settingkey  
    global ReasonCharText
    global ReasonMessageText
    global settingjobcount
    global settingmodeflag
    global MachineOffFlag
    global CheckinoutStatus
    
    if event.char=='0' or event.char=='1':
      if event.char=='0':
        SplibdleStatusText.set("")
        settingjobcount=0
        settingmodeflag=0
        GPIO.output(machineStop, GPIO.HIGH)
        Settingkey=0
        multiChar=""
        MessageText.set("")
        root.unbind('<Key>')
        root.bind("<Key>", sleep)
        PartandEmpactive=0
        
        
      else:
        settingjobcount=0
        settingmodeflag=1
        GPIO.output(machineStop, GPIO.HIGH)
        SplibdleStatusText.set("Setup mode On...\n Production will not register")
        MessageText.set("")
        root.unbind('<Key>')
        root.bind("<Key>", sleep)
        PartandEmpactive=0
        
      
    



def SelectJobCountonline():
  global MachineReasonMin
  global MachineID
  global PartID
  global NumberOfJobs
  global TargetedJobs
  
  if internet_on()== True:
    try:
      data = {'MachineID': int(MachineID),'PartID':PartID}
      print("Method data "+str(data))
      method="SelectJob"
      data=UrlCall(data,method)
      print("data"+str(data))
      if data!="Error":
        NumberOfJobs=int(data['JobCountList'][0]['NumberOfJobs'])
##        TargetedJobs=int(data['JobCountList'][0]['TargetedJob'])
##        JobDoneText.set("Production Qty: "+str(data['JobCountList'][0]['NumberOfJobs']))
##        TargetedJobText.set("Target Qty: "+str(data['JobCountList'][0]['TargetedJob']))
        print("TargetedJobs   " +str(TargetedJobs))
    except Exception:
      pass

#~ SelectJobCountonline()



def SelectJobCount():
  global MachineReasonMin
  global MachineID
  global PartID
  global NumberOfJobs
  global TargetedJobs
  global JobDoneText
  global settingmodeflag
  global settingjobcount 
  global Settingkey
  global ReasonCharText
  global ReasonMessageText
  global nojobflag
  global PartandEmpactive
  global Cavity
  tempJobcount=0

  #~ with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
    #~ PartID=myfile.read()
    #~ myfile.close()
  
  entries = os.listdir('JobCount/')
  FileList=[]
  JobCountList=[]
  print('PartID PartID' +str(PartID))
  for i in entries:
    x=i.split(".")
    if x[0]=="":
      os.remove('JobCount/'+str(x[0])+'.json')
    else:
      FileList.append(int(x[0]))
      with open ('JobCount/'+str(x[0])+'.json', 'r') as myfile:
        position=myfile.read()
        print('hi ')
        try:
        #~ if 1==1:     
          if position!="":
            jsondata  = json.loads(position)
            for i in jsondata:            
              #~ print('hi 2 ')  
              #~ print('hi 2 '+str(int(i['PartID']))) 
              #~ print('hi 2 '+str(PartID)) 
              if int(i['PartID'])==int(PartID):
                #~ print('hi 3 ')               
                tempJobcount=tempJobcount+int(i['Jobcount'])
        except Exception:
          pass
  print('tempJobcount' +str(tempJobcount))
  if settingmodeflag==1:
    tempJobcount=int(tempJobcount)+int(NumberOfJobs) 
    JobDoneText.set("Production Qty: "+str(tempJobcount))  
    if settingjobcount==10:
      GPIO.output(machineStop, GPIO.LOW)
      PartandEmpactive=1
      root.unbind('<Key>')
      root.bind("<Key>", settingmodeReapet)      
      MessageText.set("Setup ended Do you want to continue \n  Yes(1) No(0)")
      
      
     
  else:
    tempJobcount=int(tempJobcount)+int(NumberOfJobs) 
    JobDoneText.set("Production Qty: "+str(tempJobcount))
        


      
 

 
#~ SelectJobCount()

ItemCheckflag=0
ProcessCheckflag=0
SequenceCheckflag=0
ItemProdList=[]

PartList1=[] 
PartList2=[] 
PartList=[] 


RejectionJobChar=""
RejectionJobCount=0 
RejectionJobText=StringVar()  
RejectionJobText.set("")
confirmFlag=0
        
     
def LoadLocalReasonData(ReasonID):
  global MachineID
  global ReasonList
  global ReasonStartDateTime
  global CycleList
  global CycleID
  
  print("LoadLocalReasonData")
  print(ReasonID)
  entries = os.listdir('JobCount/')
  FileList=[]
  ReasonList=[]
  for i in entries:
    x=i.split(".")
    if x[0]=="":
      os.remove('JobCount/'+str(x[0])+'.json')
    else:
      FileList.append(int(x[0]))
     
  print("len FileList "+ str(len(FileList)))          
  if len(FileList)!=0:
    print("file "+ str(max(FileList)))
    if(os.path.exists('ReasonData/'+str(max(FileList))+'.json')):
      with open ('ReasonData/'+str(max(FileList))+'.json', 'r') as myfile:
        print("go to reason data") 
        position=myfile.read()
        if position!="":
          jsondata  = json.loads(position)
          
          for i in jsondata:
            if i['ReasonEndDateTime']=="":
             
             ReasonList.append(clsReason((i['CycleID']),ReasonID,i['ReasonStartDateTime'],time.strftime("%Y-%m-%d %H:%M:%S"),i['MachineID']))
             
            else:
              ReasonList.append(clsReason((i['CycleID']),(i['ReasonID']),i['ReasonStartDateTime'],i['ReasonEndDateTime'],i['MachineID']))
              
   
        
        Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
        print("First Reason Save After Job Count File "+str(Reason_json))
        with open('ReasonData/'+str(max(FileList))+'.json','w') as f:
          f.write("%s" % (Reason_json))
          
    else:
      ReasonList.append(clsReason(1,ReasonID,"",time.strftime("%Y-%m-%d %H:%M:%S"),MachineID))      
      Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
      with open('ReasonData/'+str(max(FileList))+'.json','w') as f:
        f.write("%s" % (Reason_json))          
    
  else:
    with open ('ReasonData/TempReason.json', 'r') as myfile:
      position=myfile.read()
      if position!="":
        jsondata  = json.loads(position)
        ReasonList=[]
        for i in jsondata:
          if i['ReasonEndDateTime']=="":
            ReasonList.append(clsReason((i['CycleID']),ReasonID,i['ReasonStartDateTime'],time.strftime("%Y-%m-%d %H:%M:%S"),i['MachineID']))
          else:
            ReasonList.append(clsReason((i['CycleID']),(i['ReasonID']),i['ReasonStartDateTime'],i['ReasonEndDateTime'],i['MachineID']))
      
      else:
        ReasonList.append(clsReason(1,ReasonID,"",time.strftime("%Y-%m-%d %H:%M:%S"),MachineID))
      
      ReasonStartDateTime=time.strftime("%Y-%m-%d %H:%M:%S")
      Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
     
      with open('ReasonData/TempReason.json','w') as f:
        f.write("%s" % (Reason_json))        
        
         
ReasonConfirmFlag=0
ReasonID=0
ReasonFirst=0
ReasonName=""
reasonchar=""
ReasonMessageText
reasoncategory=""

def key(event):
    global MachineID
    global MachineStatusText
    global NetworkText
    global dataimeaddingminuts
    global MachineReasonMin
    global ReasonConfirmFlag
    global ReasonID
    global ReasonFirst
    global MessageText
    global ReasonName
    global SplibdleStatusText
    global ReasonStartDateTime
    global MachineOffFlag
    global ReasonActiveFlag
    global reasonchar
    global ReasonMessageText
    global nojobflag
    global PartID
    global EmpID
    global PartFlag
    global EmpFlag
    global PartandEmpactive
    global reasoncategory
    global startfromreasonenterflag
    global contioussignal
     
    
    if event.keysym=="BackSpace":
      reasonchar = reasonchar[:-1];
      ReasonMessageText.set(str(reasonchar)) 
      #~ MessageText.set("Please Enter The Reason")
      MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' + " "   +   u'\u0915'   + u'\u093e' + u'\u0930'  + u'\u0923' + " " + u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
      ReasonID=0
      ReasonFirst=0
      
    
      
    if  event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='0' :
        if len(reasonchar)<2:
          reasonchar=reasonchar+event.char
          reasoncategory=reasonchar
          
          
          print('reasoncategory' +str(reasoncategory))
          
          if int(reasonchar)>22 and int(reasonchar)!= 0:
            reasonchar = reasonchar[:-1];
          ReasonMessageText.set(str(reasonchar))
          print("len : "+ str(len(reasonchar)))
        else:
          MessageText.set("Please enter valid digit")
          print("Please enter valid digit")
        
        
        
        if event.char=='0' and ReasonFirst==1:
          #~ MessageText.set("Please Enter The Reason")
          MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' + " "   +   u'\u0915'   + u'\u093e' + u'\u0930'  + u'\u0923' + " "+ u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
          SplibdleStatusText.set("")
          
          ReasonID=0
          ReasonFirst=2
          ReasonConfirmFlag=0
          nojobflag=1
        elif event.char=='1' and ReasonFirst==1:
          ReasonConfirmFlag=1
          
        print("reasonchar "+str(reasonchar))
        if len(reasonchar)==2:
          
          if int(reasonchar)<=22 and int (reasonchar)!=0:
                 
            if ReasonFirst==0:
              ReasonFirst=1
              ReasonID=int(reasonchar)
              ReasonName=""
              with open ('ReasonListData.json', 'r') as myfile:
                position=myfile.read()
                if position!="":
                  jsondata  = json.loads(position)
                  for i in jsondata:
                    if i['ReasonID']==ReasonID:
                      ReasonName=i['ReasonName']
            
             
              print("ReasonName "+str(ReasonName))
              SplibdleStatusText.set("")
              SplibdleStatusText.set("Entered Reason: \n" +str(ReasonName))
              if contioussignal==1:
                contioussignal=0
         

        print("ReasonConfirmFlag "+str(ReasonConfirmFlag))
        print("ReasonID "+str(ReasonID))
        if MachineID== 0:
            MachineID=SelectMachineID()
        print(event.char)
       
        if ReasonConfirmFlag==1:
          LoadLocalReasonData(int(ReasonID))  
          ReasonConfirmFlag=0
          ReasonFirst=0
          ReasonID=0
          reasonchar=""
          MachineStatusText.set("Machine is now ON")
          MessageText.set("")
          ReasonMessageText.set("")
          SplibdleStatusText.set("Entered Reason: \n"+str(ReasonName))
          MachineReasonName=ReasonName
          print(ReasonName)
          root.unbind('<Key>')       
          #~ if reasoncategory=="01" or reasoncategory=="02" or reasoncategory=="03":
          if reasoncategory=="01" and 1==2:
            startfromreasonenterflag=1
            print("startfromreasonenterflag "+str(startfromreasonenterflag))
            print("startfromreasonenterflag "+str(startfromreasonenterflag))
            print("startfromreasonenterflag "+str(startfromreasonenterflag))
            
          

          root.bind("<KeyPress>", sleep)
          NetworkText.set("")
            
          print("Reason End")
          MachineOffFlag=0
          ReasonActiveFlag=0
          GPIO.output(machineStop, GPIO.HIGH)
          dataimeaddingminuts = datetime.now()
          dataimeaddingminuts = dataimeaddingminuts + timedelta(minutes = MachineReasonMin)
          ReasonStartDateTime=time.strftime("%Y-%m-%d %H:%M:%S")
          PartFlag=0
          EmpFlag=0
                      
          #~ if EmpID==0:
            #~ SelectCheckInOut()

          #~ if PartID==0:
            #~ SelectPartCheckInOut()
          #~ if PartID == 0:
            #~ PartandEmpactive=1
            #~ MessageText.set("Please Press + to checkin")
          with open('ReasonData/reasontime.json','w') as f:
            f.write("%s" % (time.strftime("%Y-%m-%d %H:%M:%S")))
          
          nojobflag=0
          ##call this if date time by operator
          #~ TestingDate()
          ## call this if Offlinemodecheck if server oc is there and comment above TestingDate()
          #~ Offlinemodecheck()
        else:
          if ReasonFirst==1:
            #~ MessageText.set("Do you want to contine \n Yes(1) or No(0)")
            MessageText.set(" "  u'\u0905'  +  u'\u0917'  +    u'\u0931'  +" ID "  +   u'\u0938' + u'\u093f' + u'\u0939'  + " "  + u'\u0939' + u'\u0947'   + " " +  u'\u0924' + u'\u094b'  +"  (1)"  + u'\u0935' + u'\u0931' + u'\u0928' + u'\u093e'  +"  (0)" + " " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
          else:
            ReasonFirst=0
       
## this code if pc connected source is given
def Offlinemodecheck():

    if internet_on()==False:
      try:
        #~ data = ""
        #~ method="SelectReason"
        #~ data=UrlCall(data,method)

        data =""
        method="SelectDateTime"
        print('method '+str(method))
        data=UrlCall2(data,method)
        print('method data '+str(data))        
        serverDatetime=data['SDateTime']
        print(serverDatetime)
        sudodate =subprocess.Popen(["sudo", "date", "-s", serverDatetime])
        sudodate.communicate()
        print('seted')
      except Exception:
        pass


def key2(event):
    global MachineID
    global MachineStatusText
    global NetworkText
    global dataimeaddingminuts
    global MachineReasonMin
    global ReasonConfirmFlag
    global ReasonID
    global ReasonFirst
    global MessageText
    global ReasonName
    global SplibdleStatusText
    global ReasonStartDateTime
    global MachineOffFlag
    global ReasonActiveFlag
    global reasonchar
    global ReasonMessageText
    global nojobflag
    global PartID
    global EmpID
    global PartFlag
    global EmpFlag
    global PartandEmpactive
    global dateset
    global offlinemodecheck
    
    
    if event.keysym=="BackSpace":
      reasonchar = reasonchar[:-1];
      ReasonMessageText.set(str(reasonchar)) 
      #~ MessageText.set("Please Enter The Reason")
      MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' + " "   +   u'\u0915'   + u'\u093e' + u'\u0930'  + u'\u0923' + " " + u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
      ReasonID=0
      ReasonFirst=0
      
      
      
    if  event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='0' :
        if len(reasonchar)<2:
          reasonchar=reasonchar+event.char
         
          if int(reasonchar)>20 and int(reasonchar)!= 0:
            reasonchar = reasonchar[:-1];
          ReasonMessageText.set(str(reasonchar))
          print("len : "+ str(len(reasonchar)))
        else:
          MessageText.set("Please enter valid digit")
          print("Please enter valid digit")
        
        
        
        if event.char=='0' and ReasonFirst==1:
          #~ MessageText.set("Please Enter The Reason")
          MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' + " "   +   u'\u0915'   + u'\u093e' + u'\u0930'  + u'\u0923' + " "+ u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
          SplibdleStatusText.set("")
          
          ReasonID=0
          ReasonFirst=2
          ReasonConfirmFlag=0
          nojobflag=1
        elif event.char=='1' and ReasonFirst==1:
          ReasonConfirmFlag=1
          
        print("reasonchar "+str(reasonchar))
        if len(reasonchar)==2:
          
          if int(reasonchar)<=20 and int (reasonchar)!=0:
                 
            if ReasonFirst==0:
              ReasonFirst=1
              ReasonID=int(reasonchar)
              ReasonName=""
              with open ('ReasonListData.json', 'r') as myfile:
                position=myfile.read()
                if position!="":
                  jsondata  = json.loads(position)
                  for i in jsondata:
                    if i['ReasonID']==ReasonID:
                      ReasonName=i['ReasonName']
            
             
              print("ReasonName "+str(ReasonName))
              SplibdleStatusText.set("")
              SplibdleStatusText.set("Entered Reason: \n" +str(ReasonName))
         

        print("ReasonConfirmFlag "+str(ReasonConfirmFlag))
        print("ReasonID "+str(ReasonID))
        if MachineID== 0:
            MachineID=SelectMachineID()
        print(event.char)
       
        if ReasonConfirmFlag==1:
          LoadLocalReasonData(int(ReasonID))  
          ReasonConfirmFlag=0
          ReasonFirst=0
          ReasonID=0
          reasonchar=""
          MachineStatusText.set("Machine is now ON")
          MessageText.set("")
          ReasonMessageText.set("")
          SplibdleStatusText.set("Entered Reason: \n"+str(ReasonName))
          MachineReasonName=ReasonName
          print(ReasonName)
          #~ root.unbind('<Key>')       

          #~ root.bind("<KeyPress>", sleep)
          NetworkText.set("")
            
          print("Reason End")
          MachineOffFlag=0
          ReasonActiveFlag=0
          GPIO.output(machineStop, GPIO.HIGH)
          dataimeaddingminuts = datetime.now()
          dataimeaddingminuts = dataimeaddingminuts + timedelta(minutes = MachineReasonMin)
          ReasonStartDateTime=time.strftime("%Y-%m-%d %H:%M:%S")
          PartFlag=0
          EmpFlag=0
                      
          #~ if EmpID==0:
            #~ SelectCheckInOut()

          #~ if PartID==0:
            #~ SelectPartCheckInOut()
          #~ if PartID == 0:
            #~ PartandEmpactive=1
            #~ MessageText.set("Please Press + to checkin")
          with open('ReasonData/reasontime.json','w') as f:
            f.write("%s" % (time.strftime("%Y-%m-%d %H:%M:%S")))
          nojobflag=0

          def datesetnow(event):
            global dateset
            print('ji kk')
            #~ print(event.keysym)
            #~ print('dfd')


            if  event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='0' or event.char=='-' : 
                #~ print(event.keysym)      
                if len(dateset)<19:
                  dateset=dateset+event.char
                  #~ if int(dateset)>22001212101010 and int(dateset)!= 0:
                    #~ dateset = dateset[:-1];
                  #~ ReasonMessageText.set(str(reasonchar))
                  print("len : "+ str(len(dateset)))
                  print("dateset : "+ str(dateset))
                  ToolMf5na3 = Label(rootdate,text=dateset,font=("arial", 15,"bold"),fg="black").place(x=120,y=100)

                  #~ root.unbind('<Key>')       
                  #~ root.bind("<KeyPress>", sleep)
                  

            if event.keysym=="KP_Enter":
                  print('Enter the dragon')
                  rootdate.destroy()
                  print('dateset ' +str(dateset))
                  serverDatetime='2023-03-26 10:48:03'
                  print('serverDatetime ' +str(serverDatetime))   
                  
                  dateyear=dateset[0:4]
                  print('dateyear '+str(dateyear))
                  datemonth=dateset[5:7]
                  print('dateday ' +str(datemonth))
                  dateday=dateset[8:10]
                  print('datemonth '+str(dateday))
                  
                  datehour=dateset[11:13]
                  print('datehour '+str(datehour))
                  datemin=dateset[14:16]
                  print('datemin ' +str(datemin))
                  datesecond=dateset[17:19]
                  print('datesecond '+str(datesecond))                  
                  completedattime=""
                  #~ completedattime=str(dateyear)
                  completedattime= str(dateyear) + "-" + str(datemonth) + "-" + str(dateday) + " " + str(datehour) + ":" +  str(datemin) + ":" +  str(datesecond)
                  print('completedattime' +str(completedattime))
                  #~ datetime_object = datetime.strptime(dateset, '%y%d%m%H%M%S')     
                  #~ print('datetime_object' +str(datetime_object))             
                  
                             
                  #~ sudodate =subprocess.Popen(["sudo", "date", "-s", serverDatetime])
                  sudodate =subprocess.Popen(["sudo", "date", "-s", completedattime])
                  sudodate.communicate()
                  print('seted')
                  #~ root.unbind('<Key>')       

                  #~ root.bind("<KeyPress>", sleep)



            if event.keysym=="BackSpace":
              dateset = dateset[:-1];
              ToolMf5na3 = Label(rootdate,text="                            ",font=("arial", 15,"bold"),fg="black").place(x=120,y=100)
              print('dateset' +str(dateset))
              ToolMf5na3 = Label(rootdate,text=dateset,font=("arial", 15,"bold"),fg="black").place(x=120,y=100)

            print(event.char)


          if internet_on ()== False and offlinemodecheck==1:
            offlinemodecheck=0
            #~ datesetnowLocal()
            print('net band aahe ')
            if 1==1:  
              rootdate = Tk()
              rootdate.title("Date Data")
              rootdate.geometry("500x600")
              ToolMf5na3 = Label(rootdate,text="Enter Date in YYYY-MM-DD-HH-MM-SS ",font=("arial", 15,"bold"),fg="red").place(x=80,y=40)

              #~ datesetnow()
              rootdate.bind('<Key>', datesetnow)

          else:
            offlinemodecheck=0

        else:
          if ReasonFirst==1:
            #~ MessageText.set("Do you want to contine \n Yes(1) or No(0)")
            MessageText.set(" "  u'\u0905'  +  u'\u0917'  +    u'\u0931'  +" ID "  +   u'\u0938' + u'\u093f' + u'\u0939'  + " "  + u'\u0939' + u'\u0947'   + " " +  u'\u0924' + u'\u094b'  +"  (1)"  + u'\u0935' + u'\u0931' + u'\u0928' + u'\u093e'  +"  (0)" + " " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
          else:
            ReasonFirst=0


       
##reader = SimpleMFRC522.SimpleMFRC522()

Nointernetflag=0
dateset=""

def TestingDate():
  global dateset
  global Nointernetflag
  global offlinemodecheck
  def datesetnow(event):
    global dateset
    print('ji kk')
    #~ print(event.keysym)
    #~ print('dfd')


    if  event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='0' or event.char=='-' : 
        #~ print(event.keysym)      
        if len(dateset)<19:
          dateset=dateset+event.char
          #~ if int(dateset)>22001212101010 and int(dateset)!= 0:
            #~ dateset = dateset[:-1];
          #~ ReasonMessageText.set(str(reasonchar))
          print("len : "+ str(len(dateset)))
          print("dateset : "+ str(dateset))
          ToolMf5na3 = Label(rootdate,text=dateset,font=("arial", 15,"bold"),fg="black").place(x=120,y=100)

          #~ root.unbind('<Key>')       
          #~ root.bind("<KeyPress>", sleep)
          

    if event.keysym=="KP_Enter":
          print('Enter the dragon')
          rootdate.destroy()
          print('dateset ' +str(dateset))
          serverDatetime='2023-03-26 10:48:03'
          print('serverDatetime ' +str(serverDatetime))   
          
          dateyear=dateset[0:4]
          print('dateyear '+str(dateyear))
          datemonth=dateset[5:7]
          print('dateday ' +str(datemonth))
          dateday=dateset[8:10]
          print('datemonth '+str(dateday))
          
          datehour=dateset[11:13]
          print('datehour '+str(datehour))
          datemin=dateset[14:16]
          print('datemin ' +str(datemin))
          datesecond=dateset[17:19]
          print('datesecond '+str(datesecond))                  
          completedattime=""
          #~ completedattime=str(dateyear)
          completedattime= str(dateyear) + "-" + str(datemonth) + "-" + str(dateday) + " " + str(datehour) + ":" +  str(datemin) + ":" +  str(datesecond)
          print('completedattime' +str(completedattime))
          #~ datetime_object = datetime.strptime(dateset, '%y%d%m%H%M%S')     
          #~ print('datetime_object' +str(datetime_object))             
          
                     
          #~ sudodate =subprocess.Popen(["sudo", "date", "-s", serverDatetime])
          sudodate =subprocess.Popen(["sudo", "date", "-s", completedattime])
          sudodate.communicate()
          print('seted')
          #~ root.unbind('<Key>')       

          #~ root.bind("<KeyPress>", sleep)



    if event.keysym=="BackSpace":
      dateset = dateset[:-1];
      ToolMf5na3 = Label(rootdate,text="                            ",font=("arial", 15,"bold"),fg="black").place(x=120,y=100)
      print('dateset' +str(dateset))
      ToolMf5na3 = Label(rootdate,text=dateset,font=("arial", 15,"bold"),fg="black").place(x=120,y=100)

    print(event.char)


  if internet_on ()== False and offlinemodecheck==1:
    offlinemodecheck=0
    #~ datesetnowLocal()
    print('net band aahe ')
    if 1==1:  
      rootdate = Tk()
      rootdate.title("Date Data")
      rootdate.geometry("500x600")
      ToolMf5na3 = Label(rootdate,text="Enter Date in YYYY-MM-DD-HH-MM-SS ",font=("arial", 15,"bold"),fg="red").place(x=80,y=40)

      #~ datesetnow()
      rootdate.bind('<Key>', datesetnow)

  else:
    offlinemodecheck=0


def datesetnowLocal(event):
  try:
  #~ if 1==1:  
    #~ data =""
    #~ method="SelectDateTime"
    #~ data=UrlCall(data,method)
    #~ serverDatetime=data['SDateTime']
    #~ print(serverDatetime)
    
    
    rootdate = Tk()
    rootdate.title("Date Data")
    rootdate.geometry("500x600")
    ToolMf5na3 = Label(rootdate,text="Enter Date in YYYYMMDDHHMMSS ",font=("arial", 15,"bold"),fg="red").place(x=120,y=340)

    if event.keysym=="KP_Enter":
      print('Enter the dragon')



    serverDatetime='2023-03-26 10:48:03'
    sudodate =subprocess.Popen(["sudo", "date", "-s", serverDatetime])
    sudodate.communicate()
    print('seted')
  except Exception:
    pass


def firstendsetup():
##here fo setupdata creation
      SetupdatauploadList=[]
      SetupdatauploadList.append(clsSetupdataupload(MachineID,""  , time.strftime("%Y-%m-%d %H:%M:%S") ))
      SetupdatauploadList_json = json.dumps([ob.__dict__ for ob in SetupdatauploadList])
      SetupdatauploadName=str(time.strftime("%Y%m%d%H%M%S"))
      with open('SetupDataUpload/'+SetupdatauploadName+'.json','w') as f:
        f.write("%s" % (SetupdatauploadList_json))
        print('file write Setup data upload List')
##end here                         

firstendsetup()

def settingmode(event):
    print(event.char)
    global  MachineStatusText
    global multiChar
    global PartKey
    global toolkey
    global CheckEmpInOutFlag
    global MachineID
    global PartID
    global MessageText
    global MachineOffFlag
    global PartandEmpactive
    global NumberOfJobs
    global TargetedJobs
    global ReasonActiveFlag
    global PartName
    global Settingkey  
    global ReasonCharText
    global ReasonMessageText
    global settingjobcount
    global settingmodeflag
    global MachineOffFlag
    global CheckinoutStatus
    global OnlysetupFlag
    global Nointernetflag
    global wlanMAC
    global multiChar
    global multiInspchar
    global Reworkstrat
    global Rework
    
    
    if event.keysym=="KP_Decimal":
      Response="0"
      with open ('SetupData/SetupStatus.json', 'r') as myfile:
        Response=myfile.read()
      if Response=="0":
        Settingkey=0
        GPIO.output(machineStop, GPIO.LOW)
        root.unbind('<Key>')
        root.bind("<KeyPress>", sleep)
        SplibdleStatusText.set("")
      else:
        root.unbind('<Key>')
        Settingkey=1
        multiChar=""
        SplibdleStatusText.set("Setup mode On..")
             
    if event.keysym=="BackSpace":
        multiChar = multiChar[:-1];
        ReasonMessageText.set(str(multiChar))

    
    if event.keysym=="KP_Enter":
        if len(multiChar)==4:
          if multiChar=="9999": 
            if settingmodeflag==1:
              SplibdleStatusText.set("")
              ReasonMessageText.set("")
              MessageText.set("")
              settingjobcount=0
              settingmodeflag=0
              OnlysetupFlag=0
              GPIO.output(machineStop, GPIO.HIGH)
              Settingkey=0
              multiChar=""
              root.unbind('<Key>')
              root.bind("<Key>", sleep)
              PartandEmpactive=0
              MachineOffFlag=0 
              dataimeaddingminuts = datetime.now()
              dataimeaddingminuts = dataimeaddingminuts + timedelta(minutes = MachineReasonMin) 
##here fo setupdata creation
              SetupdatauploadList=[]
              SetupdatauploadList.append(clsSetupdataupload(MachineID,""  , time.strftime("%Y-%m-%d %H:%M:%S") ))
              SetupdatauploadList_json = json.dumps([ob.__dict__ for ob in SetupdatauploadList])
              SetupdatauploadName=str(time.strftime("%Y%m%d%H%M%S"))
              with open('SetupDataUpload/'+SetupdatauploadName+'.json','w') as f:
                f.write("%s" % (SetupdatauploadList_json))
                print('file write Setup data upload List')
##end here                         

              
                           
            else:
              settingjobcount=0
              settingmodeflag=0
              PartCheckInOutList=[]
              SplibdleStatusText.set("Setup mode On...\n production will not be register")
             
              
              
              CheckEmpInOutFlag=0
              PartandEmpactive=1
              settingmodeflag=1
              #~ MessageText.set("Please Enter Tool Code")

              #~ PartKey=1
      
              #~ MessageText.set("Please Enter Tool Code")
              #~ CheckinoutStatusText.set("Please Enter Tool Code")




              
##              ReasonCharText.set("Setup mode On...")
              ReasonMessageText.set("")
              Settingkey=0
              MessageText.set("")
              GPIO.output(machineStop, GPIO.HIGH)
              #~ PartID=0
              multiChar=""
              MachineOffFlag=1
              root.unbind('<Key>')
              root.bind("<Key>", sleep)
##              SplibdleStatusText.set("Setup mode On...")      

      
##here fo setupdata creation
              SetupdatauploadList=[]
              SetupdatauploadList.append(clsSetupdataupload(MachineID , time.strftime("%Y-%m-%d %H:%M:%S") ,"" ))
              SetupdatauploadList_json = json.dumps([ob.__dict__ for ob in SetupdatauploadList])
              SetupdatauploadName=str(time.strftime("%Y%m%d%H%M%S"))
              with open('SetupDataUpload/'+SetupdatauploadName+'.json','w') as f:
                f.write("%s" % (SetupdatauploadList_json))
                print('file write Setup data upload List')
##end here                         


          elif multiChar=="2222" and Reworkstrat==0:
              #~ ReasonMessageText.set("Rework in Progress")
              ReasonMessageReworkText.set("Rework in Progress")
              
              MessageText.set("")
              Reworkstrat=1
              Rework=1
              multiChar=""
              Settingkey=0
              OnlysetupFlag=0
              PartandEmpactive=0
              root.unbind('<Key>')
              root.bind("<Key>", sleep)
              
          elif multiChar=="2222" and Reworkstrat==1:
              ReasonMessageText.set("")
              MessageText.set("")
              Reworkstrat=0
              Rework=0
              OnlysetupFlag=0
              multiChar=""
              Settingkey=0
              PartandEmpactive=0
              root.unbind('<Key>')
              root.bind("<Key>", sleep)              
          else:
            MessageText.set("Please Enter Correct ID")

        else:
          MessageText.set("Please Enter 4 Digit setup ID or Connected Code")
          print("Please Enter 4 Digit setup ID")
            
        if len(multiChar)==3:
        
          if multiChar=="112" or multiChar=="113" or multiChar=="114" or multiChar=="115" or multiChar=="116" or multiChar=="117" or multiChar=="118" or multiChar=="120" or multiChar=="121" or multiChar=="122" or multiChar=="125" or multiChar=="127" or multiChar=="128" or multiChar=="129" or multiChar=="130" or multiChar=="131" or multiChar=="132" or multiChar=="133" or multiChar=="134" or multiChar=="135" or multiChar=="136" or multiChar=="137" or multiChar=="138" or multiChar=="139" or multiChar=="140" or multiChar=="142" or multiChar=="143" or multiChar=="144" or multiChar=="145" : 
            if internet_on ()== True:
              Settingkey=0
              print("hi machinespare")
              MessageText.set(" Machine connecting  ")
              MachineID=multiChar
              SplibdleStatusText.set("")
              ReasonList=[]
              with open ('TempUpdate.json', 'r') as myfile:
                position=myfile.read()
                if position!="":
                  jsondata  = json.loads(position)
                  ReasonList=[]
                  for i in jsondata:
                      print("hi")
                      #~ ReasonList.append(clsUpdateMachine(i['MachineID'],Macaddre))
                      ReasonList.append(clsUpdateMachine(MachineID,Macaddre))
                      print("hi2")
                else:
                  ReasonList.append(clsUpdateMachine(MachineID,Macaddre))
                  print("hi3")
                
                ReasonStartDateTime=time.strftime("%Y-%m-%d %H:%M:%S")
                Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
               
                with open('TempUpdate.json','w') as f:
                  f.write("%s" % (Reason_json))  
                  MessageText.set("")
                  ReasonMessageText.set("")      

              
            else:
              Settingkey=0
              Nointernetflag=1
              MessageText.set("Please Connect to Internet and try again")              
            
            
    if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
        print("multiChar"+multiChar)
        if len(multiChar)<4 or len(multiChar)==3 :
            multiChar=multiChar+event.char
            ReasonMessageText.set(str(multiChar))
            print("len : "+ str(len(multiChar)))

        else:
            MessageText.set("Please Enter 4 Digit Setup ID Connected Code")
            print("Please Enter 4 Digit Setup ID")


def reworkversion(event):
    print(event.char)
    global MachineStatusText
    global multiChar
    global ReasonMessageText
    global MessageText
    global stratprodver
    global multiInspchar
    global Reworkstrat
    global Rework
    global SerialNumber
    global selectedge
    global combinechar
    global edge
    print('edge '+str(edge))
    #~ combinechar
    GPIO.output(machineStop, GPIO.HIGH)
    print('combinechar charpro charpro '+str(combinechar))        
    if event.keysym=="BackSpace":
        multiChar = multiChar[:-1];
        ReasonMessageText.set(str(multiChar))


    MessageText.set("Press '01' For Production or '02' For Rework")

    if event.char=='0' or event.char=='1' or event.char=='2':
        print("multiChar"+multiChar)
        if len(multiChar)<2 :
            multiChar=multiChar+event.char
            ReasonMessageText.set(str(multiChar))
            print("len : "+ str(len(multiChar)))
        print(' ToolID reworkversion'+str(ToolID) )
        if multiChar=='01' :
            ReasonMessageText.set(str(multiChar))
            print("len 01: "+ str(len(multiChar)))
            ReasonMessageText.set("")
            MessageText.set("")
            Reworkstrat=0
            Rework=0
            OnlysetupFlag=0
            multiChar=""
            Settingkey=0
            PartandEmpactive=0
            stratprodver=0
            root.unbind('<Key>')
            root.bind("<Key>", sleep)      
            #~ toolstartend()
            
        if multiChar=='02' :
            ReasonMessageText.set(str(multiChar))
            print("len 02: "+ str(len(multiChar)))
            #~ ReasonMessageText.set("Rework in Progress")
            ReasonMessageReworkText.set("Rework in Progress")
            with open ('Reworkon.json', 'w') as f:
              Reworktemp=1
              f.write("%s" % (Reworktemp))
              f.close()

            MessageText.set("")
            Reworkstrat=1
            Rework=1
            stratprodver=0
            multiChar=""
            Settingkey=0
            OnlysetupFlag=0
            PartandEmpactive=0
            root.unbind('<Key>')
            root.bind("<Key>", sleep)
            #~ toolstartend()

        #~ else:
            #~ MessageText.set("Please Enter 4 Digit Setup ID Connected Code")
            #~ print("Please Enter 4 Digit Setup ID")

    #~ if event.char=='1':
      #~ print("multiChar q"+multiChar)
      #~ if len(multiChar)<2 :
        #~ multiChar=multiChar+event.char
        #~ ReasonMessageText.set(str(multiChar))
        #~ print("len : "+ str(len(multiChar)))
        



def CycleCheck():
    global MachineID
    global SpindleList
    if MachineID== 0:
        MachineID=SelectMachineID()
    if internet_on()== True:
      json_string = json.dumps([ob.__dict__ for ob in SpindleList])
      splistreplace=json_string.replace('"', "'")
      SpindleList=[]
      data = {'MachineID': MachineID,'spindlelist':splistreplace}
      method="CycleEnd"
      UrlCall(data,method)

 

 
 
def Inspectionmode(event):
  global InspectionFlag
  global Inspectionkey
  global EmpID
  global MachineID
  global ReasonMessageText
  global multiChar
  global multiInspchar
  global ReasonMessageText
  global SplibdleStatusText
  print(event.char)
  global MachineStatusText
  global multiEmpChar
  global keyButton
  global PartKey
  global MachineID
  global EmpID
  global MessageText
  global SplibdleStatusText
  global CheckEmpInOutFlag
  global PartID
  global EmpName
  global nojobflag
  global PartandEmpactive
  global InspectionList
  global InspEmpID
  global OnlysetupFlag
  global Inspectionkey
  if event.keysym=="KP_Decimal":
  

      Inspectionkey=0
      multiInspchar=""
      MessageText.set("") 
      root.unbind('<Key>') 
      root.bind('<Key>', sleep)  
      ReasonMessageText.set("")



  if event.keysym=="BackSpace":
    multiInspchar = multiInspchar[:-1];
    ReasonMessageText.set(str(multiInspchar))

  
  if event.keysym=="KP_Enter":
    if len(multiInspchar)==5:
      print(multiInspchar)
      if MachineID== 0:
        MachineID=SelectMachineID()
      print(multiInspchar)
      ReasonMessageText.set(str(multiInspchar))

      #~ print("LoadLocalChekInOutData")
      tempEmpID=0
      tempEmpFlag=0
      InspectionList=[]
      InspEmpID=0
      InspEmpName=""
     
      with open ('EmployeeData.json', 'r') as myfile:
        position=myfile.read()
        myfile.close()
        if position!="":
          jsondata  = json.loads(position)
          InspectionList=[]
          for i in jsondata:
            if str(multiInspchar)==i['EmpCode']:
              try:
                tempEmpID=int(i['EmpID'])
              except Exception:
                pass
              InspEmpName=i['EmpName']
              print("tempEmpID "+str(tempEmpID))
              print(EmpName)        
              InspEmpID=tempEmpID
              print("InspEmpID"+str(tempEmpID))
      if InspEmpID!=0:  
                
        InspectionList.append(clsInspection(PartID,InspEmpID,MachineID,time.strftime("%Y-%m-%d %H:%M:%S")))
              
    
        Inspection_json = json.dumps([ob.__dict__ for ob in InspectionList])
      
      
      
        InspectionName=str(time.strftime("%Y%m%d%H%M"))   
        
             
        with open('Inspection/'+InspectionName+'.json','w') as f:
          f.write("%s" % (Inspection_json))
        ReasonMessageText.set("")
        MessageText.set("")
        multiInspchar=""
        Inspectionkey=0
        root.unbind('<Key>')
        root.bind("<Key>", sleep)
          
      else:
        MessageText.set("Please enter Correct digit")
        print("Please enter Correct digit")          
          
          
          
    else:
      MessageText.set("Please Enter Correct Insp ID")
      print("Please Enter Correct Insp ID")
           
    

  if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
    if len(multiInspchar)<5:
      multiInspchar=multiInspchar+event.char
      ReasonMessageText.set(str(multiInspchar))
      print("len : "+ str(len(multiInspchar)))

    else:
      MessageText.set("Please enter Inspection ID")
      print("Please enter 5 digit")
  

def Reworkcal(event):
  global multiChar
  global multiInspchar
  global Reworkstrat
  global Rework

  if event.keysym=="BackSpace":
    multiInspchar = multiInspchar[:-1];
    ReasonMessageText.set(str(multiInspchar))

  if event.keysym=="KP_Enter":
    
    if len(multiInspchar)==4:
      if multiInspchar=="2222":
        print('hi') 
        MessageText.set("")
        ReasonMessageText.set("Rework in Progress")
        Reworkstrat=1
        Rework=1
          
      else:
        MessageText.set("Enter Correct ID")
        print("Enter Correct ID")

  
  if event.char=='0' or event.char=='1' or event.char=='2' or event.char=='3' or event.char=='4' or event.char=='5' or event.char=='6' or event.char=='7' or event.char=='8' or event.char=='9' or event.char=='9' :
    if len(multiInspchar)<2:
      multiInspchar=multiInspchar+event.char
      ReasonMessageText.set(str(multiInspchar))
      print("len : "+ str(len(multiInspchar)))

    else:
      MessageText.set("Please enter 2 digit ID")
      print("Please enter 2 digit")

def ReworkorSetcheck():
  global ReworkorSet
  global ReworkorSetFlag 
  
  if  event.char=='1' or event.char=='2' or event.char=='3':
    if event.char=='1':
      MessageText.set("Enter Setup Code for Press'1'")
      root.unbind('<Key>')  
      root.bind('<Key>', settingmode)
        
    if event.char=='2':
      MessageText.set("Enter Setup Code for Press'2'")
      root.unbind('<Key>')  
      root.bind('<Key>', settingmode2)
    
    if event.char=='3':
      MessageText.set("Enter Setup Code for Press'3'")
      root.unbind('<Key>')  
      root.bind('<Key>', settingmode3)
  




ReasonStartDateTime=time.strftime("%Y-%m-%d %H:%M:%S")
with open('ReasonData/reasontime.json', 'r') as myfile:
  position = myfile.read()
  if position!="":
    ReasonStartDateTime = position
 
TimeNetCheck = datetime.now()
TimeNetMsg = datetime.now()          
PartActiveFlag=0
EmpActiveFlag=0
ReasonActiveFlag=0
TimeNetCheck = datetime.now()
TimeNetMsg = datetime.now()          
PartActiveFlag=0
PartActiveFlag2=0
PartActiveFlag3=0
EmpActiveFlag=0
EmpActiveFlag2=0
EmpActiveFlag3=0
ReasonActiveFlag=0
SettingActiveFlag=0
powerflag=0
ToolActiveFlag=1
contioussignal=0
stratprodver=0
def worker():
  global MachineID
  global CycleOnFalg
  global CycleOffFalg
  global spindleOnOffFlag
  global Reasonfalg
  global MachineOffFlag
  global dataimeaddingminuts
  global SpindleList
  global spindleStartDateTime
  global CheckinOutFlag
  global dataimeCheck
  global ChecinOut
  global MachineReasonMin
  global MachineTimeFlag
  global keyButton
  global PartKey
  global datetimeLastUpdate
  global CycleOnOffFalg
  global CheckEmpInOutFlag
  global EmpID
  global PartID
  global TimeNetCheck
  global TimeNetMsg
  global JobCountFalg
  global PartandEmpactive
  global SplibdleStatusText
  global ReasonStartDateTime
  global PartActiveFlag
  global EmpActiveFlag
  global shiftend1
  global shiftend2
  global ReasonActiveFlag
  global Settingkey
  global SettingActiveFlag
  global ReasonActiveFlag
  global settingjobcount
  global nojobflag
  global datetimeLastUpdate2
  global settingmodeflag
  global powerflag
  global Inspectionkey
  global InspectionFlag
  global OnlysetupFlag
  global Cavity
  global ToolActiveFlag
  global ToolID
  global clearflag
  global onceenterflag
  global combinechar
  global combinetoolchart
  global explanation21
  global forprocessc
  global ReworkFlag
  global ReworkstartFlag
  global Reworkstrat
  global ReworkorSet
  global ReworkorSetFlag
  global stratprodver
  global blokitemwin
  global edge
  global SerialNumber
  global selectedge
  global toolchar
  global passtoolchar
  global contioussignal
  
##    print("machineStop "+str(GPIO.input(machineStop)))
  

          
  while True:
    #~ print('here in the blockwin ' +str(blokitemwin))
    #~ print('edge in the edge ' +str(edge))
    #~ print("ToolID  " +str(ToolID))
    #~ print("PartID  " +str(PartID))
    #~ print("onceenterflag  " +str(onceenterflag))
    try:
    #~ if 1==1:    
      time.sleep(0.01)
  ##    print("machineStop "+str(GPIO.input(machineStop)))
      #~ print("PartKey "+str(PartKey)) 
      #~ print("OnlysetupFlag "+str(OnlysetupFlag)) 

      #~ try:
        
        #~ if ToolID!=0:
              #~ with open ('CheckInOut/Toolcheckinout.json', 'r') as myfile:
                #~ ToolID=myfile.read()
                #~ myfile.close()

        #~ if PartID!=0:
              #~ with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
                #~ PartID=myfile.read()
                #~ myfile.close()


      #~ except Exception:
        #~ pass


      #~ print('toolchar ' +str(toolchar))
      #~ print('passtoolchar ' +str(passtoolchar))
      if ToolFlag==1:          
        if ToolActiveFlag==1:
          ToolActiveFlag=0
          PartandEmpactive=1
          #~ MessageText.set("Please Enter Tool Code")
          MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e'+" Tool ID "  +   u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
         
          root.unbind('<Key>')
          root.bind('<Key>', InsertTool)
          GPIO.output(machineStop, GPIO.LOW)
##            print("InsertPart ")
      else:

        if ToolActiveFlag==0:
          ToolActiveFlag=1


          
      
      if keyButton==1:
        if EmpActiveFlag==0:
          EmpActiveFlag=1

          print("Emp CheckOut ")
          root.unbind('<Key>')
          PartandEmpactive=1
          root.bind('<Key>', ChekInOut)
          GPIO.output(machineStop, GPIO.LOW)
      else:
        EmpActiveFlag=0
        
        
    
      if PartKey==1 and keyButton==0: 
        if PartActiveFlag==0:
          PartActiveFlag=1
          PartandEmpactive=1
          root.unbind('<Key>')
          root.bind('<Key>', InsertPart)
          GPIO.output(machineStop, GPIO.LOW)
          
          print("InsertPart")
      else:
        PartActiveFlag=0
      
 
      #~ print(" keyButton "+str(keyButton))  
      #~ print(" SettingActiveFlag "+str(SettingActiveFlag))  
      #~ print(" PartandEmpactive "+str(PartandEmpactive))  
      
            
      if Settingkey==1 and PartKey==0 and keyButton==0 : 
        if SettingActiveFlag==0:
          SettingActiveFlag=1
          PartandEmpactive=1
          root.unbind('<Key>')
          root.bind('<Key>', settingmode)
          GPIO.output(machineStop, GPIO.LOW)   
          #~ MessageText.set("Please Enter Setup Code")
          MessageText.set("Please Enter Code here")
  ##        ReasonMessageText.set("Please Enter Setting Code")
          
          
        else:
          SettingActiveFlag=0

      if Inspectionkey==1:
        if InspectionFlag==0:
          InspectionFlag=1
          root.unbind('<Key>')
          #~ print("hi insp")
          root.bind('<Key>', Inspectionmode)
          MessageText.set("Please Enter Inspection ID")
      else:
          InspectionFlag=0

      if stratprodver==1:
        if ReworkstartFlag==0:
          ReworkstartFlag=1
          root.unbind('<Key>')
          #~ print("hi insp home")
          root.bind('<Key>', reworkversion )
          MessageText.set("Press '01' For Production or '02' For Rework")
          #~ MessageText.set("Please Enter Inspection ID")
        else:
          ReworkstartFlag=0  
        

      #~ if ReworkFlag==1:
        #~ if ReworkstartFlag==0:
          #~ ReworkstartFlag=1
          #~ root.unbind('<Key>')
          #~ print("hi Rework")
          #~ root.bind('<Key>', Reworkcal)
          #~ MessageText.set("Please Enter Rework ID")
      #~ else:
        #~ ReworkstartFlag=0  

      #~ if ReworkorSet==1:
        #~ if ReworkorSetFlag==0:
          #~ ReworkorSetFlag=1
          #~ root.unbind('<Key>')
          #~ print("hi ReworkorSetcheck this is not not used")
          #~ root.bind('<Key>', ReworkorSetcheck)
          #~ MessageText.set("Please Enter Code  not not us")
      #~ else:
        #~ ReworkorSetFlag=0            

      #~ print(" Reasonfalg "+str(Reasonfalg))  
      #~ print(" JobCountFalg "+str(JobCountFalg))  
      #~ print(" PartandEmpactive "+str(PartandEmpactive)) 

      if GPIO.input(jobcountPin)==True:
        
        #~ if contioussignal==0:
          #~ contioussignal=1
          #~ signalwaittime = datetime.now() + timedelta (seconds=10)
          #~ print("signalwaittime "+str(signalwaittime))
        
        #~ print("current time "+str(datetime.now()))
        #~ print("signalwaittime "+str(signalwaittime))
        #~ if signalwaittime < datetime.now():
          #~ print('signal high here for')
          #~ SplibdleStatusText.set(" Clean the Sensor")
          #~ dataimeaddingminuts=signalwaittime
        
        
        #~ powerflag=1
        if JobCountFalg==0 and Reasonfalg==0 and PartandEmpactive==0:
          #~ print("Job Count")
         
          JobCountFalg=1
          entries = os.listdir('JobCount/')
          FileList=[]
          for i in entries:
            x=i.split(".")
            if x[0]=="":
              os.remove('JobCount/'+str(x[0])+'.json')
            else:
              FileList.append(int(x[0]))
          JobCountList=[]
          if len(FileList)!=0:
            date_time_str = str(max(FileList))
            date_time_obj = datetime.strptime(date_time_str, '%Y%m%d%H%M')
            date_time_obj = date_time_obj + timedelta(minutes = 15)
            current_time=datetime.now()
            if  current_time > date_time_obj:
              JobCountFileName=str(time.strftime("%Y%m%d%H%M"))
                   
              JobCountList.append(clsJobCount(PartID,1,time.strftime("%Y-%m-%d %H:%M:%S"),EmpID,1,settingmodeflag,ToolID,Rework,edge,passtoolchar))
              JobCount_json = json.dumps([ob.__dict__ for ob in JobCountList])
              with open('JobCount/'+JobCountFileName+'.json','w') as f:
                f.write("%s" % (JobCount_json))
            else:
              if len(FileList)!=0:
                if(os.path.exists('JobCount/'+str(max(FileList))+'.json')):
                  with open ('JobCount/'+str(max(FileList))+'.json', 'r') as myfile:
                    position=myfile.read()
                    
                    if position!="":
                      jsondata  = json.loads(position)
                      tempcount=jsondata[0]['Jobcount']
                      tempcount=tempcount+1
                      JobCountList.append(clsJobCount(PartID,tempcount,time.strftime("%Y-%m-%d %H:%M:%S"),EmpID,(len(JobCountList)+1),settingmodeflag,ToolID,Rework,edge))
                      JobCount_json = json.dumps([ob.__dict__ for ob in JobCountList])


                      #~ for i in jsondata:
                        #~ JobCountList.append(clsJobCount(i['PartID'],i['Jobcount'],i['JobDateTime'],i['EmpID'],i['jobid'],i['settingmodeflag'],i['toolID'],i['Rework'],i['edge'],i['SerialNumber']))
                      #~ JobCount_json = json.dumps([ob.__dict__ for ob in JobCountList])  
                      #~ JobCountList.append(clsJobCount(PartID,Cavity,time.strftime("%Y-%m-%d %H:%M:%S"),EmpID,(len(JobCountList)+1),settingmodeflag,ToolID,Rework,edge,passtoolchar))
                      #~ JobCount_json = json.dumps([ob.__dict__ for ob in JobCountList])

                      with open('JobCount/'+str(max(FileList))+'.json','w') as f:
                        f.write("%s" % (JobCount_json))
          else:
            JobCountFileName=str(time.strftime("%Y%m%d%H%M"))
            JobCountList.append(clsJobCount(PartID,Cavity,time.strftime("%Y-%m-%d %H:%M:%S"),EmpID,1,settingmodeflag,ToolID,Rework,edge,passtoolchar))
            JobCount_json = json.dumps([ob.__dict__ for ob in JobCountList])
            with open('JobCount/'+JobCountFileName+'.json','w') as f:
              f.write("%s" % (JobCount_json))
          if settingmodeflag==0:
            if PartKey==0 and keyButton==0:
              #~ print("clearing SplibdleStatusText")
              SplibdleStatusText.set("")
              ReasonStartDateTime=time.strftime("%Y-%m-%d %H:%M:%S")
              with open('ReasonData/reasontime.json','w') as f:
                f.write("%s" % (time.strftime("%Y-%m-%d %H:%M:%S")))
              MachineOffFlag=0 
              dataimeaddingminuts = datetime.now()
              dataimeaddingminuts = dataimeaddingminuts + timedelta(minutes = MachineReasonMin)
          else:
            MachineOffFlag=1
            settingjobcount=settingjobcount+1;
            #~ print("settingjobcount "+str(settingjobcount))
          #~ SelectJobCount()               
          currentjobupdate()               
          currentjob()
          time.sleep(0.9)
          
          
          
          
          

                           
      else:
        #~ if powerflag==1: 
          JobCountFalg=0
          contioussignal=0
       
        
      
          
  ##    print("PartandEmpactive"+str(PartandEmpactive))
      
      ##print("MachineOffFlag"+str(MachineOffFlag))
      if MachineOffFlag==1:
          dataimeaddingminuts = datetime.now()
          dataimeaddingminuts = dataimeaddingminuts + timedelta(minutes = MachineReasonMin)

   
      
      
      if MachineOffFlag==0 and PartandEmpactive==0 and ReasonStartDateTime!="":
          now = datetime.now()
          
          if dataimeaddingminuts<now: 
              Inspectionkey=0
              GPIO.output(machineStop, GPIO.LOW)
              
              if Reasonfalg==0:                
                  Reasonfalg=1
                  ReasonActiveFlag=1
                  print("local reason start")
                  entries = os.listdir('JobCount/')
                  FileList=[]
                  ReasonList=[]
                  for i in entries:
                    x=i.split(".")
                    if x[0]=="":
                      os.remove('JobCount/'+str(x[0])+'.json')
                    else:
                      FileList.append(int(x[0]))
                          
                  if len(FileList)!=0:
                    if(os.path.exists('ReasonData/'+str(max(FileList))+'.json')):
                      with open ('ReasonData/'+str(max(FileList))+'.json', 'r') as myfile:
                         position=myfile.read()
                         if position!="":
                           jsondata  = json.loads(position)
                           for i in jsondata:                          
                               ReasonList.append(clsReason((i['CycleID']),(i['ReasonID']),i['ReasonStartDateTime'],i['ReasonEndDateTime'],i['MachineID']))
   
                      JobCountList=[]
                      with open ('JobCount/'+str(max(FileList))+'.json', 'r') as myfile:
                        position=myfile.read()
                        if position!="":
                          jsondata  = json.loads(position)
                          for i in jsondata:
                            JobCountList.append(clsJobCount(i['PartID'],i['Jobcount'],i['JobDateTime'],i['EmpID'],i['jobid'],i['settingmodeflag'],i['Rework'],i['edge'],['SerialNumber']))
                            
                      ReasonList.append(clsReason(len(JobCountList),"",ReasonStartDateTime,"",MachineID))
                      Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
                      with open('ReasonData/'+str(max(FileList))+'.json','w') as f:
                        print("file write "+Reason_json)
                        f.write("%s" % (Reason_json))
  ##                    ReasonList=[]
                    else:
                      JobCountList=[]
                      with open ('JobCount/'+str(max(FileList))+'.json', 'r') as myfile:
                        position=myfile.read()
                        if position!="":
                          jsondata  = json.loads(position)
                          for i in jsondata:
                            JobCountList.append(clsJobCount(i['PartID'],i['Jobcount'],i['JobDateTime'],i['EmpID'],i['jobid'],i['settingmodeflag'],i['Rework'],i['edge'],i['SerialNumber']))
                            
                      ReasonList.append(clsReason(len(JobCountList),"",ReasonStartDateTime,"",MachineID))
                      Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
                      with open('ReasonData/'+str(max(FileList))+'.json','w') as f:
                        f.write("%s" % (Reason_json))
                  else:
                    with open ('ReasonData/TempReason.json', 'r') as myfile:
                      position=myfile.read()
                      if position!="":
                        jsondata  = json.loads(position)
                        ReasonList=[]
                        #~ print("TempReason"+str(jsondata))
                        for i in jsondata:
                          ReasonList.append(clsReason((i['CycleID']),i['ReasonID'],i['ReasonStartDateTime'],i['ReasonEndDateTime'],i['MachineID']))
                    ReasonList.append(clsReason(0,"",ReasonStartDateTime,"",MachineID))
                    Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
                    with open('ReasonData/TempReason.json','w') as f:
                      f.write("%s" % (Reason_json))
                  ReasonStartDateTime=""          
                  print("Reason Start")
                  MachineStatusText.set("Please Enter The Reason")
                  #~ MessageText.set("Please Enter The Reason")
                  MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' + " "   +   u'\u0915'   + u'\u093e' + u'\u0930'  + u'\u0923' + " " + u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
                  root.bind('<Key>', key)
                  nojobflag=1

             
                   
          else:
  ##            GPIO.output(machineStop, GPIO.HIGH)
              Reasonfalg=0
      now = datetime.now()
      itempresent=0
      temppartid=0
     ## print('MachineOffFlag '+str(MachineOffFlag))
      if MachineOffFlag==0:
        with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
          PartID=myfile.read()
          myfile.close()
        with open ('CheckInOut/EmpCheckInOutData.json', 'r') as myfile:
          tempEmpID=myfile.read()
          myfile.close()         
        with open ('PartDataall.json', 'r') as myfile:
          position=myfile.read()
          myfile.close()

        if position!=""  :
            jsondata  = json.loads(position) 
            temppartid=PartID
            if PartID=="0" or PartID=="" :
              temppartid=0                          
           ## print('temppartid  temppartid temppartid '+str(temppartid))  
            for i in jsondata:
              if int(temppartid)==int(i['ProdID']):
             ##   print("ProdID is present in the JSON data.")
                itempresent=1
                  
        if PartID=="0" or PartID=="" or tempEmpID=="0" or tempEmpID=="" or itempresent==0:
            print('part present 3' +str(PartID))
            SplibdleStatusText.set("Please Checkin Emp,Item,Process,Ver.")
            #~ GPIO.output(machineStop, GPIO.LOW)
      
      if datetimeLastUpdate2<now:
        if settingmodeflag==0 and clearflag==0:
          print("clearing SplibdleStatusTexttt")
          SplibdleStatusText.set("")
          #~ print("hi this is setup")
        datetimeLastUpdate2 = datetimeLastUpdate2+timedelta(seconds = 20)              
        print("Time is",str(datetimeLastUpdate2))   
    except Exception:
      pass   

def reasonstart():
  global MachineID
  global ReasonStartDateTime
  print("local reason start")
  entries = os.listdir('JobCount/')
  FileList = []
  ReasonList = []
  for i in entries:
    x = i.split(".")
    if x[0] == "":
      os.remove('JobCount/' + str(x[0]) + '.json')
    else:
      FileList.append(int(x[0]))
                        
  if len(FileList) != 0:
    if(os.path.exists('ReasonData/' + str(max(FileList)) + '.json')):
      with open('ReasonData/' + str(max(FileList)) + '.json', 'r') as myfile:
        position = myfile.read()
        if position != "":
          jsondata = json.loads(position)
          for i in jsondata:                          
              ReasonList.append(clsReason((i['CycleID']),(i['ReasonID']),i['ReasonStartDateTime'],i['ReasonEndDateTime'],i['MachineID']))
 
      JobCountList = []
      with open('JobCount/' + str(max(FileList)) + '.json', 'r') as myfile:
        position = myfile.read()
        if position != "":
          jsondata = json.loads(position)
          for i in jsondata:
            JobCountList.append(clsJobCount(i['PartID'],i['Jobcount'],i['JobDateTime'],i['EmpID'],i['jobid'],i['Rework'],i['edge'],i['SerialNumber']))
                          
      ReasonList.append(clsReason(len(JobCountList),"",ReasonStartDateTime,"",MachineID))
      Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
      with open('ReasonData/' + str(max(FileList)) + '.json','w') as f:
        print("file write " + Reason_json)
        f.write("%s" % (Reason_json))

    else: 
      JobCountList = []
      with open('JobCount/' + str(max(FileList)) + '.json', 'r') as myfile:
        position = myfile.read()
        if position != "":
          jsondata = json.loads(position)
          for i in jsondata:
            JobCountList.append(clsJobCount(i['PartID'],i['Jobcount'],i['JobDateTime'],i['EmpID'],i['jobid'],i['Rework'],i['edge'],i['SerialNumber']))
                          
      ReasonList.append(clsReason(len(JobCountList),"",ReasonStartDateTime,"",MachineID))
      Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
      with open('ReasonData/' + str(max(FileList)) + '.json','w') as f:
        f.write("%s" % (Reason_json))
  else:
    with open('ReasonData/TempReason.json', 'r') as myfile:
      position = myfile.read()
      if position != "":
        jsondata = json.loads(position)
        ReasonList = []
        print("TempReason" + str(jsondata))
        for i in jsondata:
          ReasonList.append(clsReason((i['CycleID']),i['ReasonID'],i['ReasonStartDateTime'],i['ReasonEndDateTime'],i['MachineID']))
    ReasonList.append(clsReason(0,"",ReasonStartDateTime,"",MachineID))
    Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
    with open('ReasonData/TempReason.json','w') as f:
      f.write("%s" % (Reason_json))

Currentjobhere=0

def currentjob():
  global Currentjobhere
  try:
  #~ if 1==1:  
   #~ with open ('Jobcounttemp.json', 'r') as myfile:
      #~ position=myfile.read()
      #~ myfile.close()
      #~ if position!="":
        #~ jsondata  = json.loads(position)             
        #~ for i in jsondata:
            #~ Currentjobhere=int(i['Job'])
            #~ print('here counts '+str(Currentjobhere))
      with open ('Jobcounttemp.json', 'r') as myfile:
        Currentjobhere=myfile.read()
        print('here counts '+str(Currentjobhere))
        JobDoneText.set("Production Qty: " +str(Currentjobhere))

        myfile.close()
     
  except Exception:
    pass    

currentjob()

def currentjobupdate():
  global Currentjobhere
  try:
  #~ if 1==1:  
    with open ('Jobcounttemp.json', 'r') as myfile:
      Currentjobhere=myfile.read()
      Currentjobhere=int(Currentjobhere)+1
      print('here counts '+str(Currentjobhere))
      myfile.close()
    with open ('Jobcounttemp.json', 'w') as f:
      f.write("%s" % (Currentjobhere))
      f.close()

  except Exception:
    pass    


stopaftershiftchange=0


def autocheckout():
  global shift1
  global shift2
  global Reasonfalg
  global EmpActiveFlag
  global stopaftershiftchange
  #~ global stopaftershift2change
  try:
  #~ if 1==1:
    now = datetime.now()
    print('now ' +str(now))
    with open ('shifttimedata.json', 'r') as myfile:
        position=myfile.read()
        myfile.close()
        if position!="":
          jsondata  = json.loads(position)
          shiftList=[]
          flagforloop=0
          for i in jsondata:
            flagforloop=flagforloop+1
            shiftList.append(clsshift(i['ToTime']))
            print('of shif' +str(jsondata))
            #~ print('i vale '+str(i))
            if flagforloop==1:
              shift1=i['ToTime']
            if flagforloop==2:
              shift2=i['ToTime']  
              
            #~ print("shift1 here from pranali and rajlaxcmi" +str(shift1))
            #~ print("shift2 here from pranali" +str(shift2))
            
            #~ date_time_obj = datetime.strptime(date_time_str, '%Y%m%d%H%M')
            #~ date_time_obj = date_time_obj + timedelta(minutes = 15)
            
    autocheckouttime=0        
    print('now last' +str(now))
    now = datetime.now()
    shiftdatetime1=datetime.strptime(time.strftime("%Y-%m-%d")+" "+shift1, "%Y-%m-%d %H:%M:%S")
    shiftdatetime11=shiftdatetime1 + timedelta(minutes = 1)
    shiftdatetime12=shiftdatetime1 + timedelta(minutes = 2)
    shiftdatetime13=shiftdatetime1 + timedelta(minutes = 3)
    shiftdatetime14=shiftdatetime1 + timedelta(minutes = 4)
    shiftdatetime15=shiftdatetime1 + timedelta(minutes = 5)
    shiftdatetime16=shiftdatetime1 + timedelta(minutes = 6)
    shiftdatetime17=shiftdatetime1 + timedelta(minutes = 7)
    print('shiftdatetime17 '+str(shiftdatetime17) )
    shiftdatetime18=shiftdatetime1 + timedelta(minutes = 8)
    shiftdatetime19=shiftdatetime1 + timedelta(minutes = 9)
    
    shiftdatetime2=datetime.strptime(time.strftime("%Y-%m-%d")+" "+shift2, "%Y-%m-%d %H:%M:%S")
    shiftdatetime21=shiftdatetime2 + timedelta(minutes = 1)
    shiftdatetime22=shiftdatetime2 + timedelta(minutes = 2)
    shiftdatetime23=shiftdatetime2 + timedelta(minutes = 3)
    shiftdatetime24=shiftdatetime2 + timedelta(minutes = 4)
    shiftdatetime25=shiftdatetime2 + timedelta(minutes = 5)
    shiftdatetime26=shiftdatetime2 + timedelta(minutes = 6)
    shiftdatetime27=shiftdatetime2 + timedelta(minutes = 7)
    shiftdatetime28=shiftdatetime2 + timedelta(minutes = 8)
    shiftdatetime29=shiftdatetime2 + timedelta(minutes = 9)
    
    print('stopaftershift1change '+str(stopaftershiftchange))
    #~ print('stopaftershift2change '+str(stopaftershift2change))
    #~ if shift1.strftime("%H:%M")==now.strftime("%H:%M") or shift2.strftime("%H:%M")==now.strftime("%H:%M"):

    if shiftdatetime1.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime2.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"):
      autocheckouttime=1

    if shiftdatetime11.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime21.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"):
      autocheckouttime=1

    if shiftdatetime12.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime22.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"): 
      autocheckouttime=1     

    if shiftdatetime13.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime23.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"):
      autocheckouttime=1

    if shiftdatetime14.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime24.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"):
      autocheckouttime=1

    if shiftdatetime15.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime25.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"): 
      autocheckouttime=1

    if shiftdatetime16.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime26.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"):
      autocheckouttime=1
 
    if shiftdatetime17.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime27.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"):
      autocheckouttime=1

    if shiftdatetime18.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime28.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"):
      autocheckouttime=1

    if shiftdatetime19.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M") or shiftdatetime29.strftime("%Y-%m-%d %H:%M")==now.strftime("%Y-%m-%d %H:%M"):
      autocheckouttime=1

    if  autocheckouttime==1:
        autocheckouttime=0
           #~ if stopaftershiftchange ==0:
        #~ stopaftershiftchange=1
        with open ('Jobcounttemp.json', 'w') as f:
          Currentjobheretemp=0
          f.write("%s" % (Currentjobheretemp))
          f.close()
        
        
        print('time at checkout '+str(now))
        print('it works')
        print('it works')
        #~ NowTime = now
        #~ print("qqqqqqqqqq" +str(NowTime))
        CheckinoutStatusEmpText.set("Please Enter Employee ID")
        JobDoneText.set("Production Qty: 0")
        MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" 8"  +  " " + u'\u0938' + u'\u0939' + u'\u0940'  + " " +   u'\u0905' + u'\u0915'+" " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
        #~ SelectJobCountonline()
        print('here after job count selection')
        root.unbind('<Key>')
        root.bind('<Key>', ChekInOut) 
        EmpActiveFlag=0
        Reasonfalg=0
        GPIO.output(machineStop, GPIO.LOW)   
            
  except Exception:
        pass



AutoChekOutFlag=1    
    
temppartcount=0
def my_service():    
    global CycleOnFalg
    global CycleOffFalg
    global spindleOnOffFlag
    global Reasonfalg
    global MachineOffFlag
    global dataimeaddingminuts
    global SpindleList
    global spindleStartDateTime
    global CheckinOutFlag
    global dataimeCheck
    global ChecinOut
    global MachineReasonMin
    global MachineTimeFlag
    global keyButton
    global PartKey
    global datetimeLastUpdate
    global CycleOnOffFalg
    global CheckEmpInOutFlag
    global EmpID
    global PartID
    global CycleStartDateTime
    global CycleList
    global ReasonList
    global ReasonStartDateTime
    global jsondata
    global spindleEndDateTime
    global CycleEndDateTime
    global JobCountFalg
    global MachineID
    global shiftend1
    global shiftend2
    global AutoChekOutFlag
    global PartandEmpactive
    global ReasonActiveFlag
    global datetimeLastUpdate2
    global temppartcount
    global NumberOfJobs
    global clearflag
    global edge
    while True:
      try:
      #~ if 1==1:  
       time.sleep(600)
       #~ time.sleep(1)
     #~ if 1==1:  
        
       #~ time.sleep(20) 
       now = datetime.now()
       #~ shiftdatetime1=datetime.strptime(time.strftime("%Y-%m-%d")+" "+shiftend1, "%Y-%m-%d %H:%M:%S")
       #~ shiftdatetime2=datetime.strptime(time.strftime("%Y-%m-%d")+" "+shiftend2, "%Y-%m-%d %H:%M:%S")
       

          
       autocheckout()   
       netonflagchecking=0   
       if internet_on ()== True:
         netonflagchecking=1
         #~ print ('net chalu bing')
       if netonflagchecking == 0 or 1==2:
         if internet_oncheckagain ()== True :
           #~ print ('net chalu bajajsonsapi')
           netonflagchecking=1

            
          

  
         
       #~ print('serviuc hi ')  
       #~ if internet_on ()== True:
       if netonflagchecking == 1:
          #~ MachineID=1
          ReasonList=[]             
          with open ('ReasonData/TempReason.json', 'r') as myfile:
            position=myfile.read()
            if position!="":
              jsondata  = json.loads(position)
              ReasonList=[]
              #~ print("TempReason"+str(jsondata))
              for i in jsondata:
                ReasonList.append(clsReason((i['CycleID']),i['ReasonID'],i['ReasonStartDateTime'],i['ReasonEndDateTime'],i['MachineID']))
                      
           
              Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])         
              data = {'MachineID': MachineID,'Reason_json':Reason_json.replace('"', "'")}  
              method="SaveReason"
              
              Response=UrlCall(data,method)
              print("Response "+str(Response))
              if Response!="Error":
                with open('ReasonData/TempReason.json','w') as f:
                  f.write("%s" % (""))
                  
         
              ReasonList=[]


          ReasonList=[]             
          with open ('TempUpdate.json', 'r') as myfile:
            position=myfile.read()
            if position!="":
              jsondata  = json.loads(position)
              ReasonList=[]
              print("TempReason devic amc and id"+str(jsondata))
              for i in jsondata:
                ReasonList.append(clsUpdateMachine(MachineID,Macaddre))
                      
           
              Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])   
              print("TempReason devic Reason_json "+str(Reason_json))      
              data = {'MachineID': MachineID,'Reason_json':Reason_json.replace('"', "'")}  
              method="SaveUpdateDevice"
              
              Response=UrlCall(data,method)
              print("Response "+str(Response))
              if Response!="Error":
                with open('TempUpdate.json','w') as f:
                  f.write("%s" % (""))
                  
              print("uploaded")

              ReasonList=[]





         
          with open ("SavingMode.json", 'r') as myfile:
            position=myfile.read()
            if position!="":
              data = {'MachineID': MachineID}
              method="MotorEndSavingMode"
              response=UrlCall(data,method)
              with open("SavingMode.json",'w') as f:
                f.write("%s" % (""))
                f.close()
           
          entries = os.listdir('JobCount/')
          FileList=[] 
          for i in entries:
            x=i.split(".")
            if x[0]=="":
                os.remove('JobCount/'+str(x[0])+'.json')
            else:
                FileList.append(int(x[0]))
          JobCountList=[]
          if len(FileList)!=0:
              temppartcount=0
              date_time_str = str(max(FileList))
              date_time_obj = datetime.strptime(date_time_str, '%Y%m%d%H%M')
              date_time_obj = date_time_obj + timedelta(minutes = 15)
              date_time_obj = date_time_obj + timedelta(seconds = 5) 
              current_time=datetime.now()  
                 
              if str(min(FileList))!=str(max(FileList)) or current_time > date_time_obj:
                if(os.path.exists('JobCount/'+str(min(FileList))+'.json')):
                  print('hi service')
                  with open ('JobCount/'+str(min(FileList))+'.json', 'r') as myfile:
                    print('hi service2')
                    position=myfile.read()
                    if position!="":
                      print('hi service3')
                      JobCountList=[]
                      jsondata  = json.loads(position)
                      for i in jsondata:
                        JobCountList.append(clsJobCount(i['PartID'],i['Jobcount'],i['JobDateTime'],i['EmpID'],i['jobid'],i['settingmodeflag'],i['toolID'],i['Rework'],i['edge'],i['SerialNumber']))
                        if str(i['PartID'])==PartID:   
                          print('hi service22')                   
                          temppartcount=temppartcount+int(i['Jobcount'])
                    else:
                      if(os.path.exists('JobCount/'+str(min(FileList))+'.json')):
                        os.remove('JobCount/'+str(min(FileList))+'.json')  
                  
                    JobCount_json = json.dumps([ob.__dict__ for ob in JobCountList])
                    print('JobCount_json JobCount_json'+str(JobCount_json))
                    ReasonList=[]
                    if(os.path.exists('ReasonData/'+str(min(FileList))+'.json')):
                      with open ('ReasonData/'+str(min(FileList))+'.json', 'r') as myfile:
                         position=myfile.read()
                         if position!="":
                           jsondata  = json.loads(position)
                           for i in jsondata:                          
                               ReasonList.append(clsReason((i['CycleID']),(i['ReasonID']),i['ReasonStartDateTime'],i['ReasonEndDateTime'],i['MachineID']))
                    Reason_json = json.dumps([ob.__dict__ for ob in ReasonList])
                    print('Reason_json Reason_json'+str(Reason_json))
                    #~ MachineID=1
                    data = {'MachineID': MachineID,'strjobcount': JobCount_json,'Reason_json': Reason_json}
                    print('data Reason_json'+str(data))
                    #~ method="JobInsertLocal"
                    method="JobInsertLocalEdgeserial"
                    Response=UrlCall(data,method)
                    
                    print('Str job'+str(JobCount_json))
                    print('Str job'+str(MachineID))
                    print('Reas job'+str(Reason_json))
                    if Response!="Error":
                      os.remove('JobCount/'+str(min(FileList))+'.json') 
                      #~ SelectJobCountonline()
                      #~ print("NumberOfJobs "+str(NumberOfJobs))
                      #~ NumberOfJobs=NumberOfJobs+temppartcount
                      #~ print("NumberOfJobs "+str(NumberOfJobs))
                      if(os.path.exists('ReasonData/'+str(min(FileList))+'.json')):
                        os.remove('ReasonData/'+str(min(FileList))+'.json')    
                      #~ SelectJobCountonline()

##11/05/2023

          entries = os.listdir('ToolData/')
          FileList=[] 
          for i in entries:
            x=i.split(".")
            if x[0]=="":
                os.remove('ToolData/'+str(x[0])+'.json')
            else:
                FileList.append(int(x[0]))
          ToolDataList=[]
          if len(FileList)!=0:
              temppartcount=0
              date_time_str = str(max(FileList))
              date_time_obj = datetime.strptime(date_time_str, '%Y%m%d%H%M%S')
              date_time_obj = date_time_obj + timedelta(minutes = 2)
              date_time_obj = date_time_obj + timedelta(seconds = 5) 
              current_time=datetime.now()  
                 
              #~ if str(min(FileList))!=str(max(FileList)) or current_time > date_time_obj:
              if 1==1 or current_time > date_time_obj:
                if(os.path.exists('ToolData/'+str(min(FileList))+'.json')):
                  with open ('ToolData/'+str(min(FileList))+'.json', 'r') as myfile:
                    print('hi ToolData')
                    position=myfile.read()
                    if position!="":
                      ToolDataList=[]
                      jsondata  = json.loads(position)
                      for i in jsondata:
                        #~ JobCountList.append(clsJobCount(i['PartID'],i['Jobcount'],i['JobDateTime'],i['EmpID'],i['jobid'],i['settingmodeflag'],i['toolID'],i['Rework'],i['edge'],i['SerialNumber']))
                        #~ ToolDataList.append(clsToolLife(PartID,ToolID,MachineID,EmpID,time.strftime("%Y-%m-%d %H:%M:%S"),time.strftime("%Y-%m-%d %H:%M:%S")))
                        ToolDataList.append(clsToolLife(i['ProdID'],i['ToolID'],i['MachineID'],i['EmpID'],i['StartDateTime'],i['EndDateTime'],i['SerialNumber'],i['selectedge']))
                      #~ ProdID=None,ToolID=None,MachineID=None,EmpID=None,StartDateTime=None,EndDateTime=None):        
                    else:
                      if(os.path.exists('ToolData/'+str(min(FileList))+'.json')):
                        os.remove('ToolData/'+str(min(FileList))+'.json')  
                  
                    ToolData_json = json.dumps([ob.__dict__ for ob in ToolDataList])
                    print('ToolDataList JobCount_json'+str(ToolData_json))

                    data = {'MachineID': MachineID,'toolCheckinCheckOut': ToolData_json}
                    print('data Reason_json'+str(data))
                    #~ method="JobInsertLocal"
                    method="ToolCheckInOutNew"
                    Response=UrlCall(data,method)
                    print('response '+str(Response))
                    if Response!="Error":
                      os.remove('ToolData/'+str(min(FileList))+'.json') 

##11/05/2023 end here

##Setup data upload
          entries = os.listdir('SetupDataUpload/')
          FileList=[] 
          for i in entries:
            x=i.split(".")
            if x[0]=="":
                os.remove('SetupDataUpload/'+str(x[0])+'.json')
            else:
                FileList.append(int(x[0]))
          ToolDataList=[]
          if len(FileList)!=0:
              temppartcount=0
              date_time_str = str(max(FileList))
              date_time_obj = datetime.strptime(date_time_str, '%Y%m%d%H%M%S')
              date_time_obj = date_time_obj + timedelta(minutes = 2)
              date_time_obj = date_time_obj + timedelta(seconds = 5) 
              current_time=datetime.now()  
                 
              #~ if str(min(FileList))!=str(max(FileList)) or current_time > date_time_obj:
              if 1==1 or current_time > date_time_obj:
                if(os.path.exists('SetupDataUpload/'+str(min(FileList))+'.json')):
                  with open ('SetupDataUpload/'+str(min(FileList))+'.json', 'r') as myfile:
                    print('hi SetupDataUpload')
                    position=myfile.read()
                    if position!="":
                      ToolDataList=[]
                      jsondata  = json.loads(position)
                      for i in jsondata:
                        ToolDataList.append(clsSetupdataupload(i['MachineID'],i['StartDateTime'],i['EndDateTime']))
                    else:
                      if(os.path.exists('SetupDataUpload/'+str(min(FileList))+'.json')):
                        os.remove('SetupDataUpload/'+str(min(FileList))+'.json')  
                  
                    ToolData_json = json.dumps([ob.__dict__ for ob in ToolDataList])
                    print('SetupDataUpload SetupDataUpload'+str(ToolData_json))

                    data = {'MachineID': MachineID,'SetupData': ToolData_json}
                    print('data ToolData_json '+str(ToolData_json))
                    print('data InsertSetup '+str(data))
                    #~ method="JobInsertLocal"
                    method="InsertSetup"
                    Response=UrlCall(data,method)
                    print('response '+str(Response))
                    if Response!="Error":
                      os.remove('SetupDataUpload/'+str(min(FileList))+'.json') 

##end

          
          EmpCheckInOutList=[]
          PartCheckInOutList=[]
          ToolCheckInOutList=[]
          with open ('EmpCheckInOutData.json', 'r') as myfile:
            position=myfile.read()
            if position!="":
              jsondata  = json.loads(position)
               
              for i in jsondata:
                EmpCheckInOutList.append(clsEmpCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],i['CheckInOutEndDateTime'],i['EmpID'],i['MachineID']))
               


          with open ('PartCheckInOutData.json', 'r') as myfile:
            position=myfile.read()
            if position!="":
              jsondata  = json.loads(position)
                
              for i in jsondata:
                PartCheckInOutList.append(clsPartCheckInOut((i['CheckInOutID']),i['CheckInOutStartDateTime'],i['CheckInOutEndDateTime'],i['PartID'],i['MachineID']))
               
          with open ('ToolCheckInOutData.json', 'r') as myfile:
            position=myfile.read()
            if position!="":
              jsondata  = json.loads(position)
              
              for i in jsondata:
                ToolCheckInOutList.append(clsToolCheckInOut((i['ToolInOutID']),i['CheckInOutStartDateTime'],i['CheckInOutEndDateTime'],i['ToolID'],i['MachineID']))


            
          if len(EmpCheckInOutList)!=0 or len(PartCheckInOutList)!=0 or len(ToolCheckInOutList)!=0:
            EmpCheckInOut_json = json.dumps([ob.__dict__ for ob in EmpCheckInOutList])
             
            PartCheckInOutList = json.dumps([ob.__dict__ for ob in PartCheckInOutList])
            ToolCheckInOutList = json.dumps([ob.__dict__ for ob in ToolCheckInOutList])
              
            data = {'MachineID': MachineID,'empCheckinCheckOut': EmpCheckInOut_json,'partCheckinCheckOut': PartCheckInOutList,'toolCheckinCheckOut': ToolCheckInOutList}
            method="SaveLocalCheckInOut"
            Response=UrlCall(data,method)
            if Response!="Error":
              with open('EmpCheckInOutData.json','w') as f:
                f.write("%s" % (""))
              with open('PartCheckInOutData.json','w') as f:
                f.write("%s" % (""))
                
              with open('ToolCheckInOutData.json','w') as f:
                f.write("%s" % (""))
                          
         
          
          
          
       
  ##       

          entries = os.listdir('Inspection/')
          FileList=[] 
          for i in entries:
            x=i.split(".")
            if x[0]=="":
                os.remove('Inspection/'+str(x[0])+'.json')
            else:
                FileList.append(int(x[0]))
          InspeList=[]
          if len(FileList)!=0:
             if(os.path.exists('Inspection/'+str(min(FileList))+'.json')):
                      with open ('Inspection/'+str(min(FileList))+'.json', 'r') as myfile:
                         position=myfile.read()
                         if position!="":
                           jsondata  = json.loads(position)
                           for i in jsondata:                          
                               InspeList.append(clsInspection((i['EmpID']),(i['MachineID']),i['PartID'],i['JobDateTime']))
             Inspection_json = json.dumps([ob.__dict__ for ob in InspeList])
             data = {'strinspectioncount': Inspection_json}
             print("Insp data"+str(data))
             method="inspectionInsertLocal"
             Response=UrlCall(data,method)
             if Response!="Error":
               os.remove('Inspection/'+str(min(FileList))+'.json') 
                
            
          
          now = datetime.now()       
          if datetimeLastUpdate<now:
            #~ Refresh()
            
            datetimeLastUpdate = datetimeLastUpdate+timedelta(minutes = 1)
            data = {'MachineID': MachineID}
            method="MachineLastUpdate"
            response=UrlCall(data,method)
            print("LastUpdate")
            SelectMachineOffTime()                        
          NetworkText.set("")
          #~ Refresh()
          itempresent=0
          temppartid=0
          print('MachineOffFlag '+str(MachineOffFlag))
          if MachineOffFlag==0:
            with open ('CheckInOut/Partcheckinout.json', 'r') as myfile:
              PartID=myfile.read()
              myfile.close()
            with open ('CheckInOut/EmpCheckInOutData.json', 'r') as myfile:
              tempEmpID=myfile.read()
              myfile.close()         
            with open ('PartDataall.json', 'r') as myfile:
              position=myfile.read()
              myfile.close()

            if position!=""  :
                jsondata  = json.loads(position) 
                temppartid=PartID
                if PartID=="0" or PartID=="" :
                  temppartid=0                          
                print('temppartid  temppartid temppartid '+str(temppartid))  
                for i in jsondata:
                  if int(temppartid)==int(i['ProdID']):
                    print("ProdID is present in the JSON data.")
                    itempresent=1
                      
            if PartID=="0" or PartID=="" or tempEmpID=="0" or tempEmpID=="" or itempresent==0:
                print('part present 3' +str(PartID))
                SplibdleStatusText.set("Please Checkin Emp,Item,Process,Ver.")
                CheckinoutStatusText.set("Please Select Item Code")
                GPIO.output(machineStop, GPIO.LOW)

          
       else:
         #~ NetworkText.set("Offline Mode ON")
         NetworkText.set("")
      except Exception:
        pass   













def reasoncheck():
  global MachineID
  global ReasonStartDateTime
  print("local reason Chevk")
  entries = os.listdir('JobCount/')
  FileList = []
  ReasonList = []
  for i in entries:
    x = i.split(".")
    if x[0] == "":
      os.remove('JobCount/' + str(x[0]) + '.json')
    else:
      FileList.append(int(x[0]))
                        
  if len(FileList) != 0:
    if(os.path.exists('ReasonData/' + str(max(FileList)) + '.json')):
      with open('ReasonData/' + str(max(FileList)) + '.json', 'r') as myfile:
        position = myfile.read()
        if position != "":
          jsondata = json.loads(position)
          for i in jsondata:
            if i['ReasonEndDateTime'] == "":
              return 1                                         
              
    else:
      return 0
      
      

    
     
  else:
    with open('ReasonData/TempReason.json', 'r') as myfile:
      position = myfile.read()
      if position != "":
        jsondata = json.loads(position)
        ReasonList = []
        print("TempReason" + str(jsondata))
        for i in jsondata:
          if i['ReasonEndDateTime'] == "":
            return 1

      else:
        return 0





def ReasonCheck():
  global MachineID
  global Reasonfalg
  global ReasonActiveFlag
  ReasonID = "0"
  ReasonActiveFlag = 1
  if MachineID == 0:
    MachineID = SelectMachineID()
  if internet_on() == True:
    ReasonF = reasoncheck()
    print("ReasonF " + str(ReasonF))  
    if ReasonF != 1:
      data = {'MachineID': MachineID}
      method = "CheckReason"
      Response = UrlCall(data,method)
      try:
        ReasonID = Response['OnReason'][0]['ID']
      except Exception:
        pass 
      if ReasonID != "0":
        GPIO.output(machineStop, GPIO.LOW)
        print("Reason Start")      
        MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' + " "   +   u'\u0915'   + u'\u093e' + u'\u0930'  + u'\u0923' + " " + u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
        #~ MessageText.set(" "  u'\u0905'  +  u'\u0917'  +    u'\u0931'  +" ID "  +   u'\u0938' + u'\u093f' + u'\u0939'  + " "  + u'\u0939' + u'\u0947'   + " " +  u'\u0924' + u'\u094b'  +"  (1)"  + u'\u0935' + u'\u0931' + u'\u0923' + u'\u093e'  +"  (0)" + " " + u'\u0926' + u'\u092c' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'  " ")
        root.bind('<Key>', key)
        Reasonfalg = 1
      else:
        reasonstart()
        GPIO.output(machineStop, GPIO.LOW)
        print("Reason Start")      
        MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' +" "   +   u'\u0915'   + u'\u093e' + u'\u0930'  + u'\u0923' +"  "  + u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
        root.bind('<Key>', key)
        Reasonfalg = 1
        
    else:
##      reasonstart()
      GPIO.output(machineStop, GPIO.LOW)
      print("Reason Start")      
      MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' + u'\u0971'   +   u'\u0915'   + u'\u093e' + u'\u0930'  + u'\u0923' + u'\u0971' + u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
      root.bind('<Key>', key)
      Reasonfalg = 1
        
  else:
    ReasonF = reasoncheck()
    print("ReasonF " + str(ReasonF))  
    if ReasonF != 1:
      reasonstart()  
    
    
    GPIO.output(machineStop, GPIO.LOW)
    print("Reason Start")      
    MessageText.set(" "u'\u0915' + u'\u0943'  + u'\u092a' + u'\u092f' + u'\u093e' + " "  +   u'\u0915'   + u'\u093e' + u'\u0930'  + u'\u0923' + u'\u0971' + u'\u092c' + u'\u0924' + u'\u093e' + u'\u0908' + u'\u092F' + u'\u0947' + u'\u097d'" ")
    root.bind('<Key>', key)
    Reasonfalg = 1


    








ReasonCheck()


def Flagclear():
  global Reasonfalg
  global PartActiveFlag
  global MessageText
  
  checkinmsg=MessageText.get()  
  if Reasonfalg==1:
    print("after wo")
    if checkinmsg=="":
      Reasonfalg=0
      PartandEmpactive=0
      ##GPIO.output(machineStop, GPIO.HIGH)
      
Flagclear()




t = threading.Thread(name='my_service', target=my_service)
w = threading.Thread(name='worker', target=worker)
 

w.start()
 
t.start()



        
    
root.title("Webeye")
##root.geometry("650x600")
root.attributes('-fullscreen', True)
#~ w, h = root.winfo_screenwidth(), root.winfo_screenheight()
#~ root.geometry("%dx%d+0+0" % (w, h))

Header = Label( root, text="WebEye IOT",font = "Helvetica 21 bold",width=100, height=1, fg="white", bg="blue")

toppadding = Label( root, width=100, height=1)
Network = Label( root,font = "Helvetica 18 bold italic",width=100, height=1,fg="red", textvariable=NetworkText)
CheckinoutStatusEmp = Label( root,font = "Helvetica 18 bold italic",width=100, height=1, textvariable=CheckinoutStatusEmpText)
CheckinoutStatus = Label( root,font = "Helvetica 18 bold italic",width=100, height=1, textvariable=CheckinoutStatusText)
##MachineStatus = Label( root, font = "Helvetica 20 bold italic",width=100, height=1,textvariable=MachineStatusText)

CycleStatus = Label( root,font = "Helvetica 18 bold italic",width=100, height=1, textvariable=CycleStatusText)

SpindleStatus = Label( root,font = "Helvetica 18 bold italic",width=100, height=2, textvariable=SplibdleStatusText)


MacAddress = Label( root,font = "Helvetica 18 bold italic",width=100, height=1, textvariable=MacAdressText)
Message = Label( root,font = "Helvetica 18 bold italic",width=100, height=2,fg="red", textvariable=MessageText)
JobDone = Label( root, font = "Helvetica 18 bold italic",width=100, height=1 ,textvariable=JobDoneText)
Targeted = Label( root, font = "Helvetica 18 bold italic",width=100, height=1 ,textvariable=TargetedJobText)
ReasonMessage = Label( root, font = "Helvetica 18 bold italic",width=100, height=1 ,textvariable=ReasonMessageText)
ReasonMessagerework = Label( root, font = "Helvetica 18 bold italic",width=100, height=1 ,textvariable=ReasonMessageReworkText)

##ReasonCharText = Label( root, font = "Helvetica 20 bold italic",width=100, height=1 ,textvariable=ReasonCharText)

ProcessMessage = Label( root, font = "Helvetica 18 bold italic",width=100, height=1 ,textvariable=ProcessText)
SequenceMessage = Label( root, font = "Helvetica 18 bold italic",width=100, height=1 ,textvariable=SequenceText)
CheckinoutStatus1 = Label( root,font = "Helvetica 18 bold italic",width=100, height=1, textvariable=CheckinoutStatusText1)
Header.pack()
##toppadding.pack(pady=10)
Network.pack()
CheckinoutStatusEmp.pack()
CheckinoutStatus.pack()
#~ CheckinoutStatus1.pack()
ProcessMessage.pack()
#~ SequenceMessage.pack()
##MachineStatus.pack()
#~ Targeted.pack()
JobDone.pack()
CycleStatus.pack()
SpindleStatus.pack()
ReasonMessage.pack()
ReasonMessagerework.pack()
Message.pack()
##ExtraMessageStatus.pack()
##MacAddress.pack()
 




 

# root.after(100, scanning)  # After 1 second, call scanning
root.mainloop()
        
    

