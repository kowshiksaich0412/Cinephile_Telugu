"""Local validation; no website runtime dependencies."""
from pathlib import Path
from html.parser import HTMLParser
import csv
import hashlib
import json
import re
import os
from urllib.parse import urlsplit
from datetime import date
from datetime import datetime
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
errors = []

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.ids=set(); self.h1=0; self.in_title=False
        self.title=''; self.images=[]; self.times=[]; self.data=[]; self.structured=False; self.json=''
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag == 'h1': self.h1 += 1
        if tag == 'title': self.in_title=True
        if 'id' in a:
            if a['id'] in self.ids: errors.append('Duplicate HTML id: '+a['id'])
            self.ids.add(a['id'])
        if tag in ('a','link','script','img'):
            v=a.get('href') or a.get('src')
            if v: self.links.append(v)
        if tag == 'img': self.images.append(a)
        if tag == 'time': self.times.append(a.get('datetime'))
        if tag == 'script' and a.get('type') == 'application/ld+json': self.structured=True
    def handle_endtag(self, tag):
        if tag == 'title': self.in_title=False
        if tag == 'script' and self.structured:
            self.data.append(json.loads(self.json)); self.structured=False; self.json=''
    def handle_data(self, value):
        if self.in_title: self.title += value
        if self.structured: self.json += value

def public_html_files(root):
    # Prune private inspection/browser caches and archived builds before walking.
    # Filtering after rglob still traverses every private directory.
    excluded={'.local','dist','review-screenshots','.git','.codex','.agents','__pycache__'}
    for directory,children,files in os.walk(root):
        children[:]=[name for name in children if name not in excluded and not (Path(directory)/name).is_symlink()]
        for name in files:
            if name.endswith('.html'):yield Path(directory)/name

def check_site(root):
    site_config=json.loads((ROOT/'seo-config.json').read_text(encoding='utf-8'))
    site_prefix=urlsplit(site_config.get('site_url') or '').path.rstrip('/')
    pages={}; count=0
    for file in public_html_files(root):
        if {'.local','dist'}.intersection(file.relative_to(root).parts): continue
        parsed=Page(); source=file.read_text(encoding='utf-8'); parsed.feed(source)
        pages[file.resolve()]=parsed
        if parsed.h1 != 1: errors.append(f'{file}: expected one h1')
        if file.parent.name == 'templates' and 'noindex' not in source: errors.append(f'{file}: template missing noindex')
        for img in parsed.images:
            if not img.get('alt'): errors.append(f'{file}: image missing alt')
            if 'assets/images/reviews/' in img.get('src','') and file.parent.name not in ('reviews','templates') and file.name != 'index.html': errors.append(f'{file}: image outside reviews')
        for link in parsed.links:
            if link.startswith(('https:','http:','mailto:','data:')): continue
            count += 1
            target, _, anchor=link.partition('#')
            if target.startswith('/'):
                if site_prefix:
                    if not target.startswith(site_prefix+'/'):errors.append(f'{file}: URL escapes site subpath: {link}')
                    else:target=target[len(site_prefix):]
                targetpath=(root/target.lstrip('/')).resolve()
            else:targetpath=(file.parent/target).resolve() if target else file.resolve()
            if not targetpath.exists(): errors.append(f'{file}: missing {link}')
            if 'review-screenshots' in link: errors.append(f'{file}: private screenshot reference')
            if anchor and targetpath.suffix == '.html' and targetpath.exists():
                other=Page(); other.feed(targetpath.read_text(encoding='utf-8'))
                if anchor not in other.ids: errors.append(f'{file}: missing fragment {link}')
    titles=[p.title for p in pages.values()]
    if len(titles) != len(set(titles)): errors.append('Duplicate page titles')
    ET.parse(root/'sitemap.xml')
    for file in (root/'assets').rglob('*.svg'): ET.parse(file)
    print(f'{root.name}: {len(pages)} HTML pages, {count} local links/assets checked.')
    return pages

