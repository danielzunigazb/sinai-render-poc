"""Cycles device selection with graceful CPU fallback.  select(scene, want) -> dict(report).  want: 'CPU' | 'GPU' | 'AUTO'
GPU order: OPTIX > CUDA > HIP > ONEAPI. On GPU the denoiser is OptiX (NVIDIA) else OpenImageDenoise."""
import bpy, os
ORDER=('OPTIX','CUDA','HIP','ONEAPI')
if os.environ.get('COREL_BACKEND'): ORDER=(os.environ['COREL_BACKEND'].upper(),)   # e.g. COREL_BACKEND=CUDA if OptiX fails inside the container
def select(scene,want='AUTO'):
    cy=scene.cycles; rep={'requested':want,'device':'CPU','backend':None,'gpus':[]}
    if want=='CPU': cy.device='CPU'; return rep
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
    except Exception as e:
        rep['error']=f'cycles prefs unavailable: {e}'; cy.device='CPU'; return rep
    for backend in ORDER:
        try:
            prefs.compute_device_type=backend
            if hasattr(prefs,'refresh_devices'): prefs.refresh_devices()
            else: prefs.get_devices()
            devs=[d for d in prefs.devices if d.type!='CPU']
        except Exception: continue            # backend not available in this build/driver
        if devs:
            for d in prefs.devices: d.use=(d.type!='CPU')          # all GPUs on, CPU off (CPU threads would only slow the GPU down)
            cy.device='GPU'; rep.update(device='GPU',backend=backend,gpus=[d.name for d in devs])
            cy.denoiser='OPENIMAGEDENOISE'
            if backend=='OPTIX':
                try: cy.denoiser='OPTIX'
                except Exception: pass
            try: cy.denoising_use_gpu=True
            except Exception: pass
            return rep
    cy.device='CPU'; rep['note']='no GPU found -> CPU'; return rep
