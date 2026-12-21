"""Temporary loopback HTTP checks for the static upload folder; no website server dependency."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from concurrent.futures import ThreadPoolExecutor
from urllib.request import build_opener,ProxyHandler
from urllib.error import HTTPError
from urllib.parse import urlsplit,urljoin,quote
from html.parser import HTMLParser
import json,mimetypes
from seo import ROOT,config

def check():
 public=(ROOT/'dist').resolve()
 if not public.is_relative_to(ROOT.resolve()) or public==ROOT.resolve():raise ValueError('Unsafe public directory')
 if not (public/'index.html').is_file():raise ValueError('Prepare dist before HTTP testing')
 prefix=urlsplit(config() or '').path.rstrip('/')
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(public),**kwargs)
  def log_message(self,*args):pass
  def translate_path(self,path):
   if prefix:
    if path==prefix:path='/'
    elif path.startswith(prefix+'/'):path=path[len(prefix):]
    else:path='/__outside_site_prefix__'
   return super().translate_path(path)
  def send_error(self,code,message=None,explain=None):
   if code!=404:return super().send_error(code,message,explain)
   body=(public/'404.html').read_bytes()
   self.send_response(404);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers()
   if self.command!='HEAD':self.wfile.write(body)
 class Refs(HTMLParser):
  def __init__(self,html):super().__init__();self.assets=[];self.links=[];self.feed(html)
  def handle_starttag(self,tag,attrs):
   a=dict(attrs);value=a.get('src') or a.get('href')
   if value and tag in ('script','img','link'):self.assets.append(value)
   if value and tag=='a':self.links.append(value)
 class LocalServer(ThreadingHTTPServer):request_queue_size=64;daemon_threads=True
 server=LocalServer(('127.0.0.1',0),Handler);thread=Thread(target=server.serve_forever,daemon=True);thread.start()
 origin='http://127.0.0.1:'+str(server.server_port);base=origin+prefix
 # Local QA must never be routed through system/browser proxy configuration.
 opener=build_opener(ProxyHandler({}))
 def fetch(path):
  with opener.open(base+'/'+quote(path,safe='/'),timeout=15) as response:return response.status,response.headers.get_content_type(),response.read()
 try:
  public_paths=sorted(p.relative_to(public).as_posix() for p in public.rglob('*') if p.is_file())
  def verify(path):
   status,mime,body=fetch(path)
   if status!=200 or body!=(public/path).read_bytes():raise ValueError('HTTP output mismatch: '+path)
   if path.endswith('.html') and mime!='text/html':raise ValueError('Wrong HTML MIME type: '+path)
   if path.endswith('.css') and mime!='text/css':raise ValueError('Wrong CSS MIME type: '+path)
   if path.endswith('.js') and mime not in ('text/javascript','application/javascript'):raise ValueError('Wrong JavaScript MIME type: '+path)
  verify('index.html')
  with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(verify,public_paths))
  for path in ('','reviews/'):
   if fetch(path)[0]!=200:raise ValueError('Directory index failed: '+path)
  blocked=['review-screenshots/private.png','.local/manual-reviews.json','scripts/seo.py','review-import-data.json','review-import-report.csv','seo-config.json','seo-audit-report.csv','README.md','templates/movie-review-template.html','assets/images/reviews/sample-poster.svg','unmatched/deep/missing-page']
  missing_html=None
  for path in blocked:
   try:fetch(path)
   except HTTPError as error:
    if error.code!=404:raise ValueError('Wrong status for unavailable path: '+path)
    html=error.read().decode('utf-8')
    if 'noindex' not in html or 'Page not found' not in html:raise ValueError('Custom 404 page missing: '+path)
    if path.startswith('unmatched/'):missing_html=html
   else:raise ValueError('Private, authoring or missing path unexpectedly served: '+path)
  deep_url=base+'/unmatched/deep/missing-page'
  references=Refs(missing_html)
  for target in references.assets+references.links:
   if target.startswith(('http:','https:','mailto:','#','data:')):continue
   full=urljoin(deep_url,target)
   if not urlsplit(full).path.startswith(prefix+'/'):raise ValueError('404 reference escapes the deployment subpath: '+target)
   with opener.open(full,timeout=15) as response:
    if response.status!=200:raise ValueError('404 page has broken asset/navigation: '+target)
  result={'public_files_checked':len(public_paths),'html_pages':sum(p.endswith('.html') for p in public_paths),'private_or_missing_paths_checked':len(blocked),'custom_404_assets_and_links':len(references.assets+references.links),'http_status':'PASS','note':'Local static-server validation only; live host redirects, headers and TLS must be checked after upload.'}
  (ROOT/'.local/deployment-http-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
  print(f'HTTP PASS: {len(public_paths)} public files; directory indexes; {len(blocked)} private/missing paths return custom HTTP 404; deep 404 styling/navigation works.')
  return result
 finally:server.shutdown();server.server_close();thread.join(timeout=5)

if __name__=='__main__':check()
