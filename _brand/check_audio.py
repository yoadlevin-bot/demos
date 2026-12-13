import sys,subprocess,numpy as np
f=sys.argv[1]
print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,duration','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip())
raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','22050','-f','f32le','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.float32); n=11025
r=[20*np.log10(np.sqrt((a[i:i+n]**2).mean())+1e-9) for i in range(0,len(a)-n+1,n)]
print('RMS/0.5s:',' '.join(f'{x:.0f}' for x in r)); print('min',round(min(r),1))
lo=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','loudnorm=print_format=summary','-f','null','-'],capture_output=True,text=True).stderr
print([l.strip() for l in lo.splitlines() if 'Input Integrated' in l or 'Input True Peak' in l])
if len(sys.argv)>2: subprocess.run(['ffmpeg','-y','-v','error','-i',f,'-lavfi','showspectrumpic=s=900x300:legend=0',sys.argv[2]])
