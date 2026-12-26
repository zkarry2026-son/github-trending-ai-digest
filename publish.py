"""Publish one validated standard issue to a separate GitHub Pages repository."""
import argparse
from datetime import datetime
from pathlib import Path
import os
import subprocess
import tempfile

from digest import engine

ROOT = Path(__file__).resolve().parent / '.daily'
REMOTE = 'git@github.com:zkarry2026-son/github-trending-digest-pages.git'
URL = 'https://zkarry2026-son.github.io/github-trending-digest-pages/'


def issue(day):
    path = ROOT / 'archive' / (day + '.html')
    if path.is_symlink() or (ROOT / '.sources/active.json').exists():
        raise ValueError('当天任务未完成或归档不可信')
    _, data = engine.read_archive(path)
    if any(group['time'][:10] != day for group in data.values()):
        raise ValueError('榜单日期不一致')
    return data


def render_site(folder, day, data):
    # The only history eligible for re-publication is already on the public branch.
    archive = folder / 'archive'
    if any((folder / f).is_symlink() for f in ('archive', 'index.html', '.nojekyll')):
        raise ValueError('目标路径异常')
    previous = []
    for path in sorted(archive.glob('*.html'), reverse=True):
        if path.is_symlink() or path.stem > day:
            raise ValueError('公开归档异常或时间晚于本期')
        if path.stem != day:
            previous.append(engine.read_archive(path))
    engine.write(archive / (day + '.html'), engine.page('standard', data))
    engine.write(folder / 'index.html', engine.page('standard', data, previous))
    engine.write(folder / '.nojekyll', '')


def publish(day, data):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / 'site'
        env = dict(os.environ, GIT_TERMINAL_PROMPT='0',
                   GIT_SSH_COMMAND='ssh -o BatchMode=yes -o StrictHostKeyChecking=yes '
                                   '-o ConnectTimeout=15 -o ServerAliveInterval=10 -o ServerAliveCountMax=3')

        def git(*args, cwd=folder):
            return subprocess.run(['git', *args], cwd=cwd, env=env, check=True,
                                  timeout=150, stdout=subprocess.PIPE, text=True).stdout.strip()

        git('-c', 'init.defaultBranch=main', 'clone', '--depth=1', REMOTE, str(folder), cwd=tmp)
        if git('branch', '--show-current') != 'main':
            raise ValueError('发布仓库默认分支应为 main')
        render_site(folder, day, data)
        git('add', '--', '.nojekyll', 'index.html', f'archive/{day}.html')
        if git('diff', '--cached', '--name-only'):
            git('-c', 'user.name=zkarry2026-son',
                '-c', 'user.email=zkarry2026-son@users.noreply.github.com',
                'commit', '-m', '开源速览 ' + day)
            git('push', REMOTE, 'HEAD:refs/heads/main')
        print('网页仓库版本', git('rev-parse', 'HEAD'), URL)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--publish', action='store_true', help='上传当天标准版到公开网页仓库')
    args = parser.parse_args()
    today = datetime.now(engine.CLOCK).date().isoformat()
    current = issue(today)
    print(today, {k: len(group['rows']) for k, group in current.items()})
    if args.publish:
        publish(today, current)
    else:
        print('仅检查，未发布')
