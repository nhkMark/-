"""Build the public Pages directory from IT-managed notices. Python 3.10+."""
import csv
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
HK = dt.timezone(dt.timedelta(hours=8))
today = dt.datetime.now(HK).date()
reviewed = Path('reviewed')
with (reviewed/'notices.csv').open(encoding='utf-8-sig', newline='') as f:
    originals = {r['id']: r for r in csv.DictReader(f)}
office = shutil.which('soffice') or shutil.which('libreoffice') or Path(os.getenv('ProgramFiles','C:/Program Files'))/'LibreOffice/program/soffice.exe'

def classify(title):
    for pattern, group in [('健康|疫苗|流感','健康'),('中學學位|升中','升中'),('活動|比賽|義工|種植','活動'),('學習|閱讀|功課','學習')]:
        if re.search(pattern,title):
            return group
    return '校務'

def first_commit(path):
    # Keep an undated upload's original date across scheduled rebuilds.
    if shutil.which('git'):
        result = subprocess.run(['git','log','-1','--diff-filter=A','--format=%at','--',str(path)],capture_output=True,text=True)
        if result.stdout.strip().isdigit():
            return dt.datetime.fromtimestamp(int(result.stdout),HK).date()
    return dt.datetime.fromtimestamp(path.stat().st_mtime,HK).date()

def parse(p):
    stem=p.stem
    legacy=re.fullmatch(r'(\d{4})-(zh|en|attachment)',stem)
    if legacy and legacy[1] in originals:
        return legacy[1],legacy[2],'',None,''
    m=re.fullmatch(r'(?:(\d{4}-\d\d-\d\d)[ _-]+)?(?:通告\s*)?(\d{4})(?!\d)(.*)',stem)
    if not m:
        raise ValueError('未能辨認編號 '+p.name)
    explicit=dt.date.fromisoformat(m[1]) if m[1] else None
    extra=m[3]
    year=re.match(r'[-_](\d{4})(?!\d)',extra)
    if year and year[1]!='2627':
        raise ValueError('本專案只適用於 2627 學年 '+p.name)
    title=re.search('【([^】]+)】',extra)
    tail=extra.split('】')[-1].strip()
    if re.search(r'附件|attachment|annex',tail,re.I):
        lang='attachment'
    elif re.search(r'(?:eng(?:lish)?|[-_ ]en)$',tail,re.I):
        lang='en'
    else:
        lang='zh'
    category=re.search(r'〔(校務|健康|升中|學習|活動)〕',extra)
    return m[2],lang,title[1].strip() if title else '',explicit,category[1] if category else ''

def pdf_bytes(path, raw, key):
    if path.suffix.lower()=='.pdf':
        return raw
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp).resolve()
        local=work/('notice'+path.suffix.lower())
        local.write_bytes(raw)
        subprocess.run([str(office),'-env:UserInstallation='+(work/'user').as_uri(),
                        '--headless','--convert-to','pdf','--outdir',str(work),str(local)],
                        check=True,timeout=150)
        return (work/'notice.pdf').read_bytes()

def asset(folder,key,ext,data):
    filename=f'{key}-{hashlib.sha256(data).hexdigest()[:12]}{ext}'
    (folder/filename).write_bytes(data)
    return {'file':filename,'bytes':len(data)}

def build(dest):
    groups={}
    for p in sorted(Path('notices').iterdir()):
        if p.name.startswith(('.','~$')):continue
        if p.is_symlink() or not p.is_file() or p.suffix.lower() not in ('.doc','.docx','.pdf'):
            raise ValueError('不支援的檔案 '+p.name)
        number,lang,title,date,category=parse(p)
        g=groups.setdefault(number,{})
        if lang in g:
            raise ValueError('重複語言或附件，請保留一份 '+number+' '+lang)
        g[lang]=(p,title,date,category)
    folder=dest/'files'
    folder.mkdir(parents=True)
    entries=[]
    for number,g in groups.items():
        primary=g.get('zh') or g.get('en')
        if not primary:
            raise ValueError('欠缺通告原稿 '+number)
        original=originals.get(number,{})
        title=primary[1] or original.get('title')
        if not title:
            raise ValueError('檔名需要【標題】 '+primary[0].name)
        dates={r[2] for r in g.values() if r[2]}
        if len(dates)>1:raise ValueError('同一通告的日期不同 '+number)
        pub=next(iter(dates)) if dates else dt.date.fromisoformat(original['date']) if original else first_commit(primary[0])
        if pub>today:continue
        english=g.get('en',(None,'',None,None))[1]
        if not english or english==title:english=original.get('english','')
        entry=dict(id=number,date=pub.isoformat(),category=primary[3] or original.get('category') or classify(title),
                   title=title,english=english,files={})
        for lang in ['zh','en','attachment']:
            if lang not in g:continue
            p=g[lang][0]
            key=number+'-'+lang
            ext=p.suffix.lower()
            raw=p.read_bytes()
            signature={'.doc':bytes.fromhex('d0cf11e0a1b11ae1'),'.docx':b'PK\x03\x04','.pdf':b'%PDF-'}[ext]
            if not raw.startswith(signature):raise ValueError('檔案格式不符 '+p.name)
            pdf=pdf_bytes(p,raw,key)
            if not pdf.startswith(b'%PDF-') or b'%%EOF' not in pdf[-2048:]:
                raise ValueError('PDF 轉檔失敗 '+p.name)
            result={'pdf':asset(folder,key,'.pdf',pdf)}
            entry['files'][lang]=result
        entries.append(entry)
    entries.sort(key=lambda n:(n['date'],n['id']),reverse=True)
    (dest/'notices.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf8')
    shutil.copyfile('web/School-Notices.html',dest/'index.html')
    print(f'{len(entries)} notices, {len(list(folder.iterdir()))} published files')

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        stage=Path(tmp)/'site'
        build(stage)
        dest=ROOT/'dist'
        if dest.exists(): shutil.rmtree(dest)
        stage.rename(dest)