def main(check_deployment=True):
    from importlib.util import spec_from_file_location,module_from_spec
    seo_spec=spec_from_file_location('site_seo',ROOT/'scripts/seo.py');seo=module_from_spec(seo_spec);seo_spec.loader.exec_module(seo)
    production_url=seo.config()
    pages=check_site(ROOT)
    reviews=list(seo.reviews().values())
    private_data=ROOT/'review-import-data.json'
    audit_records=json.loads(private_data.read_text(encoding='utf-8')) if private_data.exists() else []
    if len({r['path'] for r in reviews}) != len(reviews): errors.append('Duplicate imported review path')
    original_urls=[r['url'] for r in reviews if r.get('url')]
    if len(set(original_urls)) != len(original_urls): errors.append('Duplicate original post')
    dates=[]
    archive=(ROOT/'reviews/index.html').read_text(encoding='utf-8')
    for r in reviews:
        if r.get('source_kind')!='manual' and not re.fullmatch(r'https://www\.instagram\.com/p/[A-Za-z0-9_-]{11}/',r.get('url') or ''): errors.append('Truncated or malformed source URL: '+r['title'])
        file=ROOT/r['path']; source=file.read_text(encoding='utf-8'); parsed=pages[file.resolve()]
        expected_times=[r['date']] if r.get('date') else []
        if parsed.times != expected_times: errors.append(f'{file}: original date mismatch')
        for original_date in parsed.times: date.fromisoformat(original_date)
        entities=[entity for value in parsed.data for entity in value.get('@graph',[value])]
        articles=[entity for entity in entities if entity.get('@type')=='Article']
        article=articles[0] if articles else {}
        if len(articles) != 1 or article.get('datePublished') != r.get('date'): errors.append(f'{file}: metadata date mismatch')
        if article.get('author',{}).get('name') != r.get('author','mr_cinephile_telugu'): errors.append(f'{file}: author mismatch')
        if seo.indexing_reason(r['path'],r) and 'noindex,follow' not in source: errors.append(f'{file}: unverified page should be noindex')
        if r.get('url') and r['url'] not in parsed.links: errors.append(f'{file}: source link mismatch')
        if r.get('poster') and not (ROOT/r['poster']).is_file(): errors.append(f'{file}: poster missing')
        if r.get('poster'):
            from html import escape
            social_image=seo.page_url(r['poster'],production_url) if production_url else '../'+r['poster']
            for expected in [f'<meta property="og:image" content="{social_image}">',f'src="../{r["poster"]}"']:
                if expected not in source: errors.append(f'{file}: poster metadata or body image mismatch')
        card_pattern=r'<article class="listing review-listing" data-review[^>]*>.*?</article>'
        matching_cards=[card for card in re.findall(card_pattern,archive,re.S) if 'href="../'+r['path']+'"' in card]
        if len(matching_cards)!=1: errors.append(f'{file}: archive card identity mismatch')
        else:
            card=matching_cards[0]
            card_dates=re.findall(r'<time datetime="([^"]+)"',card)
            if card_dates!=expected_times: errors.append(f'{file}: archive card original date mismatch')
            label=r.get('rating_label') or (r['rating']+'/5' if r.get('rating') is not None else '')
            if label and label not in ''.join(PageText(card).parts): errors.append(f'{file}: archive card rating mismatch')
        plain=''.join(PageText(source).parts)
        for text in r.get('intro',[])+r.get('additional',[])+[t for ts in r['sections'].values() for t in ts]+list(r.get('credits',{}).values()):
            if text not in plain: errors.append(f'{file}: missing transcribed content')
        numbers=re.findall(r'<section class="review-section" id="section-(\d+)"',source)
        if numbers != sorted(k for k,v in r['sections'].items() if v): errors.append(f'{file}: section mapping mismatch')
        if any(not t.strip() for ts in r['sections'].values() for t in ts): errors.append(f'{file}: empty section paragraph')
        if r['rating'] is None:
            if 'class="rating"' in source or 'class="stars"' in source: errors.append(f'{file}: invented rating')
        else:
            n=r['rating']
            if not 0<=float(n)<=5: errors.append(f'{file}: rating outside five-star scale')
            label=r.get('rating_label') or n+'/5'
            from html import escape
            rating_aria=('Provisional rating: ' if r.get('rating_status')=='provisional' else '')+n+' out of 5 stars'
            for expected in [f'<strong>{escape(label)}</strong>', f'--rating:{n}', f'aria-label="{rating_aria}"']:
                if expected not in source: errors.append(f'{file}: rating mismatch')
            if r.get('rating_status')=='provisional' and '<h2>Provisional rating</h2>' not in source:errors.append(f'{file}: provisional rating not labelled')
        sitemap_paths={p for p in (ROOT/'sitemap-pending-paths.txt').read_text().splitlines() if p and not p.startswith('#')}
        if (r['path'] in sitemap_paths)==bool(seo.indexing_reason(r['path'],r)): errors.append(f'{file}: sitemap path does not match indexing policy')
    dates=re.findall(r'<time datetime="([\d-]+)"',archive)
    if dates != sorted(dates,reverse=True): errors.append('Archive not in reverse publication order')
    if len(re.findall('data-review data-title',archive)) != len(reviews): errors.append('Archive count mismatch')
    homepage=(ROOT/'index.html').read_text(encoding='utf-8')
    if homepage.count('class="listing review-listing"') != min(6,len(reviews)): errors.append('Homepage should show latest six review cards')
    newest=sorted([r for r in reviews if r.get('date')],key=lambda r:r['date'],reverse=True)[:6]
    home_cards=re.findall(r'<article class="listing review-listing">(.*?)</article>',homepage)
    for card,r in zip(home_cards,newest):
        if r['path'] not in card or r['date'] not in card: errors.append('Homepage latest dated selection mismatch')
    published={r['path']:r for r in reviews}
    for original in audit_records:
        current=published.get(original['path'])
        if not current or any(current.get(key)!=original.get(key) for key in ('date','rating','rating_status','sections','credits','poster')):
            errors.append(original['title']+': public catalog differs from private source audit')
    sources=list((ROOT/'review-screenshots').glob('*.png'))
    if audit_records and (ROOT/'review-import-report.csv').exists() and sources:
        rows=list(csv.DictReader((ROOT/'review-import-report.csv').open(encoding='utf-8-sig',newline='')))
        sources=list((ROOT/'review-screenshots').glob('*.png'))
        if len(rows)!=len(sources): errors.append('Report does not account for every screenshot')
        if {row['Screenshot filename'] for row in rows}!={s.name for s in sources}: errors.append('Report screenshot identity mismatch')
        if any(not row['Generated HTML path'] or row['Import status'].startswith('Pending') for row in rows): errors.append('Unprocessed source screenshot')
        if sum(row['Import status'].startswith('Imported') for row in rows)!=sum(bool(r.get('source_files')) for r in audit_records): errors.append('Imported count mismatch')
        source_reviews={s:r for r in audit_records for s in r['source_files']}
        for row in rows:
            r=source_reviews.get(row['Screenshot filename'])
            if not r: errors.append('Report contains an unknown review source'); continue
            for column,expected in [('Movie title',r['title']),('Generated HTML path',r['path']),('Poster path',r.get('poster') or ''),('Original Instagram URL',r['url']),('Verification required','Yes' if r.get('missing') else 'No')]:
                if row[column]!=expected:errors.append(f'{r["title"]}: CSV {column} mismatch')
            if r.get('date') and row['Original publication date']!=r['date']:errors.append(r['title']+': CSV date mismatch')
        check_source_evidence(audit_records)
    else:print('Private screenshot audit not present in this checkout; checking the published catalog only.')
    checksums=ROOT/'.local/source-checksums.json'
    if checksums.exists():
        for path,expected in json.loads(checksums.read_text()).items():
            if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=expected: errors.append('Original changed: '+path)
        print(f'Original screenshot integrity: {len(sources)} SHA256 hashes checked.')
    if check_deployment and (ROOT/'dist').exists():
        check_site(ROOT/'dist')
        from importlib.util import spec_from_file_location, module_from_spec
        spec=spec_from_file_location('packager',ROOT/'scripts/prepare-public.py'); module=module_from_spec(spec); spec.loader.exec_module(module)
        allowed={p.relative_to(ROOT).as_posix() for p in module.public_files()}
        actual={p.relative_to(ROOT/'dist').as_posix() for p in (ROOT/'dist').rglob('*') if p.is_file()}
        if actual != allowed: errors.append('Deployment file list differs from explicit allowlist')
        for relative in actual & allowed:
            if (ROOT/relative).read_bytes()!=(ROOT/'dist'/relative).read_bytes():errors.append('Stale public file: '+relative)
        import zipfile
        with zipfile.ZipFile(ROOT/'public-site.zip') as z:
            if set(z.namelist()) != allowed: errors.append('Deployment ZIP differs from explicit allowlist')
            for relative in allowed:
                if z.read(relative)!=(ROOT/relative).read_bytes(): errors.append('Stale ZIP file: '+relative)
        print('Public folder and ZIP match the allowlist; source screenshots and private files excluded.')
    if errors: raise SystemExit('\n'.join(errors))
    print(f'PASS: {len(reviews)} reviews ({sum(r.get("source_kind")!="manual" for r in reviews)} imported); content, dates, ratings, archive order, pending sitemap paths and report counts verified.')

