from PIL import Image; import numpy as np, csv
im=np.asarray(Image.open('gr3.jpg').convert('RGB')).astype(int); a=(im.max(2)<120)
Y0,Y25=469.,967.; ppy=(Y25-Y0)/2500; print('7000 위치 예상',Y0+7000*ppy)
B={'Pinus':(311,2.52),'Quercus':(662,2.5),'Betula':(886,5.0),'Picea':(536,7.5),'Abies':(599,7.5)}
def bar(x0,y):
    r=a[y,x0+2:x0+230]; k=0
    while k<len(r) and r[k]: k+=1
    return k+2 if k else 0
# 시료 행: 참나무 막대가 있는 행 묶음
rows=[y for y in range(455,1870) if bar(662,y)>20 or bar(311,y)>20]; S=[]
for y in rows:
    if S and y-S[-1][-1]<=1: S[-1].append(y)
    else: S.append([y])
out=[]
for s in S:
    n=max(1,round(len(s)/3.2)); 
    for c in np.array_split(s,n):
        yc=c.mean(); age=(yc-Y0)/ppy; rr=range(int(c[0])-1,int(c[-1])+2); v={k:max((bar(x,y) for y in rr))/p for k,(x,p) in B.items()}; out.append((age,v))
print(len(out),'시료 행')
# 기준선 두께 보정: 막대가 없으면 0
R=[]
for age,v in out: R.append(dict(age=round(age),**{k:round(x if x*B[k][1]>2.5 else 0,1) for k,x in v.items()}))
w=csv.DictWriter(open('songjiho_digitized.csv','w'),R[0].keys()); w.writeheader(); w.writerows(R)
for lo,hi in ((2000,2500),(2500,3000),(3000,3500),(3500,4000),(4000,4520),(4520,5000),(5000,5600),(5600,6230),(6230,6840)):
    q=[r for r in R if lo<=r['age']<hi]; b=[r['Betula'] for r in q]; print(lo,hi,'시료',len(q),'자작 0.5% 이상',sum(x>=.5 for x in b),'평균 %.2f'%np.mean(b),'참나무 %.0f 소나무 %.0f'%(np.mean([r['Quercus'] for r in q]),np.mean([r['Pinus'] for r in q])),[r['Betula'] for r in q][:16])
T=[round(i*.1,1) for i in range(20,69)]; ob={t:[] for t in T}
for r in R:
    t=round(r['age']/1000,1)
    if t in ob: ob[t].append(r)
no=[t for t in T if not ob[t]]; print('시료 없는 시점',no)
pr={t:(np.mean([r['Betula'] for r in ob[t]]) if ob[t] else None) for t in T}
P=[t for t in T if pr[t] is not None]; bd=sum(pr[t]>=.5 for t in P); print('시료 있는 시점',len(P),'자작 출현',bd,'없음',len(P)-bd); print({t:round(pr[t],1) for t in P})
n=len(P); print('정적: 낙엽활엽 %d + 침엽 %d + 자작 %d = %d/%d (%.3f)'%(n,n,n-bd,3*n-bd,3*n,(3*n-bd)/3/n)); print('동적: %d/%d (%.3f)'%(2*n+bd,3*n,(2*n+bd)/3/n)); print('원래 한계 정적(침엽수 없음) %d'%(2*n-bd))
