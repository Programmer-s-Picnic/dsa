#!/usr/bin/env python3
"""Generate the video-first portal. Edit data/*.json, then run this script."""
from pathlib import Path
from html import escape
import json,re
from urllib.parse import quote
from xml.etree.ElementTree import Element, SubElement, ElementTree, register_namespace
ROOT=Path(__file__).resolve().parents[1]
def data(name):return json.loads((ROOT/'data'/f'{name}.json').read_text())
SITE=data('site');COURSES=data('courses');LESSONS=data('lessons');PROJECTS=data('projects');SORTING=data('sorting-series')
DOMAIN=SITE['domain']; LAYOUT='Learn With Champak'
def e(x): return escape(str(x),quote=True)
def url(p):return DOMAIN+p if p.startswith('/') else p
def link(title,h,cls='',new=False):
    return f'<a href="{e(h)}"{f" class={chr(34)}{e(cls)}{chr(34)}" if cls else ""}{(" target=\"_blank\" rel=\"noopener noreferrer\"" if new else "")}>{e(title)}</a>'
def write(path,body):
    f=ROOT/path.lstrip('/');f.parent.mkdir(parents=True,exist_ok=True);f.write_text(body,encoding='utf-8')
def button(title,h,cls='',new=False):return link(title,h,'btn '+cls,new)
def nav(tutor=False):
    return f'''<header class="top"><div class="wrap"><a class="brand" href="/"><img src="/assets/icons/icon-192.png" alt="" width="40" height="40"><span>Learn With Champak<small>Programming &amp; DSA</small></span></a><nav class="nav" aria-label="Main navigation"><a href="/#courses">Courses</a><a href="/videos/">Videos</a><a href="/projects/">Projects</a>{(link("Ask Champuter","/ask-champuter/") if tutor else "")}</nav><div class="actions">{button('Join Zoom',SITE['zoom'],'',True)}{button('WhatsApp',SITE['whatsapp'],'wa',True)}</div></div></header>'''
def foot():
    return f'''<footer class="footer"><div class="wrap"><div><strong>Learn With Champak</strong> · Champak Roy</div><div class="actions">{link('YouTube channel',SITE['youtube'],new=True)}{link('Zoom classes',SITE['zoom'],new=True)}{link('WhatsApp',SITE['whatsapp'],new=True)}</div></div></footer>'''
def page(title,path,description,body,lesson='',noindex=False):
    analytics = "" if noindex else '<script async src="https://www.googletagmanager.com/gtag/js?id=G-GSTQRQMLEE"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","G-GSTQRQMLEE")</script><script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8321261883090494"></script>'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | {LAYOUT}</title><meta name="description" content="{e(description)}"><meta name="robots" content="{'noindex, follow' if noindex else 'index, follow, max-image-preview:large'}"><link rel="canonical" href="{e(url(path))}"><link rel="icon" href="/assets/icons/icon-192.png"><link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#f2f8fd"><meta property="og:site_name" content="{LAYOUT}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(url(path))}"><link rel="stylesheet" href="/assets/css/portal.css"><script src="/assets/js/portal.js" defer></script>{analytics}</head><body{(' data-lesson="'+e(lesson)+'"') if lesson else ''}><a class="skip" href="#main-content">Skip to content</a>{nav(path in ("/","/python/"))}<main class="wrap" id="main-content">{body}</main>{foot()}</body></html>'''
def crumbs(*parts):return '<div class="breadcrumbs">'+link('Home','/')+''.join(' / '+(link(t,h) if h else e(t)) for t,h in parts)+'</div>'
def vid_label(k):return {'en':'English','hi':'Hinglish','original':'Watch video'}[k]
def vcard(l):
    vid=next(iter(l['videos'].values()))
    return f'''<a class="card video-card" href="/lessons/{e(l['id'])}/"><div class="video-thumb"><img data-video-thumbnail loading="lazy" src="https://i.ytimg.com/vi/{e(vid)}/hqdefault.jpg" alt="" width="480" height="270"></div><div class="content"><span class="tag">{e(l['level'])}</span><h3>{e(l['title'])}</h3><p>{e(l['description'])}</p><span class="course-meta">{e(' · '.join(vid_label(k) for k in l['videos']))}</span></div></a>'''
