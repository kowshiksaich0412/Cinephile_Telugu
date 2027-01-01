"""Static authoring/QA helpers. Never loaded by the website or shipped to hosting."""
from pathlib import Path
from html.parser import HTMLParser
from html import escape
from urllib.parse import urlsplit,quote
from datetime import date
import csv,json,re,posixpath,xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
BRAND='The Cinephile Telugu'
DIRECTORIES=['.','reviews','movie-news','ott','box-office','cinema-analysis','editorials','exclusive','upcoming-movies','templates']
CATEGORIES={'reviews':'Movie Reviews','movie-news':'Movie News','ott':'OTT Updates','box-office':'Box Office','cinema-analysis':'Cinema Analysis','editorials':'Editorials','exclusive':'Exclusive Articles','upcoming-movies':'Upcoming Movies'}
POLICIES={
 'wrapped-2026.html':("2026 Wrapped: Best Movies, Performances & Songs","Explore The Cinephile Telugu’s 2026 Wrapped: top Telugu and non-Telugu films, standout male and female performances, monthly songs and biggest disappointments."),
 'index.html':('Telugu Movie Reviews & Ratings | The Cinephile Telugu','Read independent Telugu and Malayalam movie reviews, ratings and verdicts from The Cinephile Telugu. Browse the archive by movie title and publication year.'),
 'about.html':('About The Cinephile Telugu','Meet The Cinephile Telugu, an independent cinema publication preserving the reviews and original opinions of mr_cinephile_telugu since October 2023.'),
 'contact.html':('Contact The Cinephile Telugu','Contact information for The Cinephile Telugu. Official channels for editorial enquiries, corrections and rights concerns are awaiting publication.'),
 'privacy-policy.html':('Privacy Policy','How The Cinephile Telugu handles privacy: this static website has no analytics, advertising cookies or accounts. Learn about hosting logs and external links.'),
 'disclaimer.html':('Disclaimer','Read The Cinephile Telugu disclaimer on editorial opinions, archived ratings, original publication dates, sourced reporting and movie poster rights.'),
 'editorial-policy.html':('Editorial Policy','The Cinephile Telugu editorial standards for independent reviews, source attribution, spoilers, sponsorship disclosures and visible corrections.'),
 '404.html':('Page Not Found','This page could not be found on The Cinephile Telugu. Return to the homepage or browse the movie review archive.')
}
TEMPLATES={'movie-review-template.html':'Movie Review','movie-news-template.html':'Movie News','ott-update-template.html':'OTT Update','box-office-template.html':'Box Office','article-template.html':'Editorial Article'}

class Page(HTMLParser):
 def __init__(self,text):
  super().__init__(convert_charrefs=True);self.meta={};self.links=[];self.images=[];self.h1=[];self.title='';self.html={};self.json=[];self.text=[];self.times=[];self.stack=[];self._json=None;self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.html=a
  if tag=='meta':self.meta.setdefault(a.get('name') or a.get('property') or a.get('http-equiv',''),[]).append(a.get('content',''))
  if tag=='link':self.links.append(a)
  if tag=='img':self.images.append(a)
  if tag=='time':self.times.append(a.get('datetime'))
  if tag=='script' and a.get('type')=='application/ld+json':self._json=''
  if tag=='h1':self.h1.append('')
  if tag not in ('meta','link','img','input','br','hr','source','wbr'):self.stack.append(tag)
 def handle_endtag(self,tag):
  if tag=='script' and self._json is not None:self.json.append(json.loads(self._json));self._json=None
  if tag in self.stack:
   while self.stack and self.stack.pop()!=tag:pass
 def handle_data(self,text):
  if self._json is not None:self._json+=text
  if self.stack and self.stack[-1]=='title':self.title+=text
  if self.stack and self.stack[-1]=='h1':self.h1[-1]+=text
  if not {'script','style','head'}.intersection(self.stack):self.text.append(text)
 def single(self,key):return self.meta.get(key,[''])[0]

