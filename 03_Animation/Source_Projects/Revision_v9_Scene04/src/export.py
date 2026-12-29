"""Copy renders from out/ into videos/ and audio/, and cut the 14 shot files."""
import os, shutil, subprocess
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
for d in ('videos/shots', 'audio'): os.makedirs(d, exist_ok=True)
ff = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
for src, dst in (('scene04_full_sound.mp4', 'videos/scene04_v9_environment_with_temp_audio.mp4'), ('scene04_full.mp4', 'videos/scene04_v9_environment_silent.mp4'),
                 ('plate.mp4', 'videos/scene04_v9_clean_plate.mp4'), ('fx_alpha.mov', 'videos/scene04_v9_fx_alpha.mov'), ('scene04_full_temp_audio.wav', 'audio/scene04_v9_temp_audio.wav'),
                 *((f'matte_{n}.mov', f'videos/scene04_v9_matte_{n}.mov') for n in ('car', 'balcony_rail', 'shopfront', 'rubble'))):
    shutil.copy('out/' + src, dst)
starts = [(0, 'refusal'), (48, 'breakout'), (120, 'wallkick'), (168, 'flurry'), (240, 'tail_grab'), (304, 'slam'), (360, 'chase'), (432, 'car'),
          (480, 'balcony'), (544, 'drop'), (596, 'catch'), (640, 'throw'), (660, 'collapse'), (708, 'rise'), (768, None)]
for i, ((a, n), (b, _)) in enumerate(zip(starts, starts[1:])):
    ff('-i', 'videos/scene04_v9_environment_with_temp_audio.mp4', '-ss', f'{a / 24:.6f}', '-t', f'{(b - a) / 24:.6f}', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
       f'videos/shots/S4_{i + 1:02d}_{n}_f{a}-{b - 1}.mp4')
