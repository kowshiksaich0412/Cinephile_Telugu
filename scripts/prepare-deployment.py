"""One-command local release preparation. Does not upload or deploy anything remotely."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,importlib.util,json,os,subprocess,sys
from seo import ROOT,config

def run(script,*args):
 subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'scripts'/script),*args],cwd=ROOT,check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--site-url',help='Actual HTTPS production site root, including any repository subpath');parser.add_argument('--preview',action='store_true',help='Prepare an upload/preview package without claiming complete production SEO')
 args=parser.parse_args()
 if args.site_url:
  previous=(ROOT/'seo-config.json').read_text(encoding='utf-8')
  updated=json.loads(previous);updated['site_url']=args.site_url
  (ROOT/'seo-config.json').write_text(json.dumps(updated,indent=2)+'\n',encoding='utf-8')
  try:config()
  except Exception:
   (ROOT/'seo-config.json').write_text(previous,encoding='utf-8');raise
 base=config()
 if not base and not args.preview:raise SystemExit('Production URL required. Supply --site-url with the real HTTPS URL, or use --preview for an uploadable preview package. No fictional domain will be inserted.')
 run('optimize-seo.py');run('validate-site.py','--source-only');run('validate-seo.py',*(['--production'] if base else []))
 run('prepare-public.py');run('validate-site.py');run('validate-seo.py','--root','dist',*(['--production'] if base else []));run('check-deployment.py')
 report={'prepared_utc':datetime.now(timezone.utc).isoformat(),'mode':'production' if base else 'preview','site_url':base,'upload_folder':'dist/','upload_archive':'public-site.zip','uploaded':False,'templates_and_sources_excluded':True,'public_files':sum(p.is_file() for p in (ROOT/'dist').rglob('*')),'review_pages':len(list((ROOT/'dist/reviews').glob('*-review.html'))),'remaining':['Upload to the intended static host and verify live HTTPS, redirects and response headers']+([] if base else ['Supply the real production URL and rerun without --preview to finish canonical/social URLs and the XML sitemap'])}
 (ROOT/'.local/deployment-readiness.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 print('Prepared '+report['mode']+' package: '+str(report['review_pages'])+' reviews, '+str(report['public_files'])+' public files. Nothing uploaded.')

if __name__=='__main__':main()