def ccard(c):
    n=sum(c['id'] in l['courses'] for l in LESSONS)
    status=f'{n} video lesson'+('s' if n!=1 else '') if n else 'Class materials · videos to be added' if c['resources'] else 'Course planned'
    return f'''<a class="card course" href="/{e(c['id'])}/"><span class="symbol {e(c['color'])}">{e(c['code'])}</span><h3>{e(c['name'])}</h3><p>{e(c['description'])}</p><span class="course-meta">{e(status)} →</span></a>'''
def projectcard(p):
    return f'''<a class="card video-card" href="/projects/{e(p['id'])}/"><img src="{e(p['image'])}" loading="lazy" alt="Champuter and Anita build a shopping cart" width="1280" height="720"><div class="content"><span class="tag pending">{'Video lessons' if p['videos'] else 'Parts 1 and 2 resources ready'}</span><h3>{e(p['title'])}</h3><p>{e(p['description'])}</p></div></a>'''
def project_links(p):
    return '<div class="actions">'+button('Open student lesson',p['resource'],'',True)+button('Python programs',p['code'],'secondary',True)+button('Tests / question JSON',p['questions'],'secondary',True)+button('Assignments',p['assignments'],'secondary',True)+'</div>'
def all_search():
    out=[('Ask Champuter — Python tutor','/ask-champuter/','Chat, Python code runner, debugging, dry runs and practice exercises')]
    for c in COURSES:out.append((c['name'],f"/{c['id']}/",c['description']))
    out.append((SORTING['title'],'/sorting/','Sorting playlist, algorithm visualizers and practice'))
    for l in LESSONS:out.append((l['title'],f"/lessons/{l['id']}/",l['description']+' · '+', '.join(l['courses'])))
    for p in PROJECTS:out.append((p['title'],f"/projects/{p['id']}/",p['description']))
    return '<div class="searchbar"><label for="lesson-search">Find a course or video</label><input type="search" id="lesson-search" placeholder="Search Python, sorting, Java…"></div><p class="muted" id="search-count" aria-live="polite"></p><div class="searchresults" id="search-results">'+''.join(f'<a class="search-result" data-search-entry href="{e(h)}"><strong>{e(t)}</strong><small>{e(d)}</small></a>' for t,h,d in out)+'</div>'
