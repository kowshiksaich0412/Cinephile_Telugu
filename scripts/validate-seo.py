"""Validate every public HTML page. --production additionally requires the real site origin."""
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
import argparse,json,re,xml.etree.ElementTree as ET
from seo import ROOT,BRAND,Page,files,config,reviews,indexing_reason,page_url,review_headline

def audit(root=ROOT,production=False):
 base=config();data=reviews();errors=[];pending=[];titles=[];descriptions=[];indexable=[];rows=[]
 if production and not base:errors.append('Production site_url is missing; absolute canonical/social/schema URLs and sitemap cannot be finalized.')
 for file in files(root):
  path=file.relative_to(root).as_posix();text=file.read_text(encoding='utf-8');page=Page(text);r=data.get(path);reason=indexing_reason(path,r)
  def check(ok,message):
   if not ok:errors.append(path+': '+message)
  check(len(re.findall(r'<title\b',text,re.I))==1 and bool(page.title.strip()),'expected one nonempty title')
  check(page.html.get('lang')=='en','primary document language missing or incorrect')
  check(len(page.h1)==1,'expected one h1')
  check(len(re.findall(r'<meta\b[^>]*charset=',text,re.I))==1,'expected one character encoding declaration')
  required=('description','robots','author','viewport','og:title','og:description','og:type','og:site_name','og:locale','twitter:card','twitter:title','twitter:description')
  for key in required:check(len(page.meta.get(key,[]))==1 and bool(page.single(key).strip()),'missing/duplicate '+key)
  description=page.single('description');titles.append(page.title);descriptions.append(description)
  check(20<=len(description)<=220,'description missing, empty or unexpectedly long')
  check(page.single('og:description')==description==page.single('twitter:description'),'search/social descriptions disagree')
  check(page.single('og:title')==page.single('twitter:title'),'social titles disagree')
  check(page.single('og:site_name')==BRAND,'wrong publisher branding')
  noindex='noindex' in page.single('robots').split(',')
  check(noindex==bool(reason),'indexing does not match content readiness')
  if not noindex:indexable.append(path)
  check(page.single('og:type')==('article' if r else 'website'),'incorrect Open Graph page type')
  canonicals=[link.get('href') for link in page.links if link.get('rel')=='canonical']
  eligible=path!='404.html' and not path.startswith('templates/')
  expected=page_url(path,base) if eligible and base else None
  check(canonicals==([expected] if expected else []),'canonical missing, duplicate or points to the wrong page')
  if expected:check(page.meta.get('og:url')==[expected],'og:url must match the absolute canonical')
  elif eligible:pending.append(path+': production origin required for canonical/og:url')
  nodes=[node for item in page.json for node in item.get('@graph',[item])]
  check(bool(nodes),'page has no structured data')
  ids=[n['@id'] for n in nodes if n.get('@id')]
  check(len(ids)==len(set(ids)),'duplicate structured-data identifiers')
  if r:
   articles=[n for n in nodes if n.get('@type')=='Article']
   check(len(articles)==1,'expected one Article entity')
   if articles:
    article=articles[0]
    check(article.get('headline')==review_headline(r),'incorrect Article headline')
    check(article.get('datePublished')==r['date'],'original publication date changed')
    check(article.get('author',{}).get('name')==r.get('author','mr_cinephile_telugu'),'incorrect author')
    check(article.get('description')==description,'Article description differs from page')
    check('reviewRating' not in article and 'aggregateRating' not in article,'Article must not invent review/aggregate rating markup')
    check('dateModified' not in article,'do not invent a modification date')
    if expected:check(article.get('mainEntityOfPage',{}).get('@id')==expected,'Article is not linked to its canonical page')
   check(page.meta.get('article:published_time')==[r['date']],'publication social metadata mismatch')
   if r.get('headline'):check(page.h1==[r['headline']],'visible headline differs from the published review headline')
   editorial_seo=r.get('seo',{})
   if editorial_seo.get('title'):check(page.title==editorial_seo['title']+' | '+BRAND,'editorial search title missing')
   if editorial_seo.get('description'):check(description==editorial_seo['description'],'editorial search description missing')
   if r.get('rating') is not None:
    check((r.get('rating_label') or r['rating']+'/5') in description,'published rating missing from search description')
   if r.get('rating_status')=='provisional':check('Provisional' in description and '<h2>Provisional rating</h2>' in text,'provisional score presented as final')
  elif not path.startswith('templates/'):check(not any(n.get('@type')=='Article' for n in nodes),'utility/category page mislabelled as an article')
  if base and eligible and path!='index.html':
   breadcrumbs=[n for n in nodes if n.get('@type')=='BreadcrumbList']
   check(len(breadcrumbs)==1 and 'aria-label="Breadcrumb"' in text,'breadcrumb structure or visible navigation missing')
   if breadcrumbs:
    trail=breadcrumbs[0].get('itemListElement',[])
    check([v['position'] for v in trail]==list(range(1,len(trail)+1)),'breadcrumb positions invalid')
    check(trail[-1].get('item')==expected,'breadcrumb destination mismatch')
    check(all(v.get('item','').startswith(base+'/') for v in trail),'breadcrumb URL escapes the configured site')
  if r and r.get('poster'):
   image=page_url(r['poster'],base) if base else '../'+r['poster']
   check(page.meta.get('og:image')==[image] and page.meta.get('twitter:image')==[image],'poster sharing metadata missing or mismatched')
   for key in ('og:image:alt','og:image:width','og:image:height','og:image:type','twitter:image:alt'):check(bool(page.single(key)),'missing '+key)
   if production:check(urlsplit(image).scheme=='https','social image must be an absolute HTTPS URL')
  else:check(not page.meta.get('og:image') and not page.meta.get('twitter:image'),'unsupplied social artwork was invented')
  for image in page.images:
   check(bool(image.get('alt')),'image alt text missing')
   if image.get('src','').lower().endswith(('.jpg','.jpeg','.png','.webp','.avif')):
    check(image.get('width','').isdigit() and image.get('height','').isdigit(),'image has no explicit aspect-ratio dimensions')
  check(not re.search(r'<meta\s+name="keywords"',text,re.I),'obsolete keyword stuffing metadata')
  check('review-screenshots/' not in text,'private screenshot path leaked into HTML')
  rows.append({'HTML path':path,'Checks':'PASS','Indexing':'noindex' if noindex else 'index','Indexing reason':reason})
 for name,values in [('title',titles),('description',descriptions)]:
  for value,count in Counter(values).items():
   if count>1:errors.append('Duplicate '+name+': '+value)
 paths={p for p in (ROOT/'sitemap-pending-paths.txt').read_text(encoding='utf-8').splitlines() if p and not p.startswith('#')}
 if paths!=set(indexable):errors.append('Pending sitemap paths must exactly match indexable pages, excluding templates, empty categories and withheld reviews.')
 tree=ET.parse(root/'sitemap.xml');urls=[n.text for n in tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
 expected_urls={page_url(path,base) for path in indexable} if base else set()
 if set(urls)!=expected_urls or len(urls)!=len(expected_urls):errors.append('Sitemap URL inventory mismatch')
 robots=(root/'robots.txt').read_text(encoding='utf-8')
 if re.search(r'^Disallow:.*?/templates/',robots,re.M):errors.append('robots.txt blocks crawlers from reading template noindex directives')
 if base and 'Sitemap: '+base+'/sitemap.xml' not in robots:errors.append('robots.txt sitemap URL missing')
 if not base and re.search(r'^Sitemap:',robots,re.M):errors.append('Fictional sitemap URL configured')
 if errors:raise SystemExit('\n'.join(errors))
 print(f'{root.name}: SEO PASS on {len(rows)} pages ({len(indexable)} indexable, {len(rows)-len(indexable)} intentionally noindex). Unique titles/descriptions, structured data, dates, images and sitemap policy checked.')
 if not base:print('PENDING: real production URL required to finish absolute canonical/social/breadcrumb URLs and the XML sitemap. This is not a production SEO pass.')
 return {'pages':len(rows),'indexable':len(indexable),'noindex':len(rows)-len(indexable),'production_url':base,'production_ready':bool(base),'pending_url_pages':len(pending)}

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--production',action='store_true');parser.add_argument('--root',type=Path,default=ROOT);args=parser.parse_args();audit(args.root.resolve(),args.production)
