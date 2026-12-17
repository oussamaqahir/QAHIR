import subprocess, json
# segments de parole detectes (s) et texte
P = [(0.203,2.17,"Ta moto est de 2020 ou 2021 ?"),
(3.161,4.589,"T'es peut-être déjà hors la loi !"),
(5.626,7.776,"Le contrôle technique moto est obligatoire."),
(8.845,9.72,"Et ta date limite,"),
(9.93,11.213,"c'est pas le 31 décembre !"),
(12.276,14.99,"C'est quatre mois après la date anniversaire de ta première immat."),
(15.996,17.856,"Regarde la case B de ta carte grise."),
(18.88,20.233,"Personne ne t'envoie de rappel."),
(21.58,22.26,"Et au contrôle,"),
(22.484,23.96,"c'est 135 euros d'amende,"),
(24.159,24.77,"et la fourrière !"),
(25.82,27.88,"L'Europe vient de lâcher le CT obligatoire..."),
(28.138,29.162,"mais la France le garde !"),
(30.18,31.36,"Va vérifier ta case B,"),
(31.65,32.80,"et dis-moi en commentaire :"),
(33.13,33.684,"t'es dans les clous ?")]
PAD=0.05; TEMPO=1.1
parts=[]; t=0.0; out=[]
for i,(a,b,txt) in enumerate(P):
    a2=max(0,a-PAD); b2=b+PAD
    gap = 0 if i==0 else (0.10 if P[i-1][2].endswith(',') or P[i-1][2].endswith(':') or P[i-1][2].endswith('...') else 0.20)
    t+=gap
    parts.append((a2,b2,gap))
    out.append({'t0':round(t/TEMPO,3),'t1':round((t+b2-a2)/TEMPO,3),'txt':txt})
    t+=b2-a2
fc=''; ins=''
for i,(a,b,g) in enumerate(parts):
    fc+=f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03[s{i}];"
    if g>0:
        fc+=f"anullsrc=r=24000:cl=mono,atrim=0:{g}[g{i}];"; ins+=f"[g{i}]"
    ins+=f"[s{i}]"
n=ins.count('[')
fc+=f"{ins}concat=n={n}:v=0:a=1,aresample=48000,atempo={TEMPO},highpass=f=70,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=3:attack=5:release=100,loudnorm=I=-14:TP=-1.5[o]"
sr=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=sample_rate','-of','csv=p=0','vo2.mp3']).decode().strip()
fc=fc.replace('r=24000',f'r={sr}')
subprocess.check_call(['ffmpeg','-v','error','-y','-i','vo2.mp3','-filter_complex',fc,'-map','[o]','-ac','2','vo2_tight.wav'])
json.dump(out,open('phrases.json','w'),ensure_ascii=False,indent=0)
d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','vo2_tight.wav']))
print(d); [print(o) for o in out]
