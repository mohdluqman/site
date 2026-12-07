#!/usr/bin/env python3
"""Build a fully static personal website; CLI-generated HTML fragments are supported."""
import os,re,sys,json,html,shutil,datetime,urllib.parse
from pathlib import Path
from collections import defaultdict
from bs4 import BeautifulSoup
try: import markdown2
except ImportError: markdown2=None
import mistune
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'content'; DEST=ROOT/'dist'; TMP=ROOT/'.converted'
BASE=os.getenv('SITE_URL','https://mohdluqman.com').rstrip('/')
if not BASE.startswith('https://'): raise SystemExit('SITE_URL must start with https://')
def slug(x):
 x=x.lower().strip();x=re.sub(r'[^a-z0-9]+','-',x);return x.strip('-')
def esc(s):return html.escape(str(s),quote=True)
def meta_read(p):
 txt=p.read_text(encoding='utf8'); data={}
 if txt.startswith('---\n'):
  head,txt=txt[4:].split('\n---\n',1)
  for line in head.splitlines():
   if ':' in line:
    k,v=line.split(':',1); data[k.strip()]=v.strip().strip('"\'')
 return data,txt

def conv(p,md):
 relative=p.relative_to(SRC); generated=TMP/relative.with_suffix('.html')
 if generated.exists():
  soup=BeautifulSoup(generated.read_text(encoding='utf8'),'html.parser'); body=soup.find(class_='markdown-body') or soup.body or soup
  for bad in body.find_all(['script','style','iframe']): bad.decompose()
  return ''.join(str(child) for child in body.contents)
 if markdown2: return markdown2.markdown(md,extras=['fenced-code-blocks','tables','strike','header-ids','footnotes'])
 return mistune.create_markdown(plugins=['table','strikethrough','url'])(md)

def schema(obj):return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False).replace('<','\\u003c')+'</script>'
def shell(title,description,route,body,kind='WebPage',amp=False,article=None):
 url=BASE+route; canonical=BASE+(route.replace('/amp/','/blog/') if amp else route)
 nav=[('Home','/'),('About','/#about'),('Research','/#research'),('Publications','/#publications'),('Skills','/#skills'),('Blog','/blog/'),('Teaching','/#teaching'),('Contact','/#contact')]
 # links always site-relative, work on GitHub Pages with custom CNAME
 if amp:
  nav_html=' '.join(f'<a href="{esc(h)}">{esc(label)}</a>' for label,h in nav)
  amp_head='<script async src="https://cdn.ampproject.org/v0.js"></script><style amp-boilerplate>body{-webkit-animation:-amp-start 8s steps(1,end) 0s 1 normal both;-moz-animation:-amp-start 8s steps(1,end) 0s 1 normal both;-ms-animation:-amp-start 8s steps(1,end) 0s 1 normal both;animation:-amp-start 8s steps(1,end) 0s 1 normal both}@-webkit-keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}@-moz-keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}@-ms-keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}@keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}@-o-keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}</style><noscript><style amp-boilerplate>body{-webkit-animation:none;-moz-animation:none;-ms-animation:none;animation:none}</style></noscript>'
  css=(ROOT/'assets/site.css').read_text(encoding='utf8')
  styles='<style amp-custom>'+css+'</style>'
 else:
  nav_html=' '.join(f'<a href="{esc(h)}">{esc(label)}</a>' for label,h in nav)
  amp_head='';styles='<link rel="stylesheet" href="/assets/site.css">'
 structured={'@context':'https://schema.org','@type':kind,'name':title,'url':canonical,'description':description}
 if article:
  structured.update({'headline':article['title'],'datePublished':article['date'],'author':{'@type':'Person','name':'Mohammad Luqman','url':BASE+'/'},'mainEntityOfPage':canonical,'keywords':article.get('tags',[])})
 if amp:
  body=re.sub(r'<img\b([^>]*?)>', lambda m: '<amp-img layout="responsive" width="600" height="400"'+m.group(1)+'></amp-img>', body)
 social='<a href="https://www.linkedin.com/in/mohdluqman/" rel="me noopener noreferrer">LinkedIn</a><a href="https://orcid.org/0000-0002-3564-8275" rel="me noopener noreferrer">ORCID</a><a href="https://scholar.google.com/citations?user=Y4ZxxVcAAAAJ" rel="me noopener noreferrer">Scholar</a>'
 alternate=f'<link rel="amphtml" href="{esc(BASE+route.replace("/blog/","/amp/"))}">' if article and not amp else ''
 brand_image='<amp-img src="/assets/name-mark.svg" width="190" height="37" layout="fixed" alt="Mohammad Luqman"></amp-img>' if amp else '<img src="/assets/name-mark.svg" width="226" height="44" alt="Mohammad Luqman">'
 return f'''<!doctype html><html {'amp' if amp else ''} lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,minimum-scale=1,initial-scale=1"><title>{esc(title) if route == "/" else esc(title) + " | Mohammad Luqman"}</title><meta name="description" content="{esc(description)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{esc(canonical)}">{alternate}<meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{esc(canonical)}"><meta property="og:site_name" content="Mohammad Luqman"><meta name="twitter:card" content="summary"><link rel="alternate" type="application/rss+xml" title="Bits, Bytes & Opinions RSS" href="/feed.xml">{amp_head}{styles}{schema(structured)}</head><body><header class="site-head"><div class="wrap"><a class="identity" href="/">{brand_image}<span>Postdoctoral researcher at KFUPM</span></a><nav aria-label="Primary navigation">{nav_html}</nav></div></header><main id="main" class="wrap">{body}</main><footer class="wrap footer"><span>© 2026 Mohammad Luqman</span><span class="social">{social}<a href="/feed.xml">RSS</a></span></footer></body></html>'''
