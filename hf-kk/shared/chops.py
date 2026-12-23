"""Syllable onsets of the chopped vocal. Usage: voice-env python shared/chops.py <vocals.wav> <out.json> a-b a-b ..."""
import sys,json,numpy as np,soundfile as sf
from scipy.signal import find_peaks
x,sr=sf.read(sys.argv[1]); x=x.mean(1) if x.ndim>1 else x
h=sr//100; e=np.sqrt(np.convolve(x**2,np.ones(h*2)/(h*2),"same")[::h]); l=20*np.log10(e+1e-5); d=np.maximum(0,l[4:]-l[:-4]); d=np.concatenate([np.zeros(2),d,np.zeros(2)])
out=[]
for sp in sys.argv[3:]:
    a,b=map(float,sp.split("-")); seg=d[int(a*100):int(b*100)]; lv=l[int(a*100):int(b*100)]
    p,_=find_peaks(seg,height=5,distance=11); q=[round(a+i/100,2) for i in p if lv[min(len(lv)-1,i+4)]>l.max()-26]; out.append(q); print(sp,len(q),q[:60])
json.dump(out,open(sys.argv[2],"w"))