def files(root=ROOT):
 return sorted(p for directory in DIRECTORIES for p in (root/directory).glob('*.html'))

def image_dimensions(path):
 # The text-only site and authoring flow need only Python's standard library.
 # Pillow is optional if owner-supplied raster artwork is introduced later.
 try:from PIL import Image
 except ImportError:raise ValueError('Pillow is needed only to process supplied raster artwork; install it before adding images.') from None
 with Image.open(path) as image:return image.size

def config():
 p=ROOT/'seo-config.json'
 value=json.loads(p.read_text(encoding='utf-8')).get('site_url') if p.exists() else None
 if value is None:return None
 value=value.strip().rstrip('/')
 u=urlsplit(value)
 if u.scheme!='https' or not u.hostname or u.username or u.password or u.query or u.fragment or '..' in u.path.split('/') or '%' in u.path or any(c.isspace() for c in value):raise ValueError('site_url must be the actual HTTPS site origin and optional subpath, without query, fragment, credentials or encoded path components.')
 if u.hostname.endswith(('.invalid','.example','.test')) or u.hostname in ('example.com','example.org','example.net','localhost'):raise ValueError('A placeholder or local origin must never be written into production SEO.')
 if u.path.lower().endswith(('.html','.xml','.txt')):raise ValueError('site_url must be the site root, not a page URL.')
 return value

def page_url(path,base):
 if not base:return None
 suffix=path[:-10] if path.endswith('index.html') else path
 return base+'/'+quote(suffix,safe='/')

def reviews():
 catalog=ROOT/'review-catalog.json'
 source=catalog if catalog.exists() else ROOT/'review-import-data.json'
 return {r['path']:r for r in json.loads(source.read_text(encoding='utf-8'))}

def indexing_reason(path,r=None):
 if path.startswith('templates/'):return 'Unpublished reusable template'
 if path=='404.html':return 'Not-found page; host must return HTTP 404'
 if path=='contact.html':return 'Official contact information not yet supplied'
 if path.endswith('/index.html') and path.split('/')[0] in CATEGORIES and not path.startswith('reviews/'):return 'Empty editorial category; enable indexing when real articles are published'
 if r:
  if not r.get('date'):return 'Original publication date not verified'
  # Missing artwork alone does not invalidate a complete text review.
  critical=[m for m in r.get('missing',[]) if not (m.lower().startswith('no ') and 'poster' in m.lower())]
  if critical:return 'Unresolved source content, credits or rating: '+'; '.join(critical)
 return ''

def shorten(text,limit=165):
 text=re.sub(r'\s+',' ',text).strip()
 if len(text)<=limit:return text
 part=text[:limit-1].rsplit(' ',1)[0].rstrip(' ,;:–—-')
 return part+'…'

def error_page_paths(text,base):
 """A 404 served at an arbitrary deep URL must not resolve CSS/nav below that URL."""
 prefix=urlsplit(base).path.rstrip('/') if base else ''
 def rewrite(match):
  tag=match[0];link=re.search(r'\b(href|src)="([^"]+)"',tag)
  if not link or link[2].startswith(('#','http:','https:','mailto:','data:')):return tag
  stored=re.search(r'\bdata-site-path="([^"]+)"',tag)
  path=stored[1] if stored else link[2].lstrip('./')
  if path.startswith('/') or '..' in path.split('/'):raise ValueError('Unsafe 404 asset/navigation path')
  url=prefix+'/'+path
  tag=tag[:link.start(2)]+url+tag[link.end(2):]
  if not stored:tag=tag[:-1]+' data-site-path="'+escape(path,quote=True)+'">'
  return tag
 return re.sub(r'<(?:a|link|script|img)\b[^>]*>',rewrite,text)

def review_headline(r):
 return r.get('headline') or r['title']+' Review'

