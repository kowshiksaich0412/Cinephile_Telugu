"""Optional authoring utility: render static review pages/listings from the publishable catalog."""
from pathlib import Path
from datetime import date
import html,json,re,subprocess,sys
from seo import review_headline
ROOT=Path(__file__).resolve().parents[1]
def read(path):return (ROOT/path).read_text(encoding='utf-8')
def save(path,text):
 target=ROOT/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text,encoding='utf-8')
def e(value):return html.escape(str(value),quote=True)
headings=['Story & Concept','Screenplay','Direction','Performances','Character Writing','Cinematography','Music & Background Score','Editing','Production Design & Technical Values','Positives','Negatives','Final Verdict']
owner='mr_cinephile_telugu'
base=json.loads(read('review-catalog.json'))
if len({r['path'] for r in base})!=len(base):raise ValueError('Duplicate review path')
for r in base:
 if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',r['slug']) or r['path']!='reviews/'+r['slug']+'-review.html':raise ValueError('Unsafe review slug/path')
 date.fromisoformat(r['date'])
 if r.get('rating') is not None and not 0<=float(r['rating'])<=5:raise ValueError('Rating outside five-star scale')
 if not r.get('title') or not r.get('sections'):raise ValueError('Review title and source-supported sections are required')
def main_parts(s):
 a=s.index('<main id="main"');b=s.index('</main>',a)+7;return s[:a],s[b:]
article_start,article_end=main_parts(read('reviews/bhagavanth-kesari-review.html'))
home_start,home_end=main_parts(read('index.html'))
archive_start,archive_end=main_parts(read('reviews/index.html'))

def metadata(start,title,description,r=None):
 start=re.sub(r'<title>.*?</title>',f'<title>{e(title)} | The Cinephile Telugu</title>',start,flags=re.S)
 for key,value in [('name="description"',description),('property="og:title"',title),('property="og:description"',description),('name="twitter:title"',title),('name="twitter:description"',description)]:
  start=re.sub('<meta '+key+r' content="[^"]*">',f'<meta {key} content="{e(value)}">',start)
 start=re.sub(r'<script type="application/ld\+json">.*?</script>','',start,flags=re.S)
 start=re.sub(r'<meta (?:name="author"|property="article:published_time"|name="robots")[^>]*>','',start)
 start=re.sub(r'<meta (?:property="og:image"|name="twitter:image")[^>]*>','',start)
 start=re.sub(r'<!-- DOMAIN CONFIGURATION: (?:set og:image|resolve image metadata).*?-->','',start,flags=re.S)
 if r:
  data={'@context':'https://schema.org','@type':'Article','headline':title,'description':description,'author':{'@type':'Person','name':r.get('author',owner)},'articleSection':'Reviews'}
  if r.get('date'):data['datePublished']=r['date']
  if r.get('url'):data['isBasedOn']=r['url']
  if r.get('poster'):data['image']='../'+r['poster']
  extra=f'<meta name="author" content="{e(r.get("author",owner))}">'
  if r.get('date'):extra+=f'<meta property="article:published_time" content="{r["date"]}">'
  if not r.get('date') or r.get('missing'):extra+='<meta name="robots" content="noindex,follow">'
  if r.get('poster'):extra+=f'<meta property="og:image" content="../{r["poster"]}"><meta name="twitter:image" content="../{r["poster"]}"><!-- DOMAIN CONFIGURATION: resolve image metadata to the absolute deployed URL for {r["poster"]}. -->'
  extra+='<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+'</script>'
  start=start.replace('</head>',extra+'</head>')
 return start

def published(r):
 if not r.get('date'):return '<span class="date-unverified">'+e(r.get('date_label','Original date not fully visible'))+' · '+e(r.get('publication_year',''))+' · exact date verification required</span>'
 d=date.fromisoformat(r['date']);return f'<time datetime="{r["date"]}">{d.strftime("%d %B %Y").lstrip("0")}</time>'
def excerpt(r):
 if r.get('excerpt'):return r['excerpt']
 texts=r.get('intro',[])+r['sections'].get('12',[])+[v for k,vs in sorted(r['sections'].items()) for v in vs]
 return (texts[0][:225] if texts else r['title']+' original review')
def rating_label(r):return r.get('rating_label') or (r['rating']+'/5' if r.get('rating') is not None else '')
def section_markup(number,texts):
 if not texts:return ''
 body='<ul>'+''.join('<li>'+e(t)+'</li>' for t in texts)+'</ul>' if number in ('10','11') else ''.join('<p>'+e(t)+'</p>' for t in texts)
 return f'<section class="review-section" id="section-{number}"><h2>{number}. {e(headings[int(number)-1])}</h2>{body}</section>'

