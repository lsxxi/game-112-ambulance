"""All sounds are synthesised here (no recordings): four-cylinder diesel loops, sirens, tyre, wind, rain, relay, doors, horn"""
import numpy as np, os, wave
from scipy.signal import butter,sosfilt,sosfiltfilt
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../../sounds'); SR=44100; rng=np.random.default_rng(1)
def save(n,a,peak=.8): a=a/np.abs(a).max()*peak; w=wave.open(n+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype('<i2').tobytes()); w.close(); print(n,round(len(a)/SR,2),'s')
def loopfilt(a,f,kind): s=butter(2,np.array(f)/(SR/2),kind,output='sos'); return sosfilt(s,np.r_[a,a,a])[len(a):2*len(a)]
def engine(rpm,cycles=22):
    T=120/rpm; n=int(round(T*cycles*SR)); t=np.arange(n)/SR; out=np.zeros(n); cyl=[1.,.94,1.05,.97]
    for c in range(cycles):
        for k in range(4):
            t0=(c+k/4)*T+rng.normal(0,T*.0018); i=int(t0*SR)%n; m=int(.11*SR); q=np.arange(m)/SR; amp=cyl[k]*(1+rng.normal(0,.045))
            p=sum(a*np.exp(-q/d)*np.sin(2*np.pi*f*q+ph) for f,d,a,ph in((47,.032,1.,0),(83,.024,.80,.4),(158,.014,.55,1.),(335,.008,.36,.2),(820,.0045,.24,0),(1650,.0026,.17,0),(2900,.0016,.09,0)))
            p+=rng.normal(size=m)*np.exp(-q/.004)*.10; idx=(i+np.arange(m))%n; out[idx]+=p*amp
    ph=2*np.pi*np.arange(n)/n*cycles*2; out+=.10*np.sin(ph*2)+.05*np.sin(ph*3+1)+.025*np.sin(ph*17)*(.6+.4*np.sin(ph*2))+.012*np.sin(ph*24.0)          # balance, belt drive, alternator
    nz=rng.normal(size=n); out+=loopfilt(nz,[700,3200],'band')*.035*(rpm/3000)**.7*(1+.6*np.sin(ph*2)); return loopfilt(loopfilt(out,26,'high'),min(900+rpm*.75,7000),'low')
for r in(900,1800,3000,4600): save(f'engine_{r}',engine(r,cycles=max(10,int(r/60))),.75)
def noise(sec,lo,hi): n=int(sec*SR); return loopfilt(rng.normal(size=n),[lo,hi],'band')
a=noise(3,60,900); a+=.35*noise(3,900,2600); save('road',a,.6)
a=noise(3,150,2600); lf=loopfilt(rng.normal(size=3*SR),1.2,'low'); save('wind',a*(1+.5*lf/np.abs(lf).max()),.6)
a=noise(3,200,1500)+1.2*noise(3,1700,4200); save('gravel',a*(.6+np.abs(loopfilt(rng.normal(size=3*SR),40,'low'))*9),.6)
t=np.arange(int(1.2*SR))/SR; sk=sum(np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*5*t))*a for f,a in((930,1),(1395,.5),(1860,.45),(2790,.2))); save('skid',(sk+noise(1.2,700,3000)[:len(t)]*2.2),.5)
a=noise(3,900,9000)*.6; 
for _ in range(900): i=rng.integers(0,len(a)-900); q=np.arange(800)/SR; a[i:i+800]+=rng.uniform(.2,1)*np.sin(2*np.pi*rng.uniform(900,3800)*q)*np.exp(-q/.0035)
save('rain',a,.5)
def hit(parts,sec,nz=()):
    t=np.arange(int(sec*SR))/SR; o=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d,a in parts)
    for lo,hi,d,a,t0 in nz: s=butter(2,np.array([lo,hi])/(SR/2),'band',output='sos'); k=int(t0*SR); q=t[:len(t)-k]; o[k:]+=sosfilt(s,rng.normal(size=len(q)))*np.exp(-q/d)*a
    return o*np.minimum(1,(sec-t)/.01)
save('tick',hit([(2350,.004,.6),(3900,.002,.4),(900,.006,.4)],.05,[(2000,8000,.0015,1,0)]),.5); save('tock',hit([(1750,.005,.6),(2900,.002,.3),(700,.006,.4)],.05,[(1500,6000,.0015,.8,0)]),.4)
save('door_close',hit([(62,.07,1.),(96,.05,.8),(178,.03,.4)],.45,[(200,1800,.018,2.2,0),(1500,5000,.006,.8,.012),(900,3000,.01,.5,.05)]),.9)
save('door_open',hit([(240,.012,.4),(420,.01,.3)],.28,[(1200,5000,.006,2,0),(500,2200,.012,1.4,.045)]),.6)
save('hood_close',hit([(78,.08,1.),(131,.06,.7),(265,.05,.35),(420,.04,.2)],.5,[(300,2500,.02,2,0)]),.9)
t=np.arange(int(.8*SR))/SR; a=sum(np.sign(np.sin(2*np.pi*f*t))*g/(1) for f,g in((410,.5),(515,.5))); a=loopfilt(a[:int(SR*.8)],[300,3800],'band'); save('horn',a,.6)
t=np.arange(int(1.1*SR))/SR; st=(np.sin(2*np.pi*(95+25*np.sin(2*np.pi*9*t))*t)*.6+np.sign(np.sin(2*np.pi*190*t))*.15+rng.normal(size=len(t))*.12)*(.65+.35*np.sin(2*np.pi*9*t))*np.minimum(1,t/.02)*np.clip((1.1-t)/.35,0,1); save('starter',loopfilt(st,[70,2600],'band'),.6)
a=noise(.62,180,900)*np.hanning(int(.62*SR))**.6; save('wiper',a,.35); a=noise(1.5,220,700)+.5*np.sin(2*np.pi*310*np.arange(int(1.5*SR))/SR); save('window',a,.3)

def siren(name,sec,fr):
    """electronic siren through a compression-driver horn; fr(t) = pitch, whole number of cycles so that it loops cleanly"""
    t=np.arange(int(sec*SR))/SR; ph=np.cumsum(fr(t))/SR; ph*=round(ph[-1])/ph[-1]; a=np.tanh(3.2*np.sin(2*np.pi*ph))+.35*np.sin(4*np.pi*ph+.6)+.22*np.sin(6*np.pi*ph)
    a=loopfilt(a,[420,4200],'band'); d=int(.043*SR); a=a+.22*np.roll(a,d)+.12*np.roll(a,int(2.3*d)); save(name,a,.7)
siren('siren_wail',4.6,lambda t:620+860*np.where(t<1.7,np.sin(np.pi/2*np.clip(t/1.7,0,1)),np.cos(np.pi/2*np.clip((t-1.7)/2.9,0,1))**1.0)); siren('siren_yelp',1.32,lambda t:640+850*(.5-.5*np.cos(2*np.pi*t/.33))**.8); siren('siren_hilo',1.2,lambda t:np.where(t<.6,512.,686.))
t=np.arange(int(1.05*SR))/SR; a=noise(1.05,180,1500)[:len(t)]*(.5+.5*np.sin(2*np.pi*23*t)**2)*np.sin(np.pi*t/1.05)**.5; save('slide',a,.45)
save('slide_close',hit([(55,.09,1.),(88,.06,.8),(152,.04,.5)],.55,[(180,1500,.03,2.4,0),(1300,5000,.007,.9,.02),(700,2600,.012,.8,.07)]),.9)
