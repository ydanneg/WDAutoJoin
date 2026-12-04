"""Build the Windows executable, deriving release versions from Git tags."""
import argparse
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def parse_version(tag):
    match = re.fullmatch(r'v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', tag)
    if not match:
        raise ValueError('Expected a version tag such as v0.0.1')
    parts = tuple(int(part) for part in match.groups())
    if any(part > 65535 for part in parts):
        raise ValueError('Windows version components must not exceed 65535')
    return parts


def version_info(tag):
    parts = parse_version(tag)
    version = '.'.join(map(str, parts))
    return f'''VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={(*parts, 0)!r},
    prodvers={(*parts, 0)!r},
    mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable('040904B0', [
        StringStruct('FileDescription', 'WDAutoJoin'),
        StringStruct('FileVersion', {version!r}),
        StringStruct('InternalName', 'WDAutoJoin'),
        StringStruct('OriginalFilename', 'WDAutoJoin.exe'),
        StringStruct('ProductName', 'WDAutoJoin'),
        StringStruct('ProductVersion', {version!r})
      ])
    ]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
'''


def local_tag():
    try:
        tag = subprocess.check_output(
            ['git', 'describe', '--tags', '--exact-match'], cwd=ROOT,
            text=True, stderr=subprocess.DEVNULL,
        ).strip()
        parse_version(tag)
        return tag
    except (OSError, subprocess.CalledProcessError, ValueError):
        return '0.0.0'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tag', help='Release tag, for example v0.0.1')
    parser.add_argument('--distpath', default='dist', help='Output directory')
    args = parser.parse_args()
    tag = args.tag if args.tag is not None else local_tag()
    try:
        resource = version_info(tag)
    except ValueError as error:
        parser.error(str(error))
    resource_path = ROOT / 'build' / 'version-info.txt'
    resource_path.parent.mkdir(parents=True, exist_ok=True)
    resource_path.write_text(resource, encoding='utf-8')
    subprocess.run([
        sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean',
        '--onefile', '--windowed', '--name', 'WDAutoJoin',
        '--version-file', str(resource_path), '--distpath', args.distpath,
        '--paths', str(ROOT / 'src'),
        str(ROOT / 'src' / 'wd_autojoin' / '__main__.py'),
    ], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