p=PROJECTS[0]
home=f'''<section class="hero"><div><h1>Learn programming.<br>Build real applications.</h1><p>Choose a course, watch the lesson, write code and practise. Learn with Champak Roy at your own pace or attend a live class.</p><div class="actions">{button('Explore courses','/#courses')}{button('Ask Champuter · Python Tutor','/ask-champuter/','secondary')}{button('Watch on YouTube',SITE['youtube'],'youtube',True)}</div></div><a class="hero-feature" href="/projects/{e(p['id'])}/"><img src="{e(p['image'])}" alt="Python shopping cart project with Champuter and Anita" width="1280" height="720"><div><span class="tag pending">Parts 1 and 2 resources ready</span><p><strong>{e(p['title'])}</strong><br>Collections → OOP → JSON → AI</p></div></a></section>
<section class="section" id="courses"><h2>Choose a course</h2><div class="grid">{''.join(ccard(c) for c in COURSES)}</div></section>
<section class="section"><div class="section-head"><h2>Video lessons</h2><div class="actions">{link('The Art of Sorting →','/sorting/')}{link('All video lessons →','/videos/')}</div></div><div class="grid">{''.join(vcard(l) for l in LESSONS[:3])}</div></section>
<section class="section"><h2>Find a lesson</h2>{all_search()}</section>'''
write('index.html',page('Programming courses and DSA','/','Learn Python, Java, SQL, C, C++ and algorithms with Champuter and real programming projects.',home))
for c in COURSES:
    ls=[l for l in LESSONS if c['id'] in l['courses']]
    levels=''.join(f'<div class="card level"><h3>{e(a["name"])}</h3><ul>'+''.join(f'<li>{e(t)}</li>' for t in a['topics'])+'</ul></div>' for a in c['levels'])
    notes=''.join(link(a['name'],a['url'],new=a['url'].startswith('https://')) for a in c['resources'])
    b=crumbs((c['name'],None))+f'<section class="subhero"><h1>{e(c["name"])}</h1><p class="muted">{e(c["description"])}</p>{(button("Ask Champuter — free Python tutor","/ask-champuter/") if c["id"]=="python" else "")}</section><section class="section"><h2>Video lessons</h2>'
    if ls:b+=f'<div class="grid">{ "".join(vcard(l) for l in ls) }</div>'
    else:b+='<div class="notice">The course is being organised. Individual YouTube videos will appear here when their links are supplied. Existing class materials are available below where present.</div>'
    b+='</section><section class="section"><h2>Learning path</h2><div class="grid">'+levels+'</div></section>'
    if notes:b+='<section class="section"><h2>Class materials</h2><p class="muted">Reference notes and practice retained from previous classes. These are not listed as completed video lessons until a matching video is added.</p><div class="resource-list">'+notes+'</div></section>'
    else:b+='<section class="section"><h2>Class materials</h2><p class="muted">C++ is a new dedicated track. The detailed lessons and corresponding videos are planned.</p></section>'
    if c['id'] in ('python','algorithms'):
        b+='<section class="section"><h2>The Art of Sorting</h2><div class="card"><p>Watch the series playlist and practise with all ten interactive sorting visualizers.</p>'+button('Open sorting series','/sorting/')+'</div></section>'
    if c['id'] in ('python','algorithms'):b+='<section class="section"><h2>Applied project</h2><div class="grid two">'+projectcard(p)+'</div></section>'
    write(c['id']+'/index.html',page(c['name']+' course','/'+c['id']+'/',c['description'],b))
for l in LESSONS:
    assert l['videos'] and all(re.fullmatch(r'[\w-]{11}',v) for v in l['videos'].values())
    vid=next(iter(l['videos'].values()))
    names=[c['name'] for c in COURSES if c['id'] in l['courses']]
    b=crumbs(('Video lessons','/videos/'),(l['title'],None))+f'''<section class="subhero"><span class="tag">{e(l['level'])} · {e(' / '.join(names))}</span><h1>{e(l['title'])}</h1><p class="muted">{e(l['description'])}</p></section><div class="lesson-layout"><div class="stack"><section class="card"><div class="video-panel" data-video-panel><div class="video-cover" style="background-image:url(https://i.ytimg.com/vi/{e(vid)}/hqdefault.jpg)"></div><button type="button" class="play" data-play>▶ Play lesson</button></div><div class="video-tabs" aria-label="Video language">{''.join(f'<button type="button" data-video-id="{e(v)}" aria-pressed="{"true" if v==vid else "false"}">{e(vid_label(k))}</button>' for k,v in l['videos'].items())}</div><a data-watch class="btn secondary" href="https://www.youtube.com/watch?v={e(vid)}" target="_blank" rel="noopener">Open video on YouTube</a><noscript><p>Use the YouTube link above to play the lesson.</p></noscript></section><section class="card"><h2>Lesson notes and practice</h2><p>{e(l['summary'])}</p>{button('Open lesson notes / visualizer',l['notes'],'secondary')}</section><section class="card"><h2>Programming assignment</h2><p>{e(l['assignment'])}</p>{button('Open Python web editor',SITE['editor'],'secondary',True)}</section><section class="card"><h2>Formal academic summary</h2><p>{e(l['summary'])}</p></section></div><aside class="card"><h2>Your progress</h2><p data-progress-text aria-live="polite"></p><div class="progress"><div data-progress-bar style="width:0"></div></div><ul class="checklist"><li><label><input type="checkbox" data-check="watched">Watched the video</label></li><li><label><input type="checkbox" data-check="notes">Reviewed notes</label></li><li><label><input type="checkbox" data-check="code">Ran the program</label></li><li><label><input type="checkbox" data-check="assignment">Completed assignment</label></li></ul><a class="btn wa" data-report href="{e(SITE['whatsapp'])}" target="_blank" rel="noopener">Report on WhatsApp</a><p class="muted">Progress is saved on this browser. Reports are sent by you.</p>{link('All videos →','/videos/')}</aside></div>'''
    write('lessons/'+l['id']+'/index.html',page(l['title'],'/lessons/'+l['id']+'/',l['description'],b,lesson=l['id']))
