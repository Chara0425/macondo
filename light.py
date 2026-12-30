"""Lets the game itself, with the mod, work out the light of every chunk of the map, so that nothing has to be made ready while one walks.
python light.py <the save as built> <new folder for the finished one> [--mod <mod project>] [--gradle <gradle>]
The game runs as a server without a window in <mod project>/run, which is taken away again; for that the script writes eula=true, that is, agrees to Minecraft's EULA."""
import argparse
import os
import shutil
import subprocess
import sys
import threading
import time

FAR = 2048                                            # the empty land lies this far east of the town (rules.FAR)
SETTINGS = 'online-mode=false\nserver-ip=127.0.0.1\nserver-port=25599\npause-when-empty-seconds=0\nmax-tick-time=-1\nview-distance=4\nsimulation-distance=4\nlevel-name=world\n'      # a server without players must not fall asleep


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('built'); ap.add_argument('new'); ap.add_argument('--mod', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mod')); ap.add_argument('--gradle', default='gradle.bat' if os.name == 'nt' else 'gradle'); o = ap.parse_args()
    if os.path.exists(o.new): sys.exit('这个文件夹已经有了，换个名字：' + o.new)
    run = os.path.join(o.mod, 'run'); shutil.rmtree(run, ignore_errors=True); shutil.copytree(o.built, os.path.join(run, 'world'))
    with open(os.path.join(run, 'eula.txt'), 'w') as f: f.write('eula=true\n')
    with open(os.path.join(run, 'server.properties'), 'w') as f: f.write(SETTINGS)
    p = subprocess.Popen([o.gradle, '--console=plain', 'runServer'], cwd=o.mod, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    say = lambda s: (p.stdin.write(s + '\n'), p.stdin.flush()); bad = 0
    for l in p.stdout:
        if 'BUILD FAILED' in l: sys.exit(l)
        if 'Done (' in l: break
    def read():
        nonlocal bad
        for l in p.stdout: bad += 'ERROR' in l or 'Exception' in l
    t = threading.Thread(target=read); t.start(); time.sleep(2)
    for far in (0, FAR):
        if not os.path.exists(os.path.join(run, 'world', 'region', f'r.{far // 512}.0.mca')): continue
        for x in range(-512, 512, 256):
            for z in range(-512, 512, 256): a = f'{x + far} {z} {x + far + 255} {z + 255}'; say('forceload add ' + a); time.sleep(3.6); say('forceload remove ' + a)      # 256 chunks at a time, more it does not take
    say('save-all flush'); time.sleep(4); say('stop'); p.wait(); t.join(); shutil.copytree(o.built, o.new)
    for d in ('region', 'entities', 'poi'):                                    # only the chunks: what a server leaves round them stays behind
        os.makedirs(os.path.join(o.new, d), exist_ok=True)
        for f in os.listdir(os.path.join(o.built, 'region')):
            q = os.path.join(run, 'world', d, f)
            if os.path.exists(q) and os.path.getsize(q): shutil.copy(q, os.path.join(o.new, d, f))
    shutil.rmtree(run, ignore_errors=True); print('light: done,', bad, 'errors in the log,', sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(o.new) for f in fs) // 1000000, 'MB')


if __name__ == '__main__': main()
