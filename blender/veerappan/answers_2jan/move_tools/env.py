"""env.py wav a-b ... : loudness every 40 ms (dB) between a and b seconds of a recording, as a small row of numbers"""
import sys,subprocess,numpy as np
FF="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
for q in sys.argv[2:]:
    a,b=map(float,q.split("-")); x=np.frombuffer(subprocess.run([FF,"-v","error","-ss",str(a),"-t",str(b-a),"-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32); n=640; d=[int(round(20*np.log10(np.sqrt(np.mean(x[i:i+n]**2))+1e-6))) for i in range(0,len(x)-n,n)]
    print(q," ".join(f"{a+i*.04:.2f}:{v}" for i,v in enumerate(d)))