def details(path,r=None):
 if r:
  title=review_headline(r)
  original=r.get('excerpt') or (r.get('intro') or r['sections'].get('12') or [next(t for texts in r['sections'].values() for t in texts)])[0]
  rating=r.get('rating_label') or (str(r['rating'])+'/5' if r.get('rating') is not None else '')
  editorial_seo=r.get('seo',{})
  description=editorial_seo.get('description') or shorten(title+(' ('+rating+')' if rating else '')+': '+original)
  search_title=editorial_seo.get('title') or title
  return search_title+' | '+BRAND,description,title
 if path in POLICIES:
  title,description=POLICIES[path]
  full=title if path=='index.html' else title+' | '+BRAND if BRAND not in title else title
  return full,description,title
 if path.startswith('templates/'):
  label=TEMPLATES[Path(path).name]+' Template — Unpublished'
  return label+' | '+BRAND,'Unpublished reusable '+TEMPLATES[Path(path).name].lower()+' template. Replace all example content and verify metadata before publishing an article.',label
 category=path.split('/')[0];label=CATEGORIES[category]
 if category=='reviews':
  label='Movie Reviews & Ratings Archive'
  description='Explore Telugu and Malayalam movie reviews from The Cinephile Telugu. Search movie titles, check original ratings and read each review\'s verdict.'
 else:description=label+' from '+BRAND+'. Articles coming soon; this section will contain original, sourced cinema coverage.'
 return label+' | '+BRAND,description,label

def schema(path,r,title,description,base,poster=None):
 url=page_url(path,base) if path!='404.html' else None
 org={'@type':'Organization','name':BRAND}
 site={'@type':'WebSite','name':BRAND,'inLanguage':'en'}
 if base:
  org.update({'@id':base+'/#organization','url':base+'/','sameAs':['https://www.instagram.com/mr_cinephile_telugu/']})
  site.update({'@id':base+'/#website','url':base+'/','publisher':{'@id':org['@id']}})
  logo=ROOT/'assets/images/logo.png'
  if logo.exists():org['logo']={'@type':'ImageObject','url':page_url('assets/images/logo.png',base)}
 publisher={'@id':org['@id']} if base else org
 site_ref={'@id':site['@id']} if base else site
 if r:
  author={'@type':'Person','name':r.get('author','mr_cinephile_telugu')}
  if author['name']=='mr_cinephile_telugu':author['url']='https://www.instagram.com/mr_cinephile_telugu/'
  entity={'@type':'Article','headline':review_headline(r),'description':description,'datePublished':r['date'],'author':author,'publisher':publisher,'inLanguage':'en','articleSection':'Reviews','isPartOf':site_ref}
  if r.get('url'):entity['isBasedOn']=r['url']
  if poster:entity['image']=page_url(poster,base) if base else posixpath.relpath(poster,posixpath.dirname(path) or '.')
 elif path=='index.html':entity=dict(site,publisher=publisher,description=description)
 else:
  kind='AboutPage' if path=='about.html' else 'ContactPage' if path=='contact.html' else 'CollectionPage' if path.endswith('/index.html') else 'WebPage'
  entity={'@type':kind,'name':title,'description':description,'inLanguage':'en','isPartOf':site_ref,'publisher':publisher}
 if url:
  entity['url']=url;entity['@id']=base+'/#website' if path=='index.html' else url+('#article' if r else '#webpage')
  if r:entity['mainEntityOfPage']={'@type':'WebPage','@id':url}
 graph=[entity]
 if base:
  graph.append(org)
  if path!='index.html':graph.append(site)
  if path!='index.html' and path!='404.html' and not path.startswith('templates/'):
   trail=[('Home','index.html')]
   if r:trail.append(('Reviews','reviews/index.html'))
   trail.append((review_headline(r) if r else title,path))
   graph.append({'@type':'BreadcrumbList','@id':url+'#breadcrumbs','itemListElement':[{'@type':'ListItem','position':i,'name':name,'item':page_url(p,base)} for i,(name,p) in enumerate(trail,1)]})
 return {'@context':'https://schema.org','@graph':graph}

