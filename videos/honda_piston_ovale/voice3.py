import subprocess, json
P=[(0.217,2.976,"C'est la seule moto de série au monde avec des pistons ovales !",0),
(2.468,3.833,"En 1979,",0.22),(4.1,6.247,"Honda veut gagner en Grand Prix avec un quatre-temps.",0.08),
(7.23,7.991,"Face aux deux-temps,",0.2),(8.309,9.415,"il manque de puissance.",0.08),
(10.42,11.157,"La solution :",0.25),(11.474,12.351,"plus de soupapes.",0.1),
(13.35,14.046,"Un piston rond,",0.22),(14.263,15.234,"c'est quatre soupapes.",0.08),
(16.226,17.345,"Honda l'allonge en ovale :",0.22),(17.637,18.35,"huit soupapes,",0.1),(18.543,19.058,"deux bielles.",0.08),
(20.404,22.44,"Un quatre cylindres qui respire comme un V8 !",0.2),
(23.669,24.979,"En 1992,",0.3),(25.204,26.294,"Honda la met sur la route :",0.08),(26.565,27.719,"la NR750.",0.08),
(28.917,30.356,"Environ 300 exemplaires.",0.2),
(31.383,33.082,"Tu l'aurais achetée 60 000 dollars ?",0.3),
(34.138,35.253,"Réponds en commentaire !",0.3)]
PAD=0.05; TEMPO=1.08
t=0; out=[]; fc=''; ins=''
sr=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=sample_rate','-of','csv=p=0','vo2.mp3']).decode().strip()
for i,(a,b,txt,g) in enumerate(P):
    a2=max(0,a-PAD); b2=b+PAD
    if g>0: fc+=f"anullsrc=r={sr}:cl=mono,atrim=0:{g}[g{i}];"; ins+=f"[g{i}]"; t+=g
    src="[1:a]" if i==0 else "[0:a]"
    fc+=f"{src}atrim={a2}:{b2},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b2-a2-0.03:.3f}:d=0.03[s{i}];"; ins+=f"[s{i}]"
    out.append({'t0':round(t/TEMPO,3),'t1':round((t+b2-a2)/TEMPO,3),'txt':txt}); t+=b2-a2
fc+=f"{ins}concat=n={ins.count('[')}:v=0:a=1,aresample=48000,atempo={TEMPO},highpass=f=70,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=3:attack=5:release=100,loudnorm=I=-14:TP=-1.5[o]"
subprocess.check_call(['ffmpeg','-v','error','-y','-i','vo2.mp3','-i','hook.mp3','-filter_complex',fc,'-map','[o]','-ac','2','voice3.wav'])
json.dump(out,open('phrases3.json','w'),ensure_ascii=False,indent=0)
for i,o in enumerate(out): print(i,o)
