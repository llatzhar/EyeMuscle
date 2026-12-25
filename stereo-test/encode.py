from pathlib import Path
import bpy
import os

root = Path(__file__).resolve().parent
frames = Path(os.environ.get("STEREO_OUTPUT", root)) / "EyeMuscle-dance-sbs"
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 96
scene.view_settings.view_transform = "Standard"
render = scene.render
render.fps = 24
render.resolution_x, render.resolution_y = 960, 540
render.resolution_percentage = 100
render.image_settings.media_type = "VIDEO"
render.image_settings.file_format = "FFMPEG"
render.ffmpeg.format = "MPEG4"
render.ffmpeg.codec = "H264"
render.ffmpeg.constant_rate_factor = "HIGH"
render.ffmpeg.audio_codec = "NONE"
render.filepath = str(root / "dance.mp4")
render.use_file_extension = True
editor = scene.sequence_editor_create()
for i in range(1, 97):
    path = frames / f"frame-{i:04}.png"
    if not path.is_file():
        raise FileNotFoundError(path)
    if i == 1:
        strip = editor.strips.new_image("Stereo", str(path), 1, 1)
    else:
        strip.elements.append(path.name)
strip.frame_final_duration = 96
