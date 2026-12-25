import bpy
from pathlib import Path
import os

scene = bpy.context.scene
render = scene.render
camera = scene.camera.data
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
prefs.refresh_devices()
if any(device.type == 'OPTIX' for device in prefs.devices):
    for device in prefs.devices:
        device.use = device.type == 'OPTIX'
    scene.cycles.device = 'GPU'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPTIX' if scene.cycles.device == 'GPU' else 'OPENIMAGEDENOISE'
render.use_persistent_data = True
render.resolution_x, render.resolution_y = 480, 540
render.resolution_percentage = 100
scene.objects['Studio floor'].scale = (10, 10, 1)
camera.type = 'PERSP'
camera.sensor_fit = 'VERTICAL'
camera.sensor_height = 36
camera.lens = 94
camera.stereo.convergence_mode = 'OFFAXIS'
camera.stereo.interocular_distance = 0.4
camera.stereo.convergence_distance = 7.85
render.use_multiview = True
render.views_format = 'STEREO_3D'
image = render.image_settings
image.file_format = 'PNG'
image.color_mode = 'RGB'
image.views_format = 'STEREO_3D'
image.stereo_3d_format.display_mode = 'SIDEBYSIDE'
image.stereo_3d_format.use_sidebyside_crosseyed = False
image.stereo_3d_format.use_squeezed_frame = False
render.filepath = str(Path(os.environ.get("STEREO_OUTPUT", Path(__file__).parent)) / 'EyeMuscle-dance-sbs' / 'frame-####')
print('output',render.filepath)