def write(route,contents):
 out=DEST/route.lstrip('/');out.parent.mkdir(parents=True,exist_ok=True);out.write_text(contents,encoding='utf8')

def link(label,target):return f'<a href="{esc(target)}">{esc(label)}</a>'

def postlinks(post):return link(post['title'],post['url'])

# root-level pages and posts; avoid duplicate filenames/URLs
pages=[];posts=[];used={'index','blog','404'}
for p in sorted(SRC.rglob('*.md')):
 if p.name.upper()=='README.MD':continue
 if p.relative_to(SRC).parts[0]=='papers':continue  # built by scripts/papers.py
 fields,body=meta_read(p);is_blog=p.name.startswith('blog-')
 name=p.stem[5:] if is_blog else p.stem
 ident=slug(fields.get('slug',name))
 if not ident:raise SystemExit('Empty slug '+str(p))
 if is_blog:
  date=fields.get('date','')
  try: datetime.date.fromisoformat(date)
  except ValueError:raise SystemExit(f'Invalid date in {p}: use YYYY-MM-DD')
  if not date:raise SystemExit(f'Post missing date: {p}')
 else:
  if ident in used:raise SystemExit(f'Conflicting root page slug: {ident}')
  used.add(ident)
 title=fields.get('title') or re.search(r'^#\s+(.+)$',body,re.M).group(1) if (fields.get('title') or re.search(r'^#\s+(.+)$',body,re.M)) else ident.title()
 desc=fields.get('description',f'{title} - Mohammad Luqman')[:160]
 rendered=conv(p,body)
 if is_blog:
  category=fields.get('category','Research');tags=[t.strip() for t in fields.get('tags','').split(',') if t.strip()]
  # prevent collisions among blog slugs even if categories differ
  post={'slug':ident,'title':title,'description':desc,'date':date,'category':category,'tags':tags,'body':rendered,'url':f'/blog/{ident}/','source':p}
  if any(t['slug']==ident for t in posts):raise SystemExit(f'Duplicate blog slug: {ident}')
  posts.append(post)
 else:pages.append({'slug':ident,'title':title,'description':desc,'body':rendered})
extra_nav=[(p['title'],f"/{p['slug']}.html") for p in pages]
# make blog pages
posts.sort(key=lambda p:p['date'],reverse=True)
categories=defaultdict(list);tags=defaultdict(list)
for p in posts:
 categories[slug(p['category'])].append(p)
 for t in p['tags']: tags[slug(t)].append(p)
def sidebar():
 return '<aside class="sidebar"><h2>Categories</h2><ul>'+''.join(f'<li>{link(items[0]["category"],"/blog/category/"+cat+"/")} <span>({len(items)})</span></li>' for cat,items in sorted(categories.items()))+'</ul><h2>Tags</h2><div class="tags">'+''.join(link(t,'/blog/tag/'+slug(t)+'/') for t in sorted({t for p in posts for t in p['tags']}))+'</div><h2>Follow</h2><p>'+link('LinkedIn','https://www.linkedin.com/in/mohdluqman/')+' · '+link('RSS','/feed.xml')+'</p></aside>'