class PageText(HTMLParser):
    def __init__(self,source): super().__init__(); self.parts=[]; self.feed(source)
    def handle_data(self,value): self.parts.append(value)

def check_source_evidence(reviews):
    """Compare imports with independent source OCR plus manually re-read rating evidence.

    Local evidence stays private and is optional outside the authoring workspace.
    OCR corroborates readable publication labels, never supplies invented dates.
    """
    ocr_path=ROOT/'.local/ocr-normalized.json'
    evidence_path=ROOT/'.local/source-rating-evidence.json'
    if not ocr_path.exists() or not evidence_path.exists():return
    ocr={r['source']:r['lines'] for r in json.loads(ocr_path.read_text(encoding='utf-8'))}
    manual=json.loads(evidence_path.read_text(encoding='utf-8'))
    owner_dates=json.loads((ROOT/'.local/owner-confirmed-dates.json').read_text(encoding='utf-8')) if (ROOT/'.local/owner-confirmed-dates.json').exists() else {}
    manual_path=ROOT/'.local/manual-reviews.json'
    authored={r['path']:r for r in json.loads(manual_path.read_text(encoding='utf-8'))} if manual_path.exists() else {}
    month_names='January February March April May June July August September October November December'.replace(' ','|')
    dates_checked=0;confirmed_year_dates=0;confirmed_exact_dates=0;ratings_checked=0
    for r in reviews:
        if r.get('source_kind')=='manual':
            reference=authored.get(r['path'])
            if not reference or any(r.get(k)!=reference.get(k) for k in ('date','rating','rating_status','sections','author')):errors.append(r['title']+': publication differs from owner-supplied review record')
            continue
        lines=ocr[r['source']];visible_dates=[];owner_year_dates=[]
        for line in lines:
            if line['x']<800 or not 820<line['y']<940:continue
            m=re.search(r'\b\d{1,2} ('+month_names+r') 20\d{2}\b',line['text'],re.I)
            if m:
                visible_dates.append(datetime.strptime(m.group(),'%d %B %Y').date().isoformat())
            if r.get('date_basis')=='source-day-month-owner-confirmed-year':
                partial=re.search(r'\b\d{1,2} ('+month_names+r')\b',line['text'],re.I)
                if partial:owner_year_dates.append(datetime.strptime(partial.group()+' 2026','%d %B %Y').date().isoformat())
        if r.get('date'):
            if r.get('date_basis')=='owner-confirmed-date':
                suffix=r['source'].removesuffix('.png')[-6:]
                if r['date']!=owner_dates.get(suffix):errors.append(r['title']+': date differs from owner confirmation')
                else:confirmed_exact_dates+=1
            elif r.get('date_basis')=='source-day-month-owner-confirmed-year':
                if r['date'] not in owner_year_dates:errors.append(r['title']+': day/month differs from source evidence with owner-confirmed 2026 year')
                else:confirmed_year_dates+=1
            elif r['date'] not in visible_dates:errors.append(r['title']+': date differs from source evidence')
            else:dates_checked+=1
        elif visible_dates:errors.append(r['title']+': full date visible in source but not imported')
        if r.get('rating') is None or r.get('rating_kind')=='visual':continue
        suffix=r['source'].removesuffix('.png')[-6:]
        if suffix in manual:
            matches=float(r['rating'])==float(manual[suffix])
        else:
            values=[]
            for line in lines:
                if not 120<line['y']<980:continue
                for m in re.finditer(r'(?<!\d)([0-5](?:[.,]\d+)?)\s*/\s*5(?:[.,]0+)?',line['text']):values.append(float(m[1].replace(',','.')))
            matches=float(r['rating']) in values
        if matches:ratings_checked+=1
        else:errors.append(r['title']+': rating differs from source evidence')
    print(f'Source evidence: {dates_checked} full dates, {confirmed_year_dates} owner-confirmed years, {confirmed_exact_dates} owner-confirmed exact dates, and {ratings_checked} numerical ratings corroborated.')

if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--source-only',action='store_true')
    args=parser.parse_args();main(check_deployment=not args.source_only)