videos=crumbs(('Videos',None))+f'<section class="subhero"><h1>Video lessons</h1><p class="muted">Watch a lesson and practise using the material linked from the page.</p>{button("YouTube channel",SITE["youtube"],"youtube",True)}</section><section class="section"><div class="grid">{"".join(vcard(l) for l in LESSONS)}</div></section>'
videos += '<section class="section"><h2>The Art of Sorting</h2><div class="card"><p>Watch the playlist and use our complete interactive sorting library.</p>'+button('Open sorting series','/sorting/')+'</div></section>'
write('videos/index.html',page('Video lessons','/videos/','Browse Learn With Champak video lessons and their learning resources.',videos))
projects=crumbs(('Projects',None))+f'<section class="subhero"><h1>Build a real application</h1><p class="muted">Project-based programming: build in baby steps, understand design decisions, and test your work.</p></section><section class="section"><div class="grid two">{"".join(projectcard(p) for p in PROJECTS)}</div></section>'
write('projects/index.html',page('Applied programming projects','/projects/','Build real applications in baby steps.',projects))
for p in PROJECTS:
    def project_video_links(videos):
        return ' '.join(button(vid_label(k), 'https://www.youtube.com/watch?v='+v, 'youtube', True) for k,v in videos.items() if re.fullmatch(r'[\w-]{11}',v))
    masterlinks=project_video_links(p.get('videos',{}))
    def part_resources(x):
        if not x.get('resource'): return ''
        return '<p>'+e(x['description'])+'</p><div class="actions">'+button('Open student lesson',x['resource'],'',True)+button('Python programs',x['code'],'secondary',True)+button('Tests',x['questions'],'secondary',True)+button('Assignments',x['assignments'],'secondary',True)+'</div>'
    partlinks=''.join(f'<li><strong>Part {i+1} · {e(x["name"])}</strong><div class="actions">'+(project_video_links(x.get('videos',{})) or f'<span class="tag pending">{e(x["status"])}</span>')+'</div>'+part_resources(x)+'</li>' for i,x in enumerate(p["parts"]))
    b=crumbs(('Projects','/projects/'),(p['title'],None))+f'<section class="subhero"><h1>{e(p["title"])}</h1><p class="muted">{e(p["description"])}</p></section><section class="card"><img class="project-hero-img" src="{e(p["image"])}" alt="Champuter and Anita build a shopping cart" width="1280" height="720">{('<div class="actions">'+masterlinks+'</div>') if masterlinks else '<div class="notice">Parts 1 and 2 programming resources are ready. YouTube links will be added when supplied. The full masterclass is planned.</div>'}<h2>Part 1 — build a basic shopping cart</h2><p>Learn lists, tuples and dictionaries by building the cart, product catalogue, quantities and itemized bill. Then try the small data-driven recommendation preview.</p>{project_links(p)}<p>Check your understanding using the two tests and six assignments in the student lesson.</p>{button("Report on WhatsApp",SITE["whatsapp"],"wa",True)}</section><section class="section"><h2>Six parts, one evolving application</h2><div class="card"><ol class="part-list">'+partlinks+'</ol></div></section>'
    write('projects/'+p['id']+'/index.html',page(p['title'],'/projects/'+p['id']+'/',p['description'],b))
