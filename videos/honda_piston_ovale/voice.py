import subprocess, json
P=[(0.212,1.884,"Honda a fabriqué un piston ovale !",0),
(2.906,3.868,"Un piston normal,",0.22),
(4.092,5.06,"c'est quatre soupapes.",0.08),
(6.043,6.969,"Celui-là en a huit,",0.2),
(7.137,7.868,"avec deux bielles.",0.08),
(8.9,9.267,"Le but :",0.22),
(9.49,11.771,"faire respirer un quatre cylindres comme un V8,",0.08),
(12.049,13.061,"pour gagner en Grand Prix.",0.08),
(14.091,14.662,"En course...",0.25),
(14.871,15.31,"échec.",0.35),
(16.33,17.808,"Mais en 1992,",0.3),
(18.038,19.148,"Honda le met sur la route :",0.08),
(19.423,20.73,"la NR750.",0.08),
(22.051,23.481,"Environ 300 exemplaires,",0.25),
(23.722,24.837,"à 60 000 dollars.",0.08),
(25.9,26.66,"Génie ou folie ?",0.3),
(27.67,28.748,"Dis-le en commentaire !",0.2)]
PAD=0.05; TEMPO=1.08
t=0; out=[]; fc=''; ins=''
sr=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=sample_rate','-of','csv=p=0','vo.mp3']).decode().strip()
for i,(a,b,txt,g) in enumerate(P):
    a2=max(0,a-PAD); b2=b+PAD
    if g>0:
        fc+=f"anullsrc=r={sr}:cl=mono,atrim=0:{g}[g{i}];"; ins+=f"[g{i}]"; t+=g
    fc+=f"[0:a]atrim={a2}:{b2},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b2-a2-0.03:.3f}:d=0.03[s{i}];"; ins+=f"[s{i}]"
    out.append({'t0':round(t/TEMPO,3),'t1':round((t+b2-a2)/TEMPO,3),'txt':txt}); t+=b2-a2
fc+=f"{ins}concat=n={ins.count('[')}:v=0:a=1,aresample=48000,atempo={TEMPO},highpass=f=70,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=3:attack=5:release=100,loudnorm=I=-14:TP=-1.5[o]"
subprocess.check_call(['ffmpeg','-v','error','-y','-i','vo.mp3','-filter_complex',fc,'-map','[o]','-ac','2','voice.wav'])
json.dump(out,open('phrases.json','w'),ensure_ascii=False,indent=0)
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','voice.wav']).decode())
for o in out: print(o)