def optimize():
 base=config();data=reviews();report=[];pending=[]
 supported=set(data)|set(POLICIES)|{category+'/index.html' for category in CATEGORIES}|{'templates/'+name for name in TEMPLATES}
 unknown=[p.relative_to(ROOT).as_posix() for p in files() if p.relative_to(ROOT).as_posix() not in supported]
 if unknown:raise ValueError('Unregistered authored pages: '+', '.join(unknown)+'. Register their real source metadata before automatic SEO optimization. Existing HTML has not been changed.')
 for file in files():
  path=file.relative_to(ROOT).as_posix();text=file.read_text(encoding='utf-8');r=data.get(path)
  title,description,og_title=details(path,r);reason=indexing_reason(path,r)
  if len(Page(text).h1)!=1:raise ValueError(path+': expected exactly one existing h1; do not hide structural errors in SEO output')
  canonical=page_url(path,base) if path!='404.html' and not path.startswith('templates/') else None
  robots='noindex,follow' if reason else 'index,follow,max-image-preview:large'
  poster=r.get('poster') if r else None
  dimensions=None
  if poster:
   dimensions=image_dimensions(ROOT/poster)
  # Keep CSS, favicon and existing deferred JS. Replace SEO, never article body.
  head=text[text.index('<head>')+6:text.index('</head>')]
  head=re.sub(r'<script\b[^>]*type="application/ld\+json"[^>]*>.*?</script>','',head,flags=re.S|re.I)
  assets=re.findall(r'<link\b[^>]*rel="(?:stylesheet|icon)"[^>]*>|<script\b[^>]*src="[^"]+"[^>]*>\s*</script>',head,flags=re.S|re.I)
  lines=['<meta charset="utf-8">','<meta name="viewport" content="width=device-width, initial-scale=1">','<title>'+escape(title)+'</title>']
  def meta(key,value,property=False):lines.append('<meta '+('property' if property else 'name')+'="'+key+'" content="'+escape(value,quote=True)+'">')
  meta('description',description);meta('robots',robots);meta('author',r.get('author','mr_cinephile_telugu') if r else BRAND)
  if canonical:lines.append('<link rel="canonical" href="'+escape(canonical,quote=True)+'">')
  elif path!='404.html' and not path.startswith('templates/'):lines.append('<!-- SEO: canonical and absolute social URLs await the real site_url in seo-config.json. -->')
  for key,value in [('og:title',og_title),('og:description',description),('og:type','article' if r else 'website'),('og:site_name',BRAND),('og:locale','en_IN')]:meta(key,value,True)
  if canonical:meta('og:url',canonical,True)
  if r:meta('article:published_time',r['date'],True)
  wide=dimensions and dimensions[0]>=300 and dimensions[1]>=157 and dimensions[0]/dimensions[1]>=1.2
  meta('twitter:card','summary_large_image' if wide else 'summary');meta('twitter:title',og_title);meta('twitter:description',description)
  if poster:
   image_url=page_url(poster,base) if base else posixpath.relpath(poster,posixpath.dirname(path) or '.')
   alt=r['title']+' poster artwork from the original review'
   for key,value in [('og:image',image_url),('og:image:alt',alt),('og:image:width',str(dimensions[0])),('og:image:height',str(dimensions[1])),('og:image:type','image/jpeg')]:meta(key,value,True)
   meta('twitter:image',image_url);meta('twitter:image:alt',alt)
  lines+=assets
  lines.append('<script type="application/ld+json">'+json.dumps(schema(path,r,og_title,description,base,poster),ensure_ascii=False).replace('</','<\\/')+'</script>')
  if path.startswith('templates/'):lines.append('<!-- TEMPLATE SEO: after copying, replace the title, description and social text; use the actual author and original publication date. Replace template WebPage JSON-LD with appropriate Article data. Set real canonical/social URLs from the configured origin. Remove noindex only after replacing all example content and verifying the article. Never invent ratings, credits, images or dates. -->')
  text=text[:text.index('<head>')+6]+'\n'+'\n'.join(lines)+'\n'+text[text.index('</head>'):]
  if path not in ('index.html','404.html') and not path.startswith('templates/') and 'class="breadcrumbs"' not in text:
   home=posixpath.relpath('index.html',posixpath.dirname(path) or '.')
   nav='<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="'+home+'">Home</a> / '+escape(og_title)+'</nav>'
   text=re.sub(r'(<main\b[^>]*>)',lambda m:m[1]+nav,text,count=1)
  # Keep administrative verification/copy-editing notes out of search snippets.
  text=re.sub(r'(<aside class="verification-note">)(?!<div data-nosnippet>)(.*?)(</aside>)',r'\1<div data-nosnippet>\2</div>\3',text,flags=re.S)
  text=re.sub(r'(<p class="source-note">)(?!<span data-nosnippet>)(.*?)(</p>)',r'\1<span data-nosnippet>\2</span>\3',text,flags=re.S)
  # Explicit dimensions reserve image space without changing aspect ratios.
  def sized_image(match):
   tag=match[0];m=re.search(r'src="([^"]+)"',tag)
   if not m:return tag
   p=(file.parent/m[1]).resolve()
   if not p.is_relative_to(ROOT) or p.suffix.lower() not in ('.jpg','.jpeg','.png','.webp','.avif'):return tag
   w,h=image_dimensions(p)
   tag=re.sub(r'\s(?:width|height|decoding)="[^"]*"','',tag)
   return tag[:-1]+f' width="{w}" height="{h}" decoding="async">'
  text=re.sub(r'<img\b[^>]*>',sized_image,text)
  if path=='404.html':text=error_page_paths(text,base)
  file.write_text(text,encoding='utf-8')
  if not reason:pending.append(path)
  waits=[]
  if not base and path!='404.html' and not path.startswith('templates/'):waits.append('Production URL required for canonical, og:url, linked URL schema and sitemap')
  if not poster:waits.append('No supplied movie poster or official brand sharing image; text-only preview')
  report.append({'HTML path':path,'Title':title,'Description':description,'Description characters':len(description),'Indexing':'noindex' if reason else 'index','Indexing reason':reason,'Canonical URL':canonical or '','Structured data':','.join(node['@type'] for node in schema(path,r,og_title,description,base,poster)['@graph']),'Social image':poster or '','Pending deployment items':'; '.join(waits)})
 write_discovery(base,pending)
 with (ROOT/'seo-audit-report.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(report[0]));w.writeheader();w.writerows(report)
 print(f'SEO updated on {len(report)} HTML pages; {len(pending)} indexable; {len(report)-len(pending)} intentionally noindex. Production URL: {base or "pending"}.')

def write_discovery(base,paths):
 (ROOT/'sitemap-pending-paths.txt').write_text('# Indexable public paths only. Configure the actual site_url in seo-config.json and run python scripts/optimize-seo.py.\n'+'\n'.join(sorted(paths))+'\n',encoding='utf-8')
 ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns);tree=ET.Element('{'+ns+'}urlset')
 if base:
  for path in sorted(paths):
   entry=ET.SubElement(tree,'{'+ns+'}url');ET.SubElement(entry,'{'+ns+'}loc').text=page_url(path,base)
 ET.indent(tree)
 (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'+('<!-- Production URL not configured: sitemap intentionally empty; see sitemap-pending-paths.txt. -->\n' if not base else '')+ET.tostring(tree,encoding='unicode')+'\n',encoding='utf-8')
 prefix=urlsplit(base).path.rstrip('/') if base else ''
 robots='User-agent: *\nAllow: '+prefix+'/\n'
 for private in ('.local','review-screenshots','scripts'):robots+='Disallow: '+prefix+'/'+private+'/\n'
 robots+='# Templates and empty categories use page-level noindex; allow crawlers to read that directive.\n'
 robots+='Sitemap: '+base+'/sitemap.xml\n' if base else '# Configure the actual site_url before adding the absolute Sitemap URL.\n'
 (ROOT/'robots.txt').write_text(robots,encoding='utf-8')

if __name__=='__main__':optimize()
