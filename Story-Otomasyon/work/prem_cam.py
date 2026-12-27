from prem_media import *
def plate(k):return folder/'Duzenleme kaynaklari'/(names[k]+'.mp4')
def bounds(k):
    a,b=ranges[k]
    take=R.v2.edits[min(k,5)]
    start=(a*5+2)//4-take[1]+take[3] if k<5 else [62,131][k-5]
    # Kept source frames, with extra footage available on each side.
    frames=[(t*5+2)//4-take[1]+take[3] for t in range(a,b)] if k<5 else list(range(start,start+(b-a)))
    head=min(start,16)
    count=[219,182,248,239,147,205,205][k]
    return head,list(range(start-head,start))+frames+list(range(frames[-1]+1,min(count,frames[-1]+17)))
if __name__=='__main__':
    plate(0).parent.mkdir(exist_ok=True)
    for k in range(7):
        lead,indices=bounds(k)
        vf="select='"+'+'.join('eq(n,'+str(j)+')' for j in indices)+"',setpts=N/(24*TB),setsar=1"
        sp.run([R.ff,'-y','-loglevel','error','-i',str(footage(k)),'-an','-vf',vf,'-r','24','-fps_mode','cfr',
                '-c:v','libx264','-preset','veryfast','-crf','12','-g','12','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                '-map_metadata','-1','-movflags','+faststart',str(plate(k))],check=True)
        print(plate(k).name,lead,len(indices),flush=True)