def post_listing(items):
 return ''.join(f'<article class="post-summary"><time datetime="{esc(p["date"])}">{esc(p["date"])}</time><h2>{postlinks(p)}</h2><p>{esc(p["description"])}</p><p class="muted">{link(p["category"],"/blog/category/"+slug(p["category"])+"/")}</p></article>' for p in items) or '<p>No posts published yet.</p>'
def layout(content):return '<div class="blog-layout"><div>'+content+'</div>'+sidebar()+'</div>'
write('/blog/index.html',shell('Blog','Writing about cybersecurity, trustworthy AI, IoT and research.','/blog/',layout('<h1>Writing & notes</h1><p class="intro">Notes from my research, teaching and the questions I keep coming back to.</p>'+post_listing(posts))))
for cat,items in categories.items():write(f'/blog/category/{cat}/index.html',shell(f'{items[0]["category"]} articles',f'Articles about {items[0]["category"]}.',f'/blog/category/{cat}/',layout(f'<p>{link("← All posts","/blog/")}</p><h1>{esc(items[0]["category"])}</h1>'+post_listing(items))))
for tag,items in tags.items():write(f'/blog/tag/{tag}/index.html',shell(f'{tag} articles',f'Posts tagged {tag}.',f'/blog/tag/{tag}/',layout(f'<p>{link("← All posts","/blog/")}</p><h1>#{esc(tag)}</h1>'+post_listing(items))))
for p in posts:
 chips=' '.join(link(t,'/blog/tag/'+slug(t)+'/') for t in p['tags'])
 content=f'<article class="article"><p>{link("← All posts","/blog/")}</p><time datetime="{esc(p["date"])}">{esc(p["date"])}</time><h1>{esc(p["title"])}</h1><p class="dek">{esc(p["description"])}</p><p>{link(p["category"],"/blog/category/"+slug(p["category"])+"/")}</p><div class="prose">{p["body"]}</div><div class="tags">{chips}</div><hr><p>Share: <a href="https://www.linkedin.com/sharing/share-offsite/?url={urllib.parse.quote(BASE+p["url"],safe='')}">LinkedIn</a> · <a href="https://twitter.com/intent/tweet?url={urllib.parse.quote(BASE+p["url"],safe='')}">X</a> · {link('RSS','/feed.xml')}</p></article>'
 write(p['url']+'index.html',shell(p['title'],p['description'],p['url'],layout(content),kind='BlogPosting',article=p))
 write('/amp/'+p['slug']+'/index.html',shell(p['title'],p['description'],'/amp/'+p['slug']+'/',layout(content),kind='BlogPosting',amp=True,article=p))
