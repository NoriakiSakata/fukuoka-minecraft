"""PRの本文に載せる画像を、画像だけのブランチに置き、本文に貼るMarkdownを出す。使い方: python3 weekly/pr_images.py 建物の名前 画像.png…
mainや作業のブランチに画像を残さないため、つながりのない claude/pr-images に入れる。このブランチを消すと、PRの画像も見えなくなる。"""
import os, re, shutil, subprocess, sys, tempfile
BRANCH = 'claude/pr-images'
def git(*a, d=None, ok=False):
    r = subprocess.run(['git', *a], cwd=d, capture_output=True, text=True)
    if r.returncode and not ok: raise SystemExit(f'git {a[0]} に失敗しました\n{r.stderr}')
    return r.stdout.strip()
def main(name, files):
    lost = [f for f in files if not os.path.isfile(f) or not f.endswith('.png')]
    if not files or lost: raise SystemExit('PNGの画像を指定してください: '+' '.join(lost))
    repo = re.search(r'([^/:]+/[^/]+?)(\.git)?/?$', git('remote', 'get-url', 'origin'))[1]
    old = git('ls-remote', 'origin', f'refs/heads/{BRANCH}').split('\t')[0]; tmp = tempfile.mkdtemp(); d = f'{tmp}/w'
    if old: git('fetch', '-q', 'origin', old)
    try:
        git('worktree', 'add', '-q', '--detach', d, old or 'HEAD')
        if not old: git('checkout', '-q', '--orphan', 'pr-images-new', d=d); git('rm', '-rfq', '.', d=d)
        os.makedirs(f'{d}/{name}', exist_ok=True)
        for f in files: shutil.copy(f, f'{d}/{name}/')
        git('add', '-A', d=d)
        if git('status', '--porcelain', d=d): git('commit', '-qm', f'{name} の予想図', d=d)
        sha = git('rev-parse', 'HEAD', d=d); git('push', '-q', 'origin', f'{sha}:refs/heads/{BRANCH}', d=d)
    finally: git('worktree', 'remove', '--force', d, ok=True); git('branch', '-D', 'pr-images-new', ok=True); shutil.rmtree(tmp, ignore_errors=True)
    for f in files: b = os.path.basename(f); print(f'![{b[:-4]}](https://raw.githubusercontent.com/{repo}/{sha}/{name}/{b})')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
