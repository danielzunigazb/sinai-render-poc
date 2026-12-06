"""Global camera timeline: scroll progress p in [0,1] -> global frame g -> (shot, env-local camera pose).
p follows COREL's own definition (Base.astro): p=(orden-1)/9 at each station centre, linear between centres, pausa = 9.5.
Every span between two consecutive station centres is a 'transition span'; inside a span the camera's travelled distance follows
a smootherstep of the span parameter (camera rests at each station centre, peak velocity mid-span). A span may be split between
two environments (e.g. Moriah | Sinai) at a hidden join (full occlusion); each shot's path is re-parameterised by ARC LENGTH so that
shots of equal length meet with identical speed => no velocity discontinuity at the join."""
import json, math
def smoother(t): t=min(1,max(0,t)); return t*t*t*(t*(6*t-15)+10)
def _cr(p0,p1,p2,p3,u): return 0.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3)
CH=('x','y','h','yaw','pitch','lens')
class Path:
    def __init__(s,keys,samples=400):
        s.K=[dict(zip(CH,k)) for k in keys]; n=len(s.K)
        pts=[s._raw(i/samples) for i in range(samples+1)]; s.cum=[0.0]
        for a,b in zip(pts,pts[1:]): s.cum.append(s.cum[-1]+math.dist((a['x'],a['y'],a['h']),(b['x'],b['y'],b['h'])))
        s.L=s.cum[-1]; s.samples=samples
    def _raw(s,t):
        n=len(s.K); f=min(n-1-1e-9,max(0,t*(n-1))); i=int(f); u=f-i; P=lambda k: s.K[min(max(k,0),n-1)]
        return {c:_cr(P(i-1)[c],P(i)[c],P(i+1)[c],P(i+2)[c],u) for c in CH}
    def at_arc(s,frac):
        d=min(1,max(0,frac))*s.L; lo,hi=0,s.samples
        while hi-lo>1:
            m=(lo+hi)//2
            if s.cum[m]<d: lo=m
            else: hi=m
        seg=s.cum[hi]-s.cum[lo]; u=(d-s.cum[lo])/seg if seg>0 else 0
        return s._raw((lo+u)/s.samples)
class Timeline:
    def __init__(s,path):
        s.J=json.load(open(path)); s.fps=s.J['frames_per_span']; s.N=s.fps*(len(s.J['stations'])-1)+1
        s.shots=s.J['shots']
        for sh in s.shots: sh['_path']=Path(sh['keys'])
    def frame_of_p(s,p): return round(min(1,max(0,p))*(s.N-1))
    def span(s,g): i=min(len(s.J['stations'])-2,g//s.fps); return i,(g-i*s.fps)/s.fps   # span index, U in [0,1)
    def shot_of(s,g):
        for sh in s.shots:
            if sh['g0']<=g<=sh['g1']: return sh
        return None
    def pose(s,g):
        sh=s.shot_of(g)
        if sh is None: raise KeyError(f'frame {g} has no shot')
        i,U=s.span(g)
        if g==s.N-1: i,U=len(s.J['stations'])-2,1.0
        if sh.get('span') is not None and i!=sh['span']: U=1.0 if i>sh['span'] else 0.0
        S=smoother(U) if sh.get('ease','span')=='span' else U
        u0,u1=sh['part']; t=(S-u0)/(u1-u0)
        p=sh['_path'].at_arc(t); p=dict(p)
        for k in ('exp','roll'):
            if k in sh: p[k]=sh[k]
        return sh,p
    def post(s,g):
        """post-process controls for frame g: smoke occlusion amount (0..1) and drift phase (continuous across the join)."""
        out={'occl':0.0,'phase':g}
        for tr in s.J.get('transitions',[]):
            a,b,c,d=tr['occlusion']        # global frames: start rise, full, full-end, cleared
            if a<=g<=d:
                out['occl']=smoother((g-a)/max(1,b-a)) if g<b else (1.0 if g<=c else 1-smoother((g-c)/max(1,d-c)))
                out['type']=tr['type']
        return out