for p in pages:write('/'+p['slug']+'.html',shell(p['title'],p['description'],'/'+p['slug']+'.html','<article class="prose standalone">'+p['body']+'</article>'))
recent=post_listing(posts[:3]); more=''.join('<li>'+link(p['title'],'/'+p['slug']+'.html')+'</li>' for p in pages)
front='''<section class="hero"><div class="hero-intro"><div class="hero-copy"><p class="small">Postdoctoral researcher at KFUPM</p><h1>Hi, I'm Mohammad Luqman 👋</h1><p class="intro">I study how to keep connected devices and networks secure, especially when AI and edge computing are involved. I also enjoy teaching computer science and working with people who ask good questions.</p><div class="social-links"><a href="https://www.linkedin.com/in/mohdluqman/">LinkedIn</a><a href="https://orcid.org/0000-0002-3564-8275">ORCID</a><a href="https://scholar.google.com/citations?user=Y4ZxxVcAAAAJ">Google Scholar</a><a href="/blog/">Blog</a></div></div><img class="profile-photo" src="/assets/my-photo.jpg" width="176" height="176" alt="Portrait of Mohammad Luqman" fetchpriority="high"></div></section><section id="about"><h2>About me</h2><p>I'm a postdoctoral fellow at King Fahd University of Petroleum and Minerals. I completed my Ph.D. in Computer Science at Aligarh Muslim University in 2024. Most of my work starts with a practical question: how do we protect data as it moves between devices, networks and the cloud?</p></section><section id="research"><h2>Research and projects</h2><div class="plain-list"><h3>Secure IoT and wireless networks</h3><p>Making device authentication and data transmission safer without overlooking real-world constraints.</p><h3>AI and edge computing</h3><p>Studying how intelligent models can run and collaborate across distributed systems.</p><h3>Privacy in connected systems</h3><p>Exploring ways to protect sensitive data when computation happens beyond a single server.</p></div><p><a href="/research.html">Read about my research</a></p></section><section id="skills"><h2>Skills and expertise</h2><p><strong>Research areas:</strong> Cybersecurity, IoT security, privacy-preserving AI, wireless networks and cryptography.</p><p><strong>Programming and systems:</strong> Python, C/C++, Java, JavaScript, Linux, Docker, Git and NS-3.</p></section><section id="publications"><h2>Selected publications</h2><p><a href="https://doi.org/10.1007/s10791-026-09942-w">Lightweight CNN-based edge computing for secure image transmission (2026)</a></p><p><a href="https://doi.org/10.1007/s40815-025-02197-5">Collaborative edge computing for distributed IoT video model training (2026)</a></p><p><a href="https://doi.org/10.1007/s11235-024-01225-3">Secure data transmission in wireless networking (2024)</a></p><p><a href="/papers/">All papers with summaries and citations</a> · <a href="/publications.html">Selected publications</a></p></section>'''
front+=f'<section id="writing"><div class="heading-row"><h2>Latest from the blog</h2>{link("All posts","/blog/")}</div>{recent}</section>'
front+='''<section id="teaching"><h2>Teaching & mentorship</h2><p>I have taught computer networks, data communication and encryption systems to postgraduate students. I have also guided student projects and helped students connect theory with hands-on work.</p><p><a href="/experience.html">Teaching & experience</a></p></section><section id="contact"><h2>Contact</h2><p>Have a research question or an idea for a collaboration? You can reach me on <a href="https://www.linkedin.com/in/mohdluqman/">LinkedIn</a>.</p></section>'''
# Other Markdown pages are accessible through their own URLs and links in relevant sections.
write('/index.html',shell('Mohammad Luqman | Bits, Bytes & Opinions','Mohammad Luqman - postdoctoral researcher in cybersecurity, trustworthy AI, IoT and secure networks.','/',front))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from papers import build_papers
papers=build_papers(SRC,BASE,meta_read,conv,shell,write,DEST)
# machine-readable discoverability
from xml.sax.saxutils import escape as xe
entries=[('/', '2026-11-02'),('/blog/','2026-11-02')]+[(p['url'],p['date']) for p in posts]+[(f'/blog/category/{c}/','2026-11-02') for c in categories]+[(f'/blog/tag/{t}/','2026-11-02') for t in tags]+[(f'/{p["slug"]}.html','2026-11-02') for p in pages]+([('/papers/','2026-12-07')] if papers else [])+[(p['route'],p.get('updated','2026-12-07')) for p in papers]
write('/sitemap.xml','<?xml version="1.0" encoding="utf-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{xe(BASE+url)}</loc><lastmod>{date}</lastmod></url>' for url,date in entries)+'</urlset>')
write('/robots.txt',f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
feed_items=[]
for p in posts:
 published=datetime.datetime.strptime(p['date'],'%Y-%m-%d').replace(tzinfo=datetime.timezone.utc)
 categories_xml=''.join('<category>'+xe(v)+'</category>' for v in [p['category']]+p['tags'])
 feed_items.append('<item><title>'+xe(p['title'])+'</title><link>'+xe(BASE+p['url'])+'</link><guid isPermaLink="true">'+xe(BASE+p['url'])+'</guid><pubDate>'+published.strftime('%a, %d %b %Y %H:%M:%S GMT')+'</pubDate><description>'+xe(p['description'])+'</description><content:encoded><![CDATA['+p['body'].replace(']]>',']]]]><![CDATA[>')+']]></content:encoded>'+categories_xml+'</item>')
feed='<?xml version="1.0" encoding="utf-8"?><rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><title>Bits, Bytes &amp; Opinions - Mohammad Luqman</title><link>'+xe(BASE+'/blog/')+'</link><atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="'+xe(BASE+'/feed.xml')+'" rel="self" type="application/rss+xml"/><description>Notes on computing, research and teaching</description><language>en</language>'+''.join(feed_items)+'</channel></rss>'
write('/feed.xml',feed)
(DEST/'assets').mkdir(parents=True,exist_ok=True);shutil.copy(ROOT/'assets/site.css',DEST/'assets/site.css');shutil.copy(ROOT/'assets/my-photo.jpg',DEST/'assets/my-photo.jpg');shutil.copy(ROOT/'assets/name-mark.svg',DEST/'assets/name-mark.svg');shutil.copy(ROOT/'CNAME',DEST/'CNAME');(DEST/'.nojekyll').touch()
print(f'Built {len(papers)} paper pages, {len(pages)} root pages, {len(posts)} blog posts, {len(categories)} category pages, {len(tags)} tag pages, {len(posts)} AMP pages')
