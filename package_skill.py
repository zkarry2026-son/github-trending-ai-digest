"""Package only the files needed by the installed skill."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / 'skills' / 'github-trending-digest'
FILES = ('SKILL.md', 'LICENSE', 'agents/openai.yaml', 'scripts/trending_digest.py',
         'assets/template.html')


def package(target):
    with ZipFile(target, 'w', ZIP_DEFLATED) as bundle:
        for name in FILES:
            bundle.write(SKILL / name, f'{SKILL.name}/{name}')


if __name__ == '__main__':
    destination = ROOT / 'github-trending-digest-v0.3.zip'
    package(destination)
    print(destination)
