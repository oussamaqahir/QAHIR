set -e
U=/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837
P="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"
L="split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2,eq=brightness=-0.12[bg];[b]scale=-2:1100,crop=1080:1100[fg];[bg][fg]overlay=0:410,setsar=1,fps=30"
E="-an -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p"
# S1 photo nuit, zoom lent
ffmpeg -v error -y -loop 1 -i $U/a52ef719-image.jpg -t 2.6 -vf "crop=1125:2000,scale=2160:3840,zoompan=z='1+0.0016*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1" $E s1.mp4
ffmpeg -v error -y -ss 5 -t 4.0 -i $U/af91c1df-player_export.mp4 -vf "$L" $E s2.mp4
ffmpeg -v error -y -ss 0.3 -t 6.8 -i $U/ece1086c-IMG_3406.mov -vf "$P" $E s3.mp4
ffmpeg -v error -y -ss 1.0 -t 3.8 -i $U/6943ef09-IMG_3404.mov -vf "$P" $E s4.mp4
ffmpeg -v error -y -ss 5.5 -t 5.0 -i $U/aac0c83e-f4d5a813-81e0-4970-ac5f-3f3fc58c2f25.mov -vf "$P" $E s5.mp4
ffmpeg -v error -y -ss 8 -t 4.0 -i $U/31d4237e-trimmed1.mp4 -vf "$L" $E s6.mp4
ffmpeg -v error -y -ss 2 -t 4.0 -i $U/274442fa-player_export.mp4 -vf "$L" $E s7.mp4
ffmpeg -v error -y -ss 4.6 -t 2.0 -i $U/64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov -vf "scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30" $E s8.mp4
for i in 1 2 3 4 5 6 7 8; do printf "file s$i.mp4\n"; done > list.txt
ffmpeg -v error -y -f concat -i list.txt -c copy bg.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 bg.mp4
# audio : son d'ambiance des rushs, calé sur les memes segments
ffmpeg -v error -y \
 -ss 2.4 -t 2.6 -i $U/af91c1df-player_export.mp4 \
 -ss 5 -t 4.0 -i $U/af91c1df-player_export.mp4 \
 -ss 0.3 -t 6.8 -i $U/ece1086c-IMG_3406.mov \
 -ss 1.0 -t 3.8 -i $U/6943ef09-IMG_3404.mov \
 -ss 5.5 -t 5.0 -i $U/aac0c83e-f4d5a813-81e0-4970-ac5f-3f3fc58c2f25.mov \
 -ss 8 -t 4.0 -i $U/31d4237e-trimmed1.mp4 \
 -ss 2 -t 4.0 -i $U/274442fa-player_export.mp4 \
 -ss 4.6 -t 2.0 -i $U/64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov \
 -filter_complex "$(for i in 0 1 2 3 4 5 6 7; do printf "[$i:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st=0:d=0.05:curve=nofade[a$i];"; done)[a0][a1][a2][a3][a4][a5][a6][a7]concat=n=8:v=0:a=1,loudnorm=I=-18:TP=-1.5[out]" -map "[out]" -c:a pcm_s16le amb.wav
ffprobe -v error -show_entries format=duration -of csv=p=0 amb.wav
