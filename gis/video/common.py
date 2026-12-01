"""Shared plotting and video helpers for the Astha simulation videos (HSEA26-3N2AH3)."""
import os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(HERE,'..','raw'); OUT=os.path.join(HERE,'..','out','video')
os.makedirs(OUT,exist_ok=True)
NAVY='#1F3B57'; TEAL='#2A9D8F'; ORANGE='#E76F51'; GOLD='#E9C46A'; GREY='#8D99AE'; RED='#C0392B'; BLUE='#3A86FF'; GREEN='#4CAF50'; LIGHT='#F4F6F8'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.edgecolor':'#555','axes.titleweight':'bold',
    'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
FPS=20
def frame(title, subtitle, source):
    """1280x720 figure with a title band and a source line."""
    fig=plt.figure(figsize=(12.8,7.2),dpi=100)
    fig.text(0.02,0.955,title,fontsize=20,weight='bold',color=NAVY,va='center')
    fig.text(0.02,0.912,subtitle,fontsize=12,color='#444',va='center')
    fig.text(0.98,0.955,'Astha  |  HSEA26-3N2AH3',fontsize=11,color=GREY,ha='right',va='center')
    fig.text(0.02,0.018,source,fontsize=9,color='#555',va='bottom')
    return fig
def render(fig, update, n, name, fps=FPS):
    path=os.path.join(OUT,name)
    w=FFMpegWriter(fps=fps,codec='libx264',bitrate=-1,extra_args=['-pix_fmt','yuv420p','-preset','veryfast','-crf','23'])
    with w.saving(fig,path,dpi=100):
        for i in range(n):
            update(i); w.grab_frame()
    plt.close(fig); print('written',path); return path
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
