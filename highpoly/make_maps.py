from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
root=Path(__file__).parent
n=512
rng=np.random.default_rng(11611)
def noise(sy,sx):
    a=gaussian_filter(rng.normal(size=(n,n)),(sy,sx),mode='wrap')
    return a/(a.std()+1e-8)
y,x=np.mgrid[:n,:n]
for name in ['armor','cloth','rubber','skin']:
    if name=='armor':
        h=.45*noise(1.0,12)+.20*noise(2.5,2.5)+.28*noise(12,32)+.08*noise(.5,.5)
        h+=.24*np.maximum(0,noise(.6,21)-1.4)
        rough=.78+.055*noise(9,24)+.045*noise(1,8)
    elif name=='cloth':
        h=.34*np.sin(x*np.pi/3)*np.cos(y*np.pi/3)+.45*noise(2,2)+.18*noise(8,3)
        rough=.94+.025*noise(3,3)
    elif name=='rubber':
        h=.38*noise(1,1)+.27*noise(3,27)+.14*np.sin(y*np.pi/4)
        rough=.92+.025*noise(4,4)
    else:
        h=.25*noise(1,1)+.2*noise(4,4)
        rough=.9+.025*noise(5,5)
    dx=(np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))*.26;dy=(np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))*.26
    m=np.stack([-dx,dy,np.ones_like(h)],axis=-1);m/=np.linalg.norm(m,axis=-1,keepdims=True)
    Image.fromarray(np.uint8(np.clip((m*.5+.5)*255,0,255))).save(root/(name+'.png'),optimize=True)
    # glTF metallic-roughness map: preserve base metalness, modulate roughness.
    r=np.stack([np.ones_like(rough),rough,np.ones_like(rough)],axis=-1)
    Image.fromarray(np.uint8(np.clip(r*255,0,255))).save(root/(name+'-rough.png'),optimize=True)
