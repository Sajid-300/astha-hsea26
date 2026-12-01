"""Builds a short highlights reel from the simulation videos (re-encoded clips joined end to end)."""
import os, subprocess
from common import *
clips=[('01_Earthquake_and_Wind',20,10),('08_Storm_Surge',14,10),('02_Cyclone_Replay',18,11),('13_Water',30,10),('14_Fire_Water',18,10),
       ('06_Fire_Evacuation',8,9),('07_Shelter_Air',14,9),('15_Solar',20,10),('04_Energy_Year',22,9),('11_Heat',14,9),('05_Daylight_and_Sun',8,8),('17_Safety_Sensors',30,12)]
fig=plt.figure(figsize=(12.8,7.2),dpi=100); fig.patch.set_facecolor(NAVY)
fig.text(0.5,0.62,'Astha',color='white',fontsize=54,weight='bold',ha='center')
fig.text(0.5,0.50,'Simulations of the submitted design: highlights',color='white',fontsize=22,ha='center')
fig.text(0.5,0.40,'Holcim Structural Excellence Awards 2026  |  Application HSEA26-3N2AH3',color='#cfd8e3',fontsize=15,ha='center')
fig.text(0.5,0.30,'All 17 videos, scripts and data: github.com/Sajid-300/astha-hsea26',color='#cfd8e3',fontsize=13,ha='center')
title=os.path.join(OUT,'_title.png'); fig.savefig(title,dpi=100); plt.close(fig)
enc=['-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-r',str(FPS)]
parts=[os.path.join(OUT,'_p00.mp4')]
subprocess.run(['ffmpeg','-loglevel','error','-y','-loop','1','-i',title,'-t','4','-vf','scale=1280:720']+enc+[parts[0]],check=True)
for k,(n,ss,d) in enumerate(clips,1):
    p=os.path.join(OUT,f'_p{k:02d}.mp4'); parts.append(p)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(ss),'-t',str(d),'-i',os.path.join(OUT,n+'.mp4'),'-vf','scale=1280:720']+enc+[p],check=True)
lst=os.path.join(OUT,'_list.txt'); open(lst,'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',lst,'-c','copy',os.path.join(OUT,'Astha_Highlights.mp4')],check=True)
for p in parts+[lst,title]: os.remove(p)
print('written Astha_Highlights.mp4')
