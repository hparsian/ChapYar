"""Reproduce the tiny boundary validator embedded in index.html."""
import numpy as np
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(42)
x=np.arange(-9,10)
data=[]
for label in [0,1]:
 for k in range(6000):
  c=rng.uniform(-2,2)
  width=rng.uniform(.25,1.9)
  a=rng.uniform(14,195)
  y=a/(1+np.exp((c-x)/width))
  if not label:
   if k%3==0: y=a*np.exp(-((x-c)/rng.uniform(.6,4))**2)
   elif k%3==1:y=a*(x+9)/18
   else:y=rng.normal(0,rng.uniform(0,40),len(x))
  y+=rng.normal(0,rng.uniform(.3,5),len(x))
  left,right=y[:5].mean(),y[-5:].mean()
  gap=abs(left-right)
  data.append([min(1,gap/22),gap/(np.ptp(y)+5),abs(y[12]-y[6])/(gap+6),(np.std(y[:5])+np.std(y[-5:]))/(gap+6)])
m=LogisticRegression().fit(data,np.repeat([0,1],6000))
print([round(float(i),4) for i in [*m.intercept_,*m.coef_[0]]])