# Sorting: a series-wide playlist and individual video/visualizer links.
by_id={l['id']:l for l in LESSONS}
overview=by_id[SORTING['overview']]
cards=[]
for ep in SORTING['episodes']:
    l=by_id.get(ep['id'])
    videos_html=button('Watch lesson',f"/lessons/{ep['id']}/") if l else button('Browse playlist',SORTING['playlist'],'secondary',True)
    info=f'<span class="tag ready">{e(" / ".join(vid_label(k) for k in l["videos"]))}</span>' if l else '<span class="tag pending">No video in this playlist</span>'
    if ep['id'] in ('counting-sort','radix-sort'):
        info+=' · Shared Counting &amp; Radix Sort video'
    cards.append(f'<article class="card"><span class="tag">{e(ep["level"])}</span><h3>{e(ep["title"])}</h3><p>{e(ep["description"])}</p><p class="muted">Worst case: {e(ep["worst"])}</p>{info}<div class="actions" style="margin-top:12px">{videos_html}{button("Interactive lesson",ep["notes"],"secondary")}</div></article>')
b=crumbs(('DSA','/algorithms/'),(SORTING['title'],None))+f'<section class="hero single"><div><h1>{e(SORTING["title"])}</h1><p>Learn comparison, divide-and-conquer and non-comparison sorting methods. Watch the series playlist, then explore the animations and Python implementations. The playlist contains {len(SORTING["playlistEntries"])} videos in English and Hinglish.</p><div class="actions">{button("Watch sorting & searching playlist",SORTING["playlist"],"youtube",True)}{button("Watch series overview","/lessons/"+overview["id"]+"/","secondary")}{button("Binary Search — English / Hinglish","/lessons/binary-search/","secondary")}{button("Original sorting visualizer index","/python/sorting/","secondary")}</div></div></section><section class="section"><h2>Algorithms by difficulty</h2><div class="grid">{"".join(cards)}</div></section><section class="section"><div class="card"><h2>Formal academic comparison</h2><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;text-align:left"><thead><tr><th>Algorithm</th><th>Best</th><th>Average</th><th>Worst</th></tr></thead><tbody>'+''.join('<tr style="border-top:1px solid #cfdfeb"><th style="padding:10px">'+e(x['title'])+'</th><td style="padding:10px">'+e(x['best'])+'</td><td style="padding:10px">'+e(x['average'])+'</td><td style="padding:10px">'+e(x['worst'])+'</td></tr>' for x in SORTING['episodes'])+'</tbody></table></div><p class="muted">n = number of elements; k = key range or number of buckets; d = digits; b = radix. The distribution assumptions and implementation details matter.</p></div></section>'
write('sorting/index.html',page(SORTING['title'],'/sorting/','Learn sorting algorithms with the video playlist, interactive visualizers, Python code and complexity comparisons.',b))
# Shared navigation for retained older course material.
header='''<header class="pp-site-header" role="banner"><a class="pp-skip-link" href="#main-content">Skip to content</a><div class="pp-header-inner"><a class="pp-brand" data-pp-link="index.html" href="index.html"><span class="pp-brand-mark">DSA</span><span><strong>Learn With Champak</strong><small>Programming &amp; DSA</small></span></a><button aria-expanded="false" aria-label="Open navigation" class="pp-nav-toggle" type="button">☰</button><nav aria-label="Main navigation" class="pp-main-nav">'''+''.join(f'<a data-pp-link="{e(c["id"])}/index.html" href="{e(c["id"])}/index.html">{e(c["short"])}</a>' for c in COURSES)+f'''<a data-pp-link="videos/index.html" href="videos/index.html">Videos</a><a data-pp-link="projects/index.html" href="projects/index.html">Projects</a>{link('Zoom',SITE['zoom'],new=True)}{link('WhatsApp',SITE['whatsapp'],new=True)}</nav><form class="pp-search" role="search"><label class="sr-only" for="pp-site-search">Search lessons</label><input autocomplete="off" id="pp-site-search" placeholder="Search lessons..." type="search"><div class="pp-search-results" hidden id="pp-search-results"></div></form></div><div aria-label="Breadcrumb" class="pp-breadcrumbs" id="site-breadcrumbs"></div></header>'''
write('header.html',header)
write('footer.html',f'''<footer class="pp-site-footer" role="contentinfo"><div class="pp-footer-grid"><section><h2>Learn With Champak</h2><p>Programming and data structures through video lessons and practical applications.</p></section><section><h2>Courses and classes</h2><p>{link('Course catalogue','/#courses')} · {link('Videos','/videos/')} · {link('Projects','/projects/')}</p></section><section><h2>Contact</h2><p>{link('Zoom classes',SITE['zoom'],new=True)} · {link('WhatsApp',SITE['whatsapp'],new=True)} · {link('YouTube',SITE['youtube'],new=True)}</p></section></div><p class="pp-footer-bottom">© <span id="pp-year"></span> Champak Roy · Learn With Champak</p></footer>''')
notfound=f'''<section class="hero single"><h1>This page has moved</h1><p>The site was reorganised around Python, Java, SQL, C, C++ and DSA. Find the new course or consult the preserved earlier repository.</p><div class="actions">{button('Course homepage','/')}{button('Archived materials',SITE['archive'],'secondary',True)}</div><p class="muted">Older material has not been erased from Git history.</p></section>'''
write('404.html',page('Page moved','/404.html','Find your lesson on the new DSA portal.',notfound,noindex=True))
write('offline.html',page('Offline','/offline.html','Your internet connection is unavailable.','<section class="hero single"><h1>You are offline</h1><p>Reconnect to watch YouTube videos and fetch your lesson resources.</p>'+button('Retry homepage','/')+'</section>',noindex=True))
sitemap=[('/','Home')]+[(f'/{c["id"]}/',c['name']) for c in COURSES]+[('/videos/','Video lessons'),('/sorting/','The Art of Sorting'),('/projects/','Projects')]+[(f'/lessons/{l["id"]}/',l['title']) for l in LESSONS]+[(f'/projects/{p["id"]}/',p['title']) for p in PROJECTS]+[('/ask-champuter/','Ask Champuter — Python tutor')]
write('sitemap.html',page('Site map','/sitemap.html','Browse the active course and lesson pages.','<section class="subhero"><h1>Site map</h1></section><section class="section resource-list">'+''.join(link(t,h) for h,t in sitemap)+'</section>'))
register_namespace('',"http://www.sitemaps.org/schemas/sitemap/0.9")
root=Element("{http://www.sitemaps.org/schemas/sitemap/0.9}urlset")
for path,title in sitemap:
    SubElement(SubElement(root,"{http://www.sitemaps.org/schemas/sitemap/0.9}url"),"{http://www.sitemaps.org/schemas/sitemap/0.9}loc").text=url(path)
ElementTree(root).write(ROOT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
entries=[{'title':t,'group':'Course / video','path':h.lstrip('/'),'url':h.lstrip('/')+'index.html' if h.endswith('/') else h.lstrip('/')} for h,t in sitemap]
for c in COURSES:
    for a in c['resources']:
        if a['url'].startswith('/'):entries.append({'title':a['name'],'group':c['name']+' class material','path':a['url'].lstrip('/'),'url':a['url'].lstrip('/')+'index.html' if a['url'].endswith('/') else a['url'].lstrip('/')})
write('assets/data/site-map.json',json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
manifest={'id':'/','name':'Learn With Champak — Programming & DSA','short_name':'Champak DSA','start_url':'/','scope':'/','display':'standalone','background_color':'#f2f8fd','theme_color':'#14669a','icons':[{'src':'/assets/icons/icon-192.png','sizes':'192x192','type':'image/png'},{'src':'/assets/icons/icon-512.png','sizes':'512x512','type':'image/png'},{'src':'/assets/icons/icon-maskable-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'}]}
write('manifest.webmanifest',json.dumps(manifest,indent=2)+'\n')
print('Generated',len(sitemap),'active course, video and project routes')

