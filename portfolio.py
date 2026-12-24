"""Render editable portfolio content as static, accessible HTML. No client-side tokens."""
from datetime import datetime
from html import escape as e
from pathlib import Path
from urllib.parse import urlparse, unquote, quote, urlencode
import json
import re
import unicodedata

GROUPS = ('Conferences', 'Awards', 'Research')
KINDS = ('News', 'Achievement', 'Certification', 'Conference', 'LinkedIn')

def region(html, label, body):
    begin, end = [f'<!-- {label}-{side} -->' for side in ('START','END')]
    left, rest = html.split(begin)
    _, right = rest.split(end)
    return f'{left}{begin}\n{body}\n{end}{right}'

def read(path):
    return json.loads(path.read_text('utf-8'))

def media(root, raw, allowed):
    name = unquote(raw).removeprefix('/')
    path = root/name
    if (not re.fullmatch(r'uploads/[^/\\:?#\x00-\x1f]+',name)
        or path.suffix.lower() not in allowed or not path.is_file()
        or path.resolve().parent != (root/'uploads').resolve()):
        raise ValueError('Choose an existing upload of the correct file type.')
    return quote(name)

def link(root, value):
    if not value:
        return ''
    u = urlparse(value)
    if (u.scheme == 'https' and u.hostname and not u.username and not u.password
        and not re.search(r'[\s\\\x00-\x1f]',value)):
        return e(value)
    if re.fullmatch(r'[a-z]+\.html(#[\w-]+)?',value) and (root/u.path).is_file():
        return e(value)
    raise ValueError('Use a complete https:// link or a site page such as awards.html.')

def key(title):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC', title).casefold())

def classify(work):
    venue = work.get('publication','')
    text = venue + ' ' + work['title']
    if re.search(r'\b(?:conference|meeting|congress|symposium)\s+abstracts?\b|\babstract\s+(?:book|supplement)\b|^BPS20\d\d[-–—]', text.strip(),re.I) or re.match(r'^BPS20\d\d[-–—]',work['title']):
        return 'abstracts'
    if re.search(r'\b(?:bioRxiv|medRxiv|arXiv|ChemRxiv|preprint)\b',venue,re.I):
        return 'preprints'
    return 'additions'

def track(data, previous, baseline, curated, correction):
    # The deployed JSON is the persistent state, even on a fresh Actions checkout.
    old = previous['works']
    by_id = {w['id']:w for w in old}
    by_title = {key(w['title']):w for w in old}
    known = {key(w['title']) for w in baseline['works'] if w['id'] in curated}
    known.update(key(w['title']) for w in data['works'] if w['id'] in curated)
    seen = set()
    additions = []
    for w in data['works']:
        uid, title = w['id'], w['title'].strip()
        if not re.fullmatch(r'[\w-]+',uid) or not title:
            raise ValueError('Missing Scholar ID or title.')
        k = key(title)
        if uid == correction or re.match(r'^(?:(?:author|publisher)\s+)?(?:correction|erratum|corrigendum)\b', title,re.I):
            continue
        if uid in curated or k in known or k in seen:
            continue
        seen.add(k)
        prior = by_id.get(uid) or by_title.get(k)
        w['first_seen'] = prior.get('first_seen', previous['date']) if prior else data['date']
        additions.append(w)
    return sorted(additions, key=lambda w:w['first_seen'],reverse=True)

def scholar_items(data, additions):
    news = []
    groups = {k:[] for k in ('abstracts','preprints','additions')}
    for w in additions:
        url = 'https://scholar.google.com/citations?' + urlencode({
            'view_op':'view_citation','user':data['author'],'citation_for_view':data['author']+':'+w['id']})
        category = classify(w)
        kind = {'abstracts':'Conference abstract','preprints':'Preprint','additions':'Research update'}[category]
        source = w.get('publication','').strip()
        news.append(dict(title=w['title'],date=w['first_seen'],url=url,kind=kind,
                         summary='New on Google Scholar' + (' · '+source if source else '')))
        groups[category].append(f'<li><span class="year">{e(w["year"])}</span><div><span class="type">Google Scholar</span>'
            f'<h3><a href="{e(url)}">{e(w["title"])}</a></h3><p>{e(source)}</p></div></li>')
    return news, groups

