"""Read upstream metadata only. Never execute upstream code during discovery."""
import json, subprocess, pathlib, os, difflib

def api(path):
    return json.loads(subprocess.check_output(['gh','api','repos/'+path]))

old = pathlib.Path('sources.lock').read_text().splitlines(True)
new = []
for line in old:
    name, repo, branch, commit = line.split()
    latest = api(repo+'/commits/'+branch)['sha']
    new.append(f'{name} {repo} {branch} {latest}\n')
    print(name,commit,latest)
    if latest != commit:
        print(f'https://github.com/{repo}/compare/{commit}...{latest}')
        if name=='ks':
            print('旧版 KernelSU main 变化仅提示，禁止自动跨版本替换')
            new[-1]=line
nova = api('SukiSU-Nova/SukiSU-Nova/releases/latest')
print('Nova',nova['tag_name'],nova['html_url'],'锁定观察版本 v3.0.0，Linux 4.9 未通过支持检查')
print('Linux stable 4.9.337',api('gregkh/linux/commits/v4.9.337')['sha'])
print('Android 公告', 'https://source.android.com/docs/security/bulletin')
print(''.join(difflib.unified_diff(old,new,'a/sources.lock','b/sources.lock')))
if old != new:
    pathlib.Path('sources.candidate').write_text(''.join(new))