for r in base:
 r['excerpt']=excerpt(r)
 r.setdefault('missing',[])
 body=''.join('<p>'+e(t)+'</p>' for t in r.get('intro',[]))
 body+=''.join(section_markup(n,texts) for n,texts in sorted(r['sections'].items()))
 body+=''.join('<p class="additional-observation">'+e(t)+'</p>' for t in r.get('additional',[]))
 for text in r.get('emphasis',[]):body=body.replace('<p>'+e(text)+'</p>','<p><strong>'+e(text)+'</strong></p>')
 if r.get('rating') is not None:
  provisional=r.get('rating_status')=='provisional'
  rating_heading='Provisional rating' if provisional else 'Original rating'
  rating_aria=('Provisional rating: ' if provisional else '')+r['rating']+' out of 5 stars'
  body+=f'<section class="rating"><h2>{rating_heading}</h2><strong>{e(rating_label(r))}</strong><span class="stars" style="--rating:{r["rating"]}" role="img" aria-label="{rating_aria}"></span></section>'
 poster=f'<figure class="imported-poster"><img src="../{r["poster"]}" alt="{e(r["title"])} poster artwork cropped from the original review"></figure>' if r.get('poster') else ''
 credits={'Movie title':r['title'],**r.get('credits',{})}
 info='<section class="movie-credits"><h2>Movie information</h2><div class="table-wrap"><table><tbody>'+''.join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k,v in credits.items())+'</tbody></table></div></section>'
 notice='<aside class="verification-note"><strong>Source verification required</strong><ul>'+''.join('<li>'+e(m)+'</li>' for m in r['missing'])+'</ul></aside>' if r['missing'] else ''
 related=[s for s in sorted(base,key=lambda s:s.get('date') or '',reverse=True) if s['slug']!=r['slug']][:2]
 links='<section class="related"><h2>Related reviews</h2><ul>'+''.join(f'<li><a href="{s["slug"]}-review.html">{e(review_headline(s))}</a></li>' for s in related)+'</ul></section>'
 original=f'<p><a href="{e(r["url"])}" rel="noopener">View original Instagram post</a></p>' if r.get('url') else ''
 byline=e(r.get('author',owner))+(f' · Instagram publisher: {owner}' if r.get('author') and r.get('source_kind')!='manual' else '')
 eyebrow='Movie review' if r.get('source_kind')=='manual' else 'Original Instagram review'
 date_label='Published' if r.get('source_kind')=='manual' else 'Originally published'
 main=f'<main id="main" class="container"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a> / <a href="index.html">Reviews</a> / {e(r["title"])}</nav><article class="article-body imported-review"><header class="article-heading"><span class="eyebrow">Original Instagram review</span><h1>{e(review_headline(r))}</h1><p class="meta">Originally published {published(r)}</p><p class="meta">By {byline}</p></header>{poster}{info}{notice}<div class="original-review">{body}</div>{original}{links}<p class="source-note">Original opinions and language preserved. Spelling, punctuation and grammar may be lightly corrected. Only sections supported by the source are shown.</p><a class="read" href="index.html">Back to Reviews</a></article></main>'
 main=main.replace('<span class="eyebrow">Original Instagram review</span>',f'<span class="eyebrow">{eyebrow}</span>').replace('Originally published ',date_label+' ')
 save(r['path'],metadata(article_start,review_headline(r),r['excerpt'],r)+main+article_end)

ordered=sorted(base,key=lambda r:r.get('date') or '',reverse=True)
dated=[r for r in ordered if r.get('date')]
def card(r,prefix='',filterable=False):
 attrs=f' data-review data-title="{e(r["title"].lower())}" data-year="{r["date"][:4] if r.get("date") else r.get("publication_year","unverified")}" data-date-status="{"dated" if r.get("date") else "unverified"}"' if filterable else ''
 poster=f'<a href="{prefix+r["path"]}"><img class="poster-small" src="{prefix+r["poster"]}" alt="{e(r["title"])} poster artwork" loading="lazy"></a>' if r.get('poster') else ''
 return f'<article class="listing review-listing"{attrs}>{poster}<div><h3><a href="{prefix+r["path"]}">{e(review_headline(r))}</a></h3><p>{e(r["excerpt"])}</p><div class="meta">{published(r)}{ " · "+e(rating_label(r)) if r.get("rating") is not None else ""}</div><a class="read" href="{prefix+r["path"]}">Read Full Review</a></div></article>'
