import subprocess, json
# (source, debut, fin, texte, silence avant)
H='hook2.mp3'; V='vo2.mp3'; Z='end2.mp3'
P=[(H,0.204,0.509,"Attends...",0),(H,1.491,4.924,"Tu savais qu'il existe une moto avec autant de soupapes qu'un V8 de voiture ?",0.25),
(H,5.936,6.778,"32 soupapes,",0.25),(H,7.0,8.271,"avec seulement 4 pistons !",0.08),
(H,9.262,10.994,"C'est la Honda NR750.",0.25),(H,12.027,14.064,"La seule moto de série aux pistons ovales.",0.15),
(V,2.468,3.833,"En 1979,",0.25),(V,4.1,6.247,"Honda veut gagner en Grand Prix avec un quatre-temps.",0.08),
(V,7.23,7.991,"Face aux deux-temps,",0.2),(V,8.309,9.415,"il manque de puissance.",0.08),
(V,10.42,11.157,"La solution :",0.25),(V,11.474,12.351,"plus de soupapes.",0.1),
(V,13.35,14.046,"Un piston rond,",0.22),(V,14.263,15.234,"c'est quatre soupapes.",0.08),
(V,16.226,17.345,"Honda l'allonge en ovale :",0.22),(V,17.637,18.35,"huit soupapes,",0.1),(V,18.543,19.058,"deux bielles.",0.08),
(V,20.404,22.44,"Un quatre cylindres qui respire comme un V8 !",0.2),
(V,23.669,24.979,"En 1992,",0.3),(V,25.204,26.294,"Honda la met sur la route :",0.08),(V,26.565,27.719,"la NR750.",0.08),
(V,28.917,30.356,"Environ 300 exemplaires,",0.2),
(Z,0.213,2.244,"vendue environ 60 000 dollars à l'époque.",0.1),
(Z,3.491,3.894,"Et toi,",0.3),(Z,4.251,5.67,"t'en as déjà croisé une en vrai ?",0.12),(Z,6.685,7.762,"Dis-le en commentaire !",0.3)]
SRC=[H,V,Z]
PAD=0.05; TEMPO=1.08
t=0; out=[]; fc=''; ins=''
for i,(src,a,b,txt,g) in enumerate(P):
    a2=max(0,a-PAD); b2=b+PAD
    if g>0: fc+=f"aevalsrc=0:d={g}:s=48000:c=mono[g{i}];"; ins+=f"[g{i}]"; t+=g
    k=SRC.index(src)
    fc+=f"[{k}:a]aresample=48000,aformat=channel_layouts=mono,atrim={a2}:{b2},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b2-a2-0.03:.3f}:d=0.03[s{i}];"; ins+=f"[s{i}]"
    out.append({'t0':round(t/TEMPO,3),'t1':round((t+b2-a2)/TEMPO,3),'txt':txt}); t+=b2-a2
fc+=f"{ins}concat=n={ins.count('[')}:v=0:a=1,atempo={TEMPO},highpass=f=70,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=3:attack=5:release=100,loudnorm=I=-14:TP=-1.5[o]"
cmd=['ffmpeg','-v','error','-y']
for s in SRC: cmd+=['-i',s]
subprocess.check_call(cmd+['-filter_complex',fc,'-map','[o]','-ac','2','voice4.wav'])
json.dump(out,open('phrases4.json','w'),ensure_ascii=False,indent=0)
for i,o in enumerate(out): print(i,o)
