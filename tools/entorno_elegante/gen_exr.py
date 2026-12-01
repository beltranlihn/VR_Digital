# gen_exr.py - escribe un .npy (alto x ancho x 4, float32) como OpenEXR de 32 bits por canal, sin manejo de color.
#   blender --background --factory-startup --python gen_exr.py -- in.npy out.exr
import sys
import bpy
import numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]
a = np.load(argv[0]).astype(np.float32)
H, W, _ = a.shape
img = bpy.data.images.new("poses", width=W, height=H, alpha=True, float_buffer=True)
img.colorspace_settings.name = "Non-Color"
img.pixels.foreach_set(np.ascontiguousarray(a[::-1]).ravel())      # Blender: fila 0 = abajo
sc = bpy.context.scene
sc.render.image_settings.file_format = "OPEN_EXR"
sc.render.image_settings.color_depth = "32"
sc.render.image_settings.exr_codec = "ZIP"
sc.render.image_settings.color_mode = "RGBA"
img.filepath_raw = argv[1]
img.file_format = "OPEN_EXR"
img.save_render(argv[1], scene=sc)
print("EXR", argv[1], W, H)
# control: releer y comparar (float32 exacto = diferencia 0; si salio en half, ~1e-3 relativo)
img2 = bpy.data.images.load(argv[1]); img2.colorspace_settings.name = "Non-Color"
b = np.empty(W * H * 4, np.float32); img2.pixels.foreach_get(b)
b = b.reshape(H, W, 4)[::-1]
print("EXR control: max |dif| %.6g ; max |valor| %.6g" % (np.abs(b - a).max(), np.abs(a).max()))