def news_item(row,root,listing=False):
    title = e(row['title'].strip())
    url = link(root,row.get('url'))
    if url:
        title = f'<a href="{url}">{title}</a>'
    date = str(row['date'])
    when = datetime.strptime(date,'%Y' if len(date)==4 else '%Y-%m-%d')
    stamp = date if len(date)==4 else when.strftime('%b %d, %Y')
    kind = '' if row['kind']=='News' else f'<div class="topic">{e(row["kind"])}</div>'
    style = 'row' if listing else 'item'
    summary = e(row['summary'].strip())
    if not title or not summary:
        raise ValueError('Fill in both headline and summary.')
    return (f'<article class="{style}"><time class="stamp" datetime="{e(date)}">{stamp}</time>'
            f'<div>{kind}<h3>{title}</h3><p>{summary}</p></div></article>')

def gallery(photos, root):
    groups = {k:[] for k in GROUPS}
    strip = []
    for p in photos:
        src = media(root,p['photo'],('.jpg','.jpeg','.png','.webp'))
        title,caption,alt = [e(p[k].strip()) for k in ('title','caption','alt')]
        if not (title and caption and alt):
            raise ValueError('Please supply the photo title, caption and description.')
        section = p['section']
        anchor = section.lower()
        img = f'<img src="{src}" loading="lazy" alt="{alt}">'
        groups[section].append(f'<figure><a href="{src}" aria-label="Enlarge photo · {title}">{img}'
            f'<span aria-hidden="true">⤢</span></a><figcaption><h3>{title}</h3><p>{caption}</p></figcaption></figure>')
        strip.append(f'<a href="gallery.html#{anchor}" aria-label="{title}">{img}</a>')
    blocks, links = [], []
    for section,figures in groups.items():
        if not figures:
            continue
        anchor = section.lower()
        heading = {'Conferences':'Conferences &amp; presentations','Awards':'Scholarships &amp; awards','Research':'Research life'}[section]
        links.append(f'<a href="#{anchor}">{section}</a>')
        blocks.append(f'<section class="gallery-block" id="{anchor}"><h2>{heading}</h2>'
            f'<div class="photo-grid">{"".join(figures)}</div></section>')
    nav = ('<nav class="jump" aria-label="Gallery sections">'+''.join(links)+'<a href="#illustrations">Illustrations</a></nav>') if links else ''
    home = ('<section class="wrap glimpse"><div class="section-head"><h2>In pictures</h2><a href="gallery.html">View gallery</a></div>'
            '<div class="filmstrip">'+''.join(strip[:4])+'</div></section>') if strip else ''
    return nav + ''.join(blocks), home, groups

def build(root, pages, data, additions):
    folder = root.parent/'content'
    manual = read(folder/'updates.json')
    for row in manual:
        if row['kind'] not in KINDS:
            raise ValueError('Invalid category.')
    auto, pubs = scholar_items(data,additions)
    pub = pages['publications']
    for group,items in pubs.items():
        body = ''.join(items)
        if group=='additions' and body:
            body = '<h2>New on Google Scholar</h2><ul class="works">'+body+'</ul>'
        pub = region(pub,group.upper(),body)
    pages['publications'] = pub
    selected = {key(r['title']) for r in manual}
    rows = manual + [r for r in auto if key(r['title']) not in selected]
    rows.sort(key=lambda x:str(x['date']),reverse=True)
    stories = [news_item(r,root) for r in rows]
    pages['index'] = region(pages['index'],'NEWS','\n'.join(stories[:3]))
    pages['news'] = region(pages['news'],'NEWS','\n'.join(stories))
    photos,strip,groups = gallery(read(folder/'photos.json'), root)
    pages['gallery'] = region(pages['gallery'],'PHOTOS',photos)
    pages['index'] = region(pages['index'],'STRIP',strip)
    for page,tag,kinds,name,label in [
        ('awards','AWARDS',('Achievement','Certification'),'Awards','Scholarship photos'),
        ('conferences','TALKS',('Conference',),'Conferences','Conference photos')]:
        chunks = []
        for kind in kinds:
            items = [news_item(r,root,True) for r in rows if r['kind']==kind]
            if items:
                chunks.append(f'<section class="listing"><h2>{kind}s · {len(items)}</h2>{"".join(items)}</section>')
        pages[page] = region(pages[page],tag,''.join(chunks))
        photo_link = f'<a class="photo-link" href="gallery.html#{name.lower()}">{label}</a>' if groups[name] else ''
        pages[page] = region(pages[page],tag+'-LINK',photo_link)
    cv = media(root, read(folder/'cv.json')['file'],('.pdf','.docx'))
    kind = 'PDF' if cv.lower().endswith('.pdf') else 'Word'
    for page in ('index','about','contact'):
        pages[page],n = re.subn(r'data-cv href="[^"]+" download title="[^"]+"',
            f'data-cv href="{cv}" download title="Download CV ({kind})"',pages[page])
        if n != 1:
            raise ValueError('Missing CV link.')
    return pages
