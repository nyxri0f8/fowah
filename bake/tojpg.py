"""inside Blender: linear EXR -> .npy, and a normal picture for looking at"""
import OpenImageIO as oi, numpy as np, sys
for f in sys.argv[sys.argv.index('--') + 1:]:
    b = oi.ImageBuf(f); a = np.nan_to_num(b.get_pixels(oi.FLOAT)[..., :3]); np.save(f.replace('.exr', '.npy'), a.astype(np.float16))
    a = np.clip(a * (2.51 * a + .03) / (a * (2.43 * a + .59) + .14), 0, 1) ** (1 / 2.2); o = oi.ImageBuf(oi.ImageSpec(a.shape[1], a.shape[0], 3, oi.UINT8)); o.set_pixels(oi.ROI(), a.astype(np.float32).copy()); o.write(f.replace('.exr', '.jpg'))
