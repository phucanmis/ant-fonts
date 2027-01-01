"""Publish the reviewed Ant Fonts 1.2.0 files from this archive without editing a local checkout."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, hashlib, json, shutil, subprocess as sp, sys, zipfile
BASE = '3aeb225830a9a2cecb8fade050f6b2977c47d9ca'
TAG = 'v1.2.0'
REPO = 'phucanmis/ant-fonts'
ROOT = 'ant-fonts/'
URL = 'https://github.com/' + REPO + '.git'

def check_files(z):
    files = json.loads(z.read('publish-files.json'))
    if len(files) != 48:
        sys.exit('Danh sách tệp không đúng.')
    for p, digest in files.items():
        if not p or p.startswith(('/', '.')) or '..' in p or chr(92) in p or ':' in p:
            sys.exit('Đường dẫn không hợp lệ.')
        if hashlib.sha256(z.read(ROOT+p)).hexdigest() != digest:
            sys.exit('Tệp đã thay đổi: ' + p)
    return files

def publish(z, files, repo, auth, ref):
    with TemporaryDirectory(prefix='ant-fonts-') as tmp:
        def git(*args):
            return sp.run(['git',*auth,*args],cwd=tmp,check=True,text=True,stdout=sp.PIPE).stdout.strip()
        git('clone','--quiet','--branch','main','--single-branch','--no-tags',repo,'.')
        current = git('rev-parse','HEAD')
        if git('ls-remote','--tags','origin','refs/tags/'+TAG):
            sys.exit('Tag v1.2.0 đã tồn tại. Không có gì được ghi đè.')
        if current != ref:
            if not all((Path(tmp)/p).is_file() and hashlib.sha256((Path(tmp)/p).read_bytes()).hexdigest()==d for p,d in files.items()):
                sys.exit('main có thay đổi mới. Dừng để tránh ghi đè. HEAD = ' + current)
        else:
            for p in files:
                dest = Path(tmp)/p
                if dest.resolve() != dest or not dest.parent.is_dir():
                    sys.exit('Cấu trúc repo đã thay đổi: ' + p)
                dest.write_bytes(z.read(ROOT+p))
            git('add','--',*files)
            if set(git('diff','--cached','--name-only').splitlines()) != set(files):
                sys.exit('Danh sách thay đổi không khớp. Không push.')
            git('diff','--cached','--check')
            git('commit','-m','Refine Ant Sans UI proportions and Vietnamese marks for 1.2.0')
        sha = git('rev-parse','HEAD')
        git('tag',TAG,sha)
        git('push','--atomic','origin','HEAD:refs/heads/main','refs/tags/'+TAG+':refs/tags/'+TAG)
        refs = dict(reversed(row.split()) for row in git('ls-remote','origin','refs/heads/main','refs/tags/'+TAG).splitlines())
        if any(refs.get(r)!=sha for r in ['refs/heads/main','refs/tags/'+TAG]):
            sys.exit('Cần kiểm tra lại main và tag trên GitHub. Commit dự kiến ' + sha)
        print('Đã xác minh main và v1.2.0 cùng trỏ đến ' + sha)
        print('https://github.com/'+REPO+'/actions')
        print('https://cdn.jsdelivr.net/gh/'+REPO+'@1/sapvn4all.css')

def main():
    parser = argparse.ArgumentParser(description='Ant Fonts 1.2.0 • Kiểm tra hoặc cập nhật main và tag trên GitHub.')
    parser.add_argument('--publish',action='store_true',help='Đẩy main và tag v1.2.0 lên GitHub.')
    parser.add_argument('--ssh',action='store_true',help='Dùng Git qua SSH thay cho HTTPS.')
    args = parser.parse_args()
    with zipfile.ZipFile(sys.argv[0]) as z:
        files = check_files(z)
        print('Đã kiểm tra 48 tệp cập nhật.',flush=True)
        if not args.publish:
            print('Chưa thay đổi GitHub. Thêm --publish để cập nhật main và v1.2.0.')
            return
        if not shutil.which('git'):
            sys.exit('Cần cài Git trước khi chạy.')
        repo, auth = URL, []
        if args.ssh:
            repo = 'git@github.com:'+REPO+'.git'
        elif shutil.which('gh') and sp.run(['gh','auth','status','--hostname','github.com'],stdout=sp.DEVNULL,stderr=sp.DEVNULL).returncode == 0:
            auth = ['-c','credential.https://github.com.helper=','-c','credential.https://github.com.helper=!gh auth git-credential']
            login = sp.check_output(['gh','api','user','--jq','.login'],text=True).strip()
            if login.lower() != 'phucanmis':
                sys.exit('Hãy chọn tài khoản phucanmis bằng gh auth switch trước.')
            if sp.run(['git','config','--get','user.name'],stdout=sp.DEVNULL).returncode:
                auth += ['-c','user.name=phucanmis']
            if sp.run(['git','config','--get','user.email'],stdout=sp.DEVNULL).returncode:
                auth += ['-c','user.email=49446100+phucanmis@users.noreply.github.com']
        publish(z, files, repo, auth, BASE)
if __name__=='__main__':
    try:
        main()
    except sp.CalledProcessError as e:
        sys.exit('Lệnh Git hoặc GitHub lỗi. Kiểm tra quyền ghi, cấu hình Git và trạng thái main/tag trước khi thử lại. Mã lỗi ' + str(e.returncode))
