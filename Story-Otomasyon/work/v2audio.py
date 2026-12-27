from reel import home, sp, ff, np, root
S=48000
n=lambda t:round(S*t)
beat=60/122
x=np.frombuffer(sp.check_output([ff,'-v','error','-i',str(home/'Downloads/Her Nerdeysen(MP3_160K).mp3'),'-t','33','-ac','2','-ar',str(S),'-f','f32le','-']),np.float32).reshape(-1,2)
def fade(N):
    return (.5-.5*np.cos(np.linspace(0,np.pi,N)))[:,None]
# Find a low-error splice immediately before a downbeat, with a short overlap.
period=n(8*beat)
def score(pos):
    a=x[pos-n(.022):pos]
    b=x[pos-period-n(.022):pos-period]
    return np.mean(np.square(a-b))
end=min((n(beat*56)+k for k in range(n(-.02),n(.085),24)),key=score)
start=end-period
m=n(.022)
cross=fade(m)
looped=np.concatenate((x[n(15):end-m],x[end-m:end]*(1-cross)+x[start-m:start]*cross,x[start:]))
print('bass loop',start/S,end/S)
tail=n(31.511-15)+period
out=np.zeros((n(26),2))
out[:tail]=looped[:tail]
piece=looped[tail:tail+n(2*beat)].copy()
piece[-n(.096):]*=1-fade(n(.096))
for i,level in enumerate([1,.74,.46,.24,.105]):
    copy=piece.copy()
    if i: copy[:n(.018)]*=fade(n(.018))
    # Each new repeat becomes progressively softer and more distant.
    for _ in range(i*2):
        copy[1:]=.5*(copy[1:]+copy[:-1])
    a=tail+round(i*S*2*beat)
    out[a:a+len(copy)]+=level*copy
# Reverberate the supplied ending, using a filtered feedback delay network.
N=2**19
freq=np.fft.rfftfreq(N,1/S)
z=np.exp(-2j*np.pi*freq/S)
u=np.clip(np.arange(len(out)-tail)/S/2.95,0,1)
for ch,delay in enumerate([[1423,1637,1867,2131,2467,2659,2971,3557],[1451,1613,1871,2179,2417,2729,3011,3517]]):
    src=out[tail:,ch].copy()
    inp=np.fft.rfft(src*(.085+.54*u),N)
    damp=.54/(1-.46*z)
    h=0
    for d in delay:
        a=np.exp(-2j*np.pi*freq*d/S)
        h+=a/(1-a*damp*10**(-3*d/(S*3.1)))
    h*=.34*damp*(1-z)/(1-.976*z)
    for d in (239,491,659,181):
        a=np.exp(-2j*np.pi*freq*d/S)
        h*=(a-.58)/(1-.58*a)
    wet=np.fft.irfft(h*inp,N)[:len(src)]
    out[tail:,ch]+=wet
out[:n(.024)]*=fade(n(.024))
out[-n(.87):]*=1-fade(n(.87))
out*=.905/np.abs(out).max()
print('tail',tail/S,'rms dB each half second',np.round(10*np.log10(1e-10+(out.reshape(52,-1)**2).mean(1)),1))
sp.run([ff,'-v','error','-y','-f','f32le','-ar',str(S),'-ac','2','-i','-','-c:a','aac','-b:a','288k',str(root/'work/V2.m4a')],input=out.astype('<f4').tobytes(),check=True)
