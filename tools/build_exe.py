# 제출용 실행 파일 패키지를 만든다. (Windows, PyInstaller 필요: pip install pyinstaller)
#
#   python tools/build_exe.py
#
# 결과:
#   dist/SWAP_ARENA/            SWAP_ARENA.exe, _internal/(파이썬, SDL 등), resource/, README.md
#   dist/SWAP_ARENA.zip         위 폴더를 압축한 제출용 파일 (압축을 풀고 SWAP_ARENA.exe 실행)
#
# - 파이썬이 설치되지 않은 PC에서도 실행된다.
# - 리소스는 exe 옆 resource/ 폴더에서 읽고, 최고 점수는 exe 옆 data/highscore.json에 저장한다.
#   (개발 중 기록인 data/highscore.json은 넣지 않으므로 처음 실행하면 최고 점수 0에서 시작한다)
# - 아이콘은 플레이어 이미지(resource/image/player/south.png)로 만든다.

import os
import shutil
import struct
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = 'SWAP_ARENA'
BUILD_DIR = os.path.join(ROOT, 'build')
DIST_DIR = os.path.join(ROOT, 'dist')
APP_DIR = os.path.join(DIST_DIR, NAME)


def make_icon(png_path, ico_path):
    """PNG 한 장을 그대로 담은 .ico를 만든다. (Windows Vista 이후는 PNG 아이콘을 읽을 수 있다)"""
    with open(png_path, 'rb') as f:
        png = f.read()
    width, height = struct.unpack('>II', png[16:24])   # PNG IHDR의 가로, 세로
    header = struct.pack('<HHH', 0, 1, 1)               # 예약, 형식(1 = 아이콘), 이미지 수
    entry = struct.pack('<BBBBHHII', width % 256, height % 256, 0, 0, 1, 32, len(png), 6 + 16)
    with open(ico_path, 'wb') as f:
        f.write(header + entry + png)


def run_pyinstaller(icon):
    cmd = [
        sys.executable, '-m', 'PyInstaller', os.path.join(ROOT, 'main.py'),
        '--name', NAME,
        '--noconfirm', '--clean',
        '--windowed',                         # 콘솔 창 없이 게임 창만 띄운다
        '--icon', icon,
        '--collect-data', 'pico2d',           # pico2d에 들어 있는 기본 한글 폰트
        '--collect-binaries', 'sdl2dll',      # SDL2, SDL2_image, SDL2_mixer, SDL2_ttf DLL
        '--distpath', DIST_DIR,
        '--workpath', os.path.join(BUILD_DIR, 'work'),
        '--specpath', BUILD_DIR,
    ]
    subprocess.run(cmd, check=True, cwd=ROOT)


def copy_files():
    shutil.copytree(os.path.join(ROOT, 'resource'), os.path.join(APP_DIR, 'resource'), dirs_exist_ok=True)
    shutil.copy2(os.path.join(ROOT, 'README.md'), APP_DIR)
    shutil.copytree(os.path.join(ROOT, 'docs'), os.path.join(APP_DIR, 'docs'), dirs_exist_ok=True)


def make_zip():
    zip_path = os.path.join(DIST_DIR, NAME + '.zip')
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for folder, _, files in os.walk(APP_DIR):
            for name in files:
                path = os.path.join(folder, name)
                z.write(path, os.path.relpath(path, DIST_DIR))
    return zip_path


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    icon = os.path.join(BUILD_DIR, 'icon.ico')
    make_icon(os.path.join(ROOT, 'resource', 'image', 'player', 'south.png'), icon)
    run_pyinstaller(icon)
    copy_files()
    zip_path = make_zip()
    size = os.path.getsize(zip_path) / 1024 / 1024
    print(f'\n완료: {os.path.join(APP_DIR, NAME + ".exe")}')
    print(f'제출용 압축 파일: {zip_path} ({size:.1f} MB)')


if __name__ == '__main__':
    main()
