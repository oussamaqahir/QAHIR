import subprocess
U='/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
FPS=30
EQ="eq=brightness=0.05:contrast=1.08:saturation=1.3:gamma=1.12"
def P(z):  # portrait plein cadre, zoom z
    return f"scale={int(1080*z)}:{int(1920*z)}:force_original_aspect_ratio=increase,crop=1080:1920,{EQ},setsar=1,fps={FPS}"
def L(z):  # paysage : flou + image centrale haute
    h=int(1300*z)
    return (f"split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2,eq=brightness=-0.05[bg];"
            f"[b]scale=-2:{h},crop=1080:{min(h,1300)},{EQ}[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1,fps={FPS}")
def KB(z0,z1,n):  # photo ken burns
    return (f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,{EQ},"
            f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},setsar=1")
# (fin du plan en s, source, debut source, filtre, type)
cuts=[0,2.06,3.63,4.70,5.86,6.84,8.27,11.0,12.98,14.48,16.80,17.63,19.69,20.89,22.15,24.0,25.5]
shots=[('04e6031b-IMG_3405.mov',0,P(1.0),'v'),
('af91c1df-player_export.mp4',12,L(1.0),'v'),
('ece1086c-IMG_3406.mov',0.5,P(1.0),'v'),
('ece1086c-IMG_3406.mov',5.0,P(1.25),'v'),
('af91c1df-player_export.mp4',20,L(1.15),'v'),
('31d4237e-trimmed1.mp4',2,L(1.0),'v'),
('7664aa39-image.jpg',0,'kb:1.0:1.12','i'),
('5fd6f705-image.jpg',0,'kb:1.12:1.0','i'),
('0c2c75ac-image.jpg',0,'kb:1.0:1.15','i'),
('aac0c83e-f4d5a813-81e0-4970-ac5f-3f3fc58c2f25.mov',4,P(1.0),'v'),
('aac0c83e-f4d5a813-81e0-4970-ac5f-3f3fc58c2f25.mov',8,P(1.25),'v'),
('31d4237e-trimmed1.mp4',25,L(1.0),'v'),
('31d4237e-trimmed1.mp4',36,L(1.2),'v'),
('274442fa-player_export.mp4',2,L(1.0),'v'),
('274442fa-player_export.mp4',6,L(1.25),'v'),
('64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov',5.0,"scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30",'v')]
frames=[round(c*FPS) for c in cuts]
E="-an -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p".split()
lst=[]
for i,(src,ss,flt,k) in enumerate(shots):
    n=frames[i+1]-frames[i]; out=f'b{i:02d}.mp4'
    if k=='i':
        _,z0,z1=flt.split(':')
        cmd=['ffmpeg','-v','error','-y','-loop','1','-i',U+src,'-vf',KB(z0,z1,n),'-frames:v',str(n)]+E+[out]
    else:
        cmd=['ffmpeg','-v','error','-y','-ss',str(ss),'-i',U+src,'-vf',flt,'-frames:v',str(n)]+E+[out]
    subprocess.check_call(cmd); lst.append(out)
open('list2.txt','w').write(''.join(f'file {x}\n' for x in lst))
subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-i','list2.txt','-c','copy','bg2.mp4'])
print(frames)
