"""Copy renders from out/ into videos/ and audio/, and cut the 14 shot files."""
import os, shutil, subprocess
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
for d in ('videos/shots', 'audio'): os.makedirs(d, exist_ok=True)
ff = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
for src, dst in (('scene04_full_sound.mp4', 'videos/scene04_v8_environment_with_temp_audio.mp4'), ('scene04_full.mp4', 'videos/scene04_v8_environment_silent.mp4'),
                 ('plate.mp4', 'videos/scene04_v8_clean_plate.mp4'), ('fx_alpha.mov', 'videos/scene04_v8_fx_alpha.mov'), ('scene04_full_temp_audio.wav', 'audio/scene04_v8_temp_audio.wav')):
    shutil.copy('out/' + src, dst)
ff('-i', 'out/guide.mp4', '-i', 'out/scene04_full_temp_audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'videos/scene04_v8_blocking_preview_boxes.mp4')
starts = [(0, 'refusal'), (48, 'breakout'), (120, 'wallkick'), (168, 'flurry'), (240, 'tail_grab'), (304, 'slam'), (360, 'chase'), (432, 'car'),
          (480, 'balcony'), (544, 'drop'), (596, 'catch'), (640, 'throw'), (660, 'collapse'), (708, 'rise'), (768, None)]
for i, ((a, n), (b, _)) in enumerate(zip(starts, starts[1:])):
    ff('-i', 'videos/scene04_v8_environment_with_temp_audio.mp4', '-ss', f'{a / 24:.6f}', '-t', f'{(b - a) / 24:.6f}', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
       f'videos/shots/S4_{i + 1:02d}_{n}_f{a}-{b - 1}.mp4')
