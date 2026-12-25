from pathlib import Path
import bpy
import os

root = Path(__file__).resolve().parent
frames = Path(os.environ.get("STEREO_OUTPUT", root)) / "night"
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 192
scene.view_settings.view_transform = "Standard"
render = scene.render
render.fps = 24
render.resolution_x, render.resolution_y = 768, 432
render.resolution_percentage = 100
render.image_settings.media_type = "VIDEO"
render.image_settings.file_format = "FFMPEG"
render.ffmpeg.format = "MPEG4"
render.ffmpeg.codec = "H264"
render.ffmpeg.constant_rate_factor = "MEDIUM"
render.ffmpeg.audio_codec = "AAC"
render.ffmpeg.audio_bitrate = 96
render.ffmpeg.audio_mixrate = 48000
render.filepath = str(root / "night.mp4")
render.use_file_extension = True
editor = scene.sequence_editor_create()
for i in range(1, 193):
    path = frames / f"frame-{i:04}.png"
    if not path.is_file():
        raise FileNotFoundError(path)
    if i == 1:
        strip = editor.strips.new_image("Stereo", str(path), 1, 1, fit_method="FIT")
    else:
        strip.elements.append(path.name)
strip.frame_final_duration = 192
editor.strips.new_sound("Music box", str(frames.parent / "bells.wav"), 2, 1)


