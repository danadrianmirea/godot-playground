from PIL import Image,ImageDraw
import numpy as np,random,math
random.seed(12)
rng=np.random.default_rng(42)
w,h=4096,2400
a=np.zeros((h,w),np.float32)
for y in range(0,h,15):
 x=-random.randrange(120)
 while x<w:
  end=x+random.randrange(125,265)
  i,j=max(x,0),min(w,end)
  a[y:y+15,i:j]=random.gauss(0,7)+rng.normal(0,3,(15,1))+rng.normal(0,2,(15,j-i))
  a[y,i:j]-=20
  a[y:y+15,i]-=17
  x=end
im=Image.fromarray(np.clip(a[:,:,None]+[198,150,96],0,255).astype('uint8'))
d=ImageDraw.Draw(im)
def p(x,y):return round(w*(.5+x/34)),round(h*(.5+y/20))
ink='#f8eed3'
def line(points,c=ink,t=6):d.line([p(*pt) for pt in points],fill=c,width=t,joint='curve')
def arc(x,y,r,start=0,end=360,c=ink,t=6):d.arc([p(x-r,y-r),p(x+r,y+r)],start,end,c,t)
for x in [-9,-3,3,9]:line([(x,-4.5),(x,4.5)],'#295c73',5)
for y in [-4.5,4.5]:line([(-9,y),(9,y)],'#295c73',5)
for s in [-1,1]:
 for y in [-1,1]:line([(s*14,y*6.6),(s*11,y*6.6)])
 arc(s*12.425,0,6.75,102 if s>0 else -78,258 if s>0 else 78)
 arc(s*8.2,0,1.8)
 line([(14*s,-2.45),(8.2*s,-2.45),(8.2*s,2.45),(14*s,2.45)])
 arc(12.425*s,0,1.3,90 if s>0 else -90,270 if s>0 else 90)
 for x in [9,10,11,12]:
  for k in [-1,1]:line([(x*s,k*2.45),(x*s,k*2.59)])
line([(-14,-7.5),(14,-7.5),(14,7.5),(-14,7.5),(-14,-7.5)])
line([(0,-7.5),(0,7.5)])
arc(0,0,1.8)
im.save('source/maple.jpg',quality=94)
