# The promontory runs west from the tall eastern donjon down to the harbor quarter.
EXTENSION=460
SEPT=(-635-EXTENSION,398)
PIT=(-510,851)
def longway(x):
 return x-EXTENSION*smooth(-238,-558,x)
def localx(x):
 return x+EXTENSION*smooth(-251,-1018,x)
def precinct(x,y):
 # Mirror and turn the castle so that the gardens face the inhabited peninsula,
 # the signal tower is to the north and the tall lancets face across the docks.
 return shift(0,14,x,-y,-.176)

def westcoast(x):
 origin=x;x=localx(x)
 return 18*sin((origin+650)/117)*smooth(-265,-488,origin)*smooth(-1020,-751,origin)+ 16+17*sin(x/108)+10*sin(x/57)+9*cos(x/192)-166*exp(-(x/202)**2)+39*exp(-((x+688)/185)**2)-87*exp(-((x+1200)/212)**2)
def coast(x):
 if x>-(1430+EXTENSION):return westcoast(x)
 u=max(0,-(1430+EXTENSION)-x)
 return westcoast(x)+smooth(0,620,u)*(-410-162*sin(u/139)-159*cos(u/486)-110*sin(u/55))
def east(y):return 154-198*smooth(141,406,y)*smooth(767,429,y)+(.27*y if y>0 else y*.26)+10*sin(y/66)+12*sin(y/119)+smooth(1080,1920,y)*(1040+360*sin(y/253)+170*sin(y/110))
def edge(x,y):
 a=y-coast(x);d=east(y)-x
 return .5*(a+d-sqrt((a-d)**2+23**2))
def gaussian(x,y,a,d,w,h):return exp(-(((x-a)/w)**2+((y-d)/h)**2))
def baseheight(x,y):
 # Three urban hills and the steep ramp leading toward the Keep.
 v=(9+52*gaussian(x,y,*SEPT,218,170)+65*gaussian(x,y,*PIT,192,202)
      +29*gaussian(x,y,-1360,701,317,238)+14*gaussian(x,y,-353,316,306,195)+9*gaussian(x,y,-691,233,238,201)
      +65*gaussian(x,y,35,3,245,155)+6*gaussian(x,y,27,-33,122,125)
      +2.3*sin(localx(x)/105+y/55)+1.45*sin(localx(x)/46-y/76)+4*smooth(0,390,y))
 # Visenya's Hill descends to the docks along the market street. 
 # A narrow ridge below the sanctuary supports the 90 steps.
 v+=20.66*gaussian(x,y,SEPT[0],239,105,105)
 if abs(x-SEPT[0])<54 and 220<y<354:
  tx=smooth(48,17,abs(x-SEPT[0]))*smooth(354,320,y)*smooth(220,241,y)
  bench=57.541+min(0.,(y-253)*.343)+max(0.,y-284-7.84*smooth(5.413,8.51,abs(x-SEPT[0])))*.318
  v=mix(v,min(v,bench),tx)
 # Cut a shallow seating bowl into Rhaenys’s Hill.
 if abs(x-PIT[0])<89 and abs(y-PIT[1])<83:
  t=smooth(1.161,.811,hypot((x-PIT[0])/74.,(y-PIT[1])/65.))
  v=min(v,mix(v,68.411,t))
 # Level cut-and-fill for the processional square.
 if -380<x<-210 and -42<y<121:
  ax,ay=shift(0,0,x,14-y,-.176)
  u=smooth(-357,-341,ax)*smooth(-256,-276,ax)*smooth(-20,-6,ay)*smooth(45,35,ay)
  v=mix(v,18.44+.16*sin(ay*.18),u)
 return v
def relief(x,y):
 a=max(-x-1670,y-1080,x-428)
 if a<0:return baseheight(x,y)
 f=fnoise(x*.00214,y*.00214,8,5)
 v=mix(baseheight(x,y),26+f*16+13*sin(x/281-y/196),smooth(0,320,a))
 l=gaussian(x,y,-3080,105,601,1610)+.64*gaussian(x,y,-1922,2114,1489,603)+.7*gaussian(x,y,-390,1900,1090,452)+.7*gaussian(x,y,1500,3174,1770,988)
 v+=l*(105+46*f)*smooth(90,472,a)
 v+=(114+72*f+53*sin(x/495)*sin(y/384))*smooth(720,2910,a)
 return v
def height(x,y):
 d=edge(x,y)
 return min(relief(x,y),d*mix(.82,2.21,gaussian(x,y,43,-65,295,222)))
def coastN(x,y):
 dp=edge(x+.45,y)-edge(x-.45,y);dq=edge(x,y+.45)-edge(x,y-.45)
 return atan2(-dq,-dp)
def citywest(y):
 return -1151-EXTENSION-94*sin(y/263)+110*smooth(693,1088,y)+37*sin(y/101)
def citynorth(x):
 return 1080+111*gaussian(x,0,-694,0,463,1)+109*gaussian(x,0,-1470,0,170,1)+69*sin(x/193)+36*sin(x/71)-121*smooth(-1115,-1709,x)-139*smooth(-270,399,x)
def cityeast(y):
 return east(y)-38-97*smooth(516,1053,y)
def inside_city(x,y,room=0):
 return x>citywest(y)+room and y<citynorth(x)-room and x<cityeast(y)-room and y>coast(x)+17+room
def castle_zone(x,y,gap=0):
 return (((x+47)/(213+gap))**2+((y-19)/(126+gap))**2)<1
def urban_weight(x,y):
 return smooth(-55,15,min(y-coast(x),x-citywest(y),citynorth(x)-y,cityeast(y)-x))
