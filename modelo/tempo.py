"""Curvas suaves da câmera e das poses."""
FPS=30
W,HEIGHT=1080,1920
FIM_DA_CENA=1460
def u(x):return max(0,min(1,x))
def ease(x):
    q=u(x)
    return q*q*q*(q*(6*q-15)+10)
def step(a,b,t):return ease((t-a)/(b-a))
def window(t,a,b,c,e):return step(a,b,t)*(1-step(c,e,t))
def mix(x,y,r):return x+(y-x)*r
