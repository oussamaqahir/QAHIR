import subprocess, json
P=[(0.207,1.598,"Vous achetez une moto d'occasion ?",0),(2.564,4.340,"Vérifiez ces cinq points avant de payer.",0.25),
(5.350,6.253,"Un : les papiers.",0.35),(7.287,9.812,"Le nom sur la carte grise doit être celui du vendeur.",0.22),
(10.92,12.04,"Deux : le moteur.",0.35),(13.1,16.236,"Exigez-le froid : un moteur déjà chaud peut cacher un défaut.",0.22),
(17.274,18.828,"Trois : la chaîne et les pignons.",0.35),(19.821,20.396,"Dents pointues ?",0.22),(21.386,22.213,"Tout est à changer.",0.2),
(23.537,24.584,"Quatre : les pneus.",0.35),(25.607,28.334,"Regardez la date : plus de cinq ans, on remplace.",0.22),
(29.343,32.284,"Cinq : les traces de chute, sur les leviers et les rétros.",0.35),
(33.326,35.165,"Et vous, que vérifiez-vous en premier ?",0.35),(36.184,37.338,"Dites-le en commentaire !",0.2)]
PAD=0.05; TEMPO=1.04
t=0; out=[]; fc=''; ins=''
for i,(a,b,txt,g) in enumerate(P):
    a2=max(0,a-PAD); b2=b+PAD
    if g>0: fc+=f"aevalsrc=0:d={g}:s=48000:c=mono[g{i}];"; ins+=f"[g{i}]"; t+=g
    fc+=f"[0:a]aresample=48000,aformat=channel_layouts=mono,atrim={a2}:{b2},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b2-a2-0.03:.3f}:d=0.03[s{i}];"; ins+=f"[s{i}]"
    out.append({'t0':round(t/TEMPO,3),'t1':round((t+b2-a2)/TEMPO,3),'txt':txt}); t+=b2-a2
fc+=f"{ins}concat=n={ins.count('[')}:v=0:a=1,atempo={TEMPO},highpass=f=70,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=3:attack=5:release=100,loudnorm=I=-14:TP=-1.5[o]"
subprocess.check_call(['ffmpeg','-v','error','-y','-i','vofr.mp3','-filter_complex',fc,'-map','[o]','-ac','2','vofr.wav'])
json.dump(out,open('phr_fr.json','w'),ensure_ascii=False,indent=0)
for i,o in enumerate(out): print(i,o)
