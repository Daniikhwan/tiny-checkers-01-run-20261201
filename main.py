import json as j,os
from urllib.request import Request,urlopen as u
U=os.environ.get('MAKEFUN_ENV_URL','http://127.0.0.1:18080')
EV=0x0F0F0F0F;OD=0xF0F0F0F0;F0=0x01010101;F7=0x80808080;M32=0xFFFFFFFF
def NE(b):return((b&EV)<<4|(b&OD&~F7)<<5)&M32
def NW(b):return((b&EV&~F0)<<3|(b&OD)<<4)&M32
def SE(b):return((b&EV)>>4|(b&OD&~F7)>>3)&M32
def SW(b):return((b&EV&~F0)>>5|(b&OD)>>4)&M32
SH=(NE,NW,SE,SW)
F='abcdefgh'
QN=tuple(F[(i%4)*2+(i//4)%2]+str(i//4+1)for i in range(32))
CR=(0xF0000000,15)
MATE=100000
G=[0,0,2,4,7,11,16,0]
PM=[];PK=[]
for s in range(32):
 r,f=s//4,(s%4)*2+(s//4)%2
 m=G[r]
 if 2<=r<=5 and 2<=f<=5:m+=3
 if f==0 or f==7:m-=1
 if r==0:m+=8 if f in(2,6)else(4 if f==4 else 0)
 PM.append(m);PK.append(3*(min(f,7-f)+min(r,7-r))-6)
def TB(P):
 t=[]
 for k in range(4):
  t.append([sum(P[k*8+b]for b in range(8)if v>>b&1)for v in range(256)])
 return t
TBM,TBK=TB(PM),TB(PK)
TWM,TWK=TB([PM[31-i] for i in range(32)]),TB([PK[31-i] for i in range(32)])
def zs(x,T):return T[0][x&255]+T[1][x>>8&255]+T[2][x>>16&255]+T[3][x>>24&255]
def EVAL(B,W,K):
 a=B&~K;b=B&K;c=W&~K;d=W&K
 m=100*(a.bit_count()-c.bit_count())+130*(b.bit_count()-d.bit_count())
 n=(B|W).bit_count()
 s=m+zs(a,TBM)+zs(b,TBK)-zs(c,TWM)-zs(d,TWK)
 return s+m*(24-n)//96
def JP(s,o,e,k,d,i,p,c,v):
 q=1<<s;f=0
 for t in d:
  a=SH[t](q)&e
  if a:
   l=SH[t](a)&~o
   if l:
    x=l.bit_length()-1
    if not k and l&CR[i]:v.append((p+(x,),c|a))
    else:JP(x,o&~a,e&~a,k,d,i,p+(x,),c|a,v)
    f=1
 if not f and c:v.append((p,c))
def GN(B,W,K,i):
 u=B if i==0 else W;t=W if i==0 else B;o=B|W;v=[]
 m=u
 while m:
  l=m&-m;s=l.bit_length()-1;m^=l
  k=K>>s&1
  JP(s,o&~l,t,k,(0,1,2,3)if k else((0,1)if i==0 else(2,3)),i,(s,),0,v)
 if v:return v,1
 m=u
 while m:
  l=m&-m;s=l.bit_length()-1;m^=l
  k=K>>s&1
  for t in((0,1,2,3)if k else((0,1)if i==0 else(2,3))):
   x=SH[t](l)&~o
   if x:v.append(((s,x.bit_length()-1),0))
 return v,0
def MK(B,W,K,i,mv):
 p,c=mv;f,t=p[0],p[-1];w=K>>f&1;g=not w and bool((1<<t)&CR[i])
 if i==0:B2=B&~(1<<f)|(1<<t);W2=W&~c
 else:W2=W&~(1<<f)|(1<<t);B2=B&~c
 K2=K&~c
 if w:K2=K2&~(1<<f)|(1<<t)
 elif g:K2|=1<<t
 return B2,W2,K2
TT={};KL={};HI={};ND=[0];LIM=[10000]
def SR(B,W,K,i,d,a,b,y,q):
 ND[0]+=1
 if ND[0]>LIM[0]:raise Exception
 if q>=40:return 0
 v,c=GN(B,W,K,i)
 if not v:return -MATE+y
 if d<=0 and not c:
  e=EVAL(B,W,K);return e if i==0 else-e
 k=B|W<<32|K<<64|i<<96|q<<97
 t=TT.get(k);m=None
 if t:
  m=t[3]
  if t[0]>=d:
   _,g,s,x=t
   if g==0 or(g==1 and s>=b)or(g==2 and s<=a):return s
 def o(z):
  p,c=z;v=0
  if m and z==m:v+=100000
  if c:v+=1000+100*(c&~K).bit_count()+130*(c&K).bit_count()
  else:
   kl=KL.get(y)
   if kl and z in kl:v+=900
   if not(K>>p[0]&1)and(1<<p[-1])&CR[i]:v+=500
   v+=min(HI.get((p[0],p[-1]),0),300)
  return-v
 v.sort(key=o)
 r=-MATE-1;bm=v[0];a0=a
 for z in v:
  B2,W2,K2=MK(B,W,K,i,z)
  s=-SR(B2,W2,K2,i^1,d-1,-b,-a,y+1,0 if z[1] else q+1)
  if s>r:r=s;bm=z
  if s>a:a=s
  if a>=b:
   if not z[1]:
    kl=KL.get(y)
    if kl is None:KL[y]=[z,None]
    elif kl[0]!=z:kl[1]=kl[0];kl[0]=z
    k2=(z[0][0],z[0][-1]);HI[k2]=HI.get(k2,0)+d*d
   break
 g=0 if r>a0 and r<b else(1 if r>=b else 2)
 TT[k]=(d,g,r,bm)
 return r
def RT(B,W,K,i,q):
 v,c=GN(B,W,K,i)
 if len(v)==1:return v[0]
 ND[0]=0;TT.clear();b=v[0];d=1
 while d<=40:
  try:
   z=[]
   for mv in v:
    B2,W2,K2=MK(B,W,K,i,mv)
    z.append((-SR(B2,W2,K2,i^1,d-1,-MATE-1,MATE+1,1,0 if mv[1] else q+1),mv))
   z.sort(key=lambda x:-x[0]);b=z[0][1];d+=1
  except:break
 return b
def PT(a,b):
 r=Request(U+a,data=j.dumps(b).encode(),headers={'content-type':'application/json'})
 with u(r)as x:return j.load(x)
def PS(s):
 a=s.split();B=W=K=0
 for i,ch in enumerate(a[0]):
  if ch=='b':B|=1<<i
  elif ch=='B':B|=1<<i;K|=1<<i
  elif ch=='w':W|=1<<i
  elif ch=='W':W|=1<<i;K|=1<<i
 return B,W,K,0 if a[1]=='b' else 1,int(a[2])
while 1:
 g=PT('/game',{})
 if g.get('status')=='done':break
 while g.get('status')=='your_move':
  bb,ww,kk,sd,qt=PS(g['position'])
  mv=RT(bb,ww,kk,sd,qt)
  g=PT('/move',{'game':g['game'],'move':''.join(QN[s]for s in mv[0])})