years=sorted({r['date'][:4] for r in dated},reverse=True)
options=''.join(f'<option value="{y}">{y}</option>' for y in years)
undated=sorted([r for r in ordered if not r.get('date')],key=lambda r:r['title'].casefold())
if undated:options+='<option value="unverified">Date verification pending</option>'
body=f'<main id="main" class="container"><div class="page-heading"><span class="eyebrow">The Cinephile Telugu</span><h1>Movie Reviews</h1><p>Independent movie reviews, original ratings and verdicts by {owner}. Search the archive by movie title or publication year.</p></div><p>{len(base)} reviews in the archive, ordered by publication date.</p><form class="review-filters" role="search" hidden><div><label for="review-search">Search movie name</label><input id="review-search" type="search" autocomplete="off" placeholder="Enter a movie name"></div><div><label for="review-year">Publication year</label><select id="review-year"><option value="all">All years</option>{options}</select></div><button type="reset">Clear filters</button></form><p id="review-results" class="meta" role="status" aria-live="polite" hidden></p><div class="category-list">'
for year in years:
 body+=f'<section class="review-year" data-year-group="{year}"><h2>{year}</h2>'+''.join(card(r,'../',True) for r in dated if r['date'].startswith(year))+'</section>'
if undated:body+='<section class="review-year" data-year-group="unverified"><h2>Date verification pending</h2>'+''.join(card(r,'../',True) for r in undated)+'</section>'
body+='</div></main>'
body=body.replace('data-year-group="unverified"','id="date-verification" data-year-group="unverified"')
save('reviews/index.html',metadata(archive_start,'Reviews archive','Original cinema reviews by mr_cinephile_telugu, with original publication dates, exact ratings and year-wise search.')+body+archive_end)

top=dated[0];latest=''.join(f'<article class="brief"><span class="eyebrow">Review</span><h3><a href="{r["path"]}">{e(review_headline(r))}</a></h3>{published(r)}</article>' for r in dated[:4])
right='<section class="side-section"><h2>Latest Reviews</h2>'+''.join(f'<h3><a href="{r["path"]}">{e(review_headline(r))}</a></h3>' for r in dated[:3])+'</section>'
for title in ['Trending Stories','OTT Updates','Box Office Updates']:right+=f'<section class="side-section"><h2>{title}</h2><p>Articles coming soon.</p></section>'
body=f'<main id="main" class="container"><div class="edition"><span>INDEPENDENT VOICES. A SHARED LOVE OF CINEMA.</span><span>THE ORIGINAL REVIEW ARCHIVE</span></div><div class="news-grid"><aside class="latest"><h2 class="column-title">Latest Reviews</h2>{latest}</aside><section class="lead-column"><article class="lead-story"><span class="eyebrow">From the review archive</span><h1><a href="{top["path"]}">{e(review_headline(top))}</a></h1><p class="lead-description">{e(top["excerpt"])}</p><div class="meta">Originally published {published(top)}</div><a class="read" href="{top["path"]}">Read Full Review</a></article><h2 class="column-title">Latest Movie News</h2><p>Articles coming soon.</p><div class="editor-note"><span class="eyebrow">Our perspective</span><p>Cinema deserves a conversation.<br>Thoughtful writing. An independent voice.</p><a href="editorial-policy.html">Read our editorial policy</a></div></section><aside class="right-column">{right}</aside></div><div class="home-sections">'
for c,title in [('movie-news','Movie News'),('reviews','Latest Reviews'),('ott','OTT Updates'),('box-office','Box Office'),('cinema-analysis','Cinema Analysis')]:
 body+=f'<section class="home-section"><div class="section-title"><h2>{title}</h2><a href="{c}/index.html">View All{" Reviews" if c=="reviews" else ""}</a></div>'
 body+=''.join(card(r) for r in dated[:6]) if c=='reviews' else '<p class="listing">Articles coming soon.</p>'
 body+='</section>'
if undated:body=body.replace('<div class="home-sections">',f'<p class="source-note">{len(undated)} reviews from 2026 show only relative dates and await exact-date verification. Latest selections use complete publication dates. <a href="reviews/index.html#date-verification">Browse those reviews in the archive</a>.</p><div class="home-sections">')
if top.get('source_kind')=='manual':body=body.replace('Originally published ','Published ')
body=body.replace('<div class="news-grid">',"<section class=\"wrap-home\"><div><span class=\"wrap-kicker\">Year in review</span><h2>2026 Wrapped.</h2><p>Our best films, performances, songs and biggest disappointments of 2026.</p></div><a class=\"wrap-button\" href=\"wrapped-2026.html\">Explore the 2026 Wrapped →</a></section><div class=\"news-grid\">",1)
save('index.html',home_start+body+'</div></main>'+home_end)


subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts/optimize-seo.py')],cwd=ROOT,check=True)
print(f'Rendered {len(base)} independent static reviews and refreshed archive/homepage/SEO. No private screenshots or OCR files required.')
