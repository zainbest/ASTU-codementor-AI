import zipfile, os, hashlib, shutil, json, re
from pathlib import Path
import fitz
from docx import Document as DocxDocument
from pptx import Presentation
from bs4 import BeautifulSoup

base=Path('/mnt/data/astu_codementor_ai')
archives={'python':'/mnt/data/py (2).zip','cpp':'/mnt/data/C++.zip','dsa':'/mnt/data/Dsa.zip'}
report=[]
for subject,archive in archives.items():
    dest=base/'data'/'raw'/subject
    dest.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        z.extractall(dest)
    # nested Python archive
    nested=list(dest.rglob('*.zip'))
    for nz in nested:
        ndest=nz.parent/(nz.stem+'_extracted')
        ndest.mkdir(exist_ok=True)
        try:
            with zipfile.ZipFile(nz) as z: z.extractall(ndest)
        except Exception as e: print('nested fail',nz,e)
    for f in sorted(dest.rglob('*')):
        if not f.is_file() or f.suffix.lower()=='.zip': continue
        rel=str(f.relative_to(dest))
        ext=f.suffix.lower(); text=''; pages=0; err=''
        try:
            if ext=='.pdf':
                doc=fitz.open(f); pages=len(doc); text='\n'.join(p.get_text('text') for p in doc)
            elif ext=='.docx':
                d=DocxDocument(f); text='\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(' | '.join(c.text for c in r.cells) for t in d.tables for r in t.rows)
            elif ext=='.pptx':
                prs=Presentation(f); pages=len(prs.slides); text='\n'.join(sh.text for sl in prs.slides for sh in sl.shapes if hasattr(sh,'text_frame'))
            elif ext=='.ppt':
                text=''; err='legacy .ppt requires conversion/LibreOffice or OCR'
            elif ext in ('.html','.htm'):
                text=BeautifulSoup(f.read_text(errors='ignore'),'html.parser').get_text(' ',strip=True)
            elif ext in ('.jpg','.jpeg','.png'):
                err='image requires OCR/vision inspection'
            else: err='unsupported extension'
        except Exception as e: err=f'{type(e).__name__}: {e}'
        words=len(re.findall(r'\S+',text))
        report.append({'subject':subject,'file':rel,'ext':ext,'bytes':f.stat().st_size,'pages_or_slides':pages,'extracted_words':words,'status':'text' if words>=30 else ('low_text' if words else 'needs_ocr_or_conversion'),'error':err,'preview':re.sub(r'\s+',' ',text)[:450]})
# exact duplicate hashes per subject
for subject in archives:
    groups={}
    for r in report:
        if r['subject']!=subject: continue
        f=base/'data'/'raw'/subject/r['file']
        h=hashlib.sha256(f.read_bytes()).hexdigest()
        groups.setdefault(h,[]).append(r['file'])
    for files in groups.values():
        if len(files)>1:
            for r in report:
                if r['subject']==subject and r['file'] in files: r['duplicate_group']=files
out=base/'reports'/'file_inspection.json'
out.write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('EXTRACTED REPORT',out,'records',len(report))
for s in archives:
    rr=[r for r in report if r['subject']==s]
    print('\n',s,'files',len(rr),'text ready',sum(r['status']=='text' for r in rr),'low text',sum(r['status']=='low_text' for r in rr),'OCR/conversion',sum(r['status']=='needs_ocr_or_conversion' for r in rr),'exact duplicate files',sum('duplicate_group' in r for r in rr))
    for r in rr:
        if r['status']!='text' or 'duplicate_group' in r:
            print(r['file'],'|',r['status'],'| words',r['extracted_words'],'|',r.get('duplicate_group',''),r['error'])
print('\nSAMPLES')
for r in report:
 if r['status']=='text' and r['extracted_words']>100:
  print('\n--',r['subject'],r['file'],'pages/slides',r['pages_or_slides'],'words',r['extracted_words'],'\n',r['preview'][:300])
  if sum(1 for x in report[:report.index(r)+1] if x['status']=='text' and x['extracted_words']>100)>=2: break
