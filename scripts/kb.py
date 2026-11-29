"""Knowledge base (/kb/): skills, specs, notes (+ blog). Each entry: /kb/<type>/<slug>/ (HTML) + /kb/<type>/<slug>.md (raw).
Also writes api/kb.json, api/search-index.json, context-bundle.md. Called from build_extras.py."""
import os, re, json, glob, shutil
import markdown
SK_SRC = '/workspace/web-bot-skills'
# licence-checked: full text only where the skill or its upstream repo is MIT / Apache-2.0
FULL = {'accessibility':('MIT',None),'composition-patterns':('MIT','https://github.com/vercel-labs/agent-skills'),'performance':('MIT','https://github.com/addyosmani/web-quality-skills'),
 'react-best-practices':('MIT','https://github.com/vercel-labs/agent-skills'),'web-quality-audit':('MIT','https://github.com/addyosmani/web-quality-skills'),
 'frontend-design':('Apache-2.0','https://github.com/anthropics/skills'),'mcp-builder':('Apache-2.0','https://github.com/anthropics/skills'),'webapp-testing':('Apache-2.0','https://github.com/anthropics/skills'),
 'taste-skill':('MIT','https://github.com/Leonxlnx/taste-skill'),'impeccable':('Apache-2.0','https://github.com/pbakaus/impeccable'),
 'emil-design-eng':('MIT','https://github.com/emilkowalski/skills'),'baseline-ui':('MIT','https://github.com/ibelick/ui-skills')}
DIGEST_UP = {'web-design-guidelines':'https://github.com/vercel-labs/web-interface-guidelines','redesign-skill':'https://github.com/Leonxlnx/taste-skill'}
PRIVATE = {'workflow-ship-change','iterate-until-verified','secrets-management','deploy-to-vercel'}  # internal/ops, not published
def build(g):
    E, w, ml, U, BASE, ITEMS, UPD, ROOT, head, topbar, foot, SCRIPT, POSTS = [g[k] for k in 'E w ml U BASE ITEMS UPD ROOT head topbar foot SCRIPT POSTS'.split()]
    # Related resource cards on /kb/note pages reuse the homepage sheet's `.rel` card
    # (app.js related() markup + styles.css `.rel`) and the existing centered modal /
    # mobile bottom sheet (`#sheet` `#scrim` `#toast` in index.html + styles.css).
    # Section chrome is the shared extras `.refs` rule (scripts/build_extras.py).
    # The library CTA uses the existing kb `.btn` class in this file.
    # styles.css is linked before extras/kb CSS so typography stays with the article
    # stylesheet; the two declarations appended to `css` only cancel homepage leftovers
    # (styles.css `body{padding-bottom:64px}` and `a{text-decoration:none}`).
    _HAN = re.compile(r'[\u3400-\u9fff\uf900-\ufaff]')
    MORE = ['motion-primitives-com', 'www-beautifului-dev', 'www-shadcnblocks-com', 'reactbits-dev-animations-metallic-paint']
    SKIP_TAGS = {'blog', 'comparison'}
    TAG_CT = {'motion':'motion','motion design':'motion','lottie':'motion','gestures':'motion','animation':'motion','remotion':'motion','hyperframes':'motion','button':'button','card':'card','chat':'chat','input':'input','dialog':'dialog','table':'table','form':'form','nav':'nav','tabs':'tabs','icon':'icon','chart':'chart','carousel':'carousel','background':'background'}
    TAG_RT = {'motion':'motion','motion design':'motion','skill':'skill','skills':'skill','agent skills':'skill','mcp':'mcp','webmcp':'mcp','template':'template','tutorial':'tutorial','a11y':'a11y','accessibility':'a11y','accessible':'a11y','anti-slop':'anti-slop','design system':'design-system','design systems':'design-system','design-system':'design-system','tokens':'tokens-spec','tokens-spec':'tokens-spec','shadcn':'component-library'}
    def _load_media():
        fp = os.path.join(ROOT, 'media.js')
        raw = open(fp, encoding='utf-8').read()
        i = raw.find('{'); j = raw.rfind('}')
        try:
            return json.loads(raw[i:j+1])
        except Exception:
            return {}
    MEDIA = _load_media()
    def _tok(s):
        return (s or '').lower().strip()
    WEAK_PARTS = {'skill','skills','agent','agents','design','ui','app','code','tools','names','licences','licenses','kit','kits'}
    def _expand_tags(article_tags):
        out=[]
        for raw in article_tags or []:
            t=_tok(raw)
            if not t or t in SKIP_TAGS: continue
            out.append(t)
            for p in re.split(r'[\s/_-]+', t):
                if p and p not in SKIP_TAGS and p not in WEAK_PARTS and len(p)>=3 and p not in out:
                    out.append(p)
        return out
    def _is_weak_tag(t):
        words=[w for w in re.split(r'[\s/_-]+', t) if w]
        return bool(words) and all(w in WEAK_PARTS or len(w)<3 for w in words)
    def _item_tokens(i):
        toks = set()
        for k in ('tags', 'ct', 'rt', 'vs'):
            for x in i.get(k) or []:
                toks.add(_tok(x))
        if i.get('type'):
            toks.add(_tok(i['type']))
        return toks
    def pick_related_resources(article_tags, nmin=4, nmax=6):
        tags = _expand_tags(article_tags)
        want = set(tags)
        for t in tags:
            if TAG_CT.get(t): want.add(TAG_CT[t])
            if TAG_RT.get(t) and not _is_weak_tag(t): want.add(TAG_RT[t])
        scored = []
        by = {}
        for i in ITEMS:
            by[i['id']] = i
            toks = _item_tokens(i)
            overlap = len(want & toks)
            name = (i.get('name_en') or i.get('name') or '').lower()
            for t in tags:
                if len(t) >= 4 and t in name:
                    overlap += 1
            if overlap <= 0:
                continue
            has_img = 1 if (MEDIA.get(i['id']) or {}).get('img') else 0
            score = overlap * 10 + has_img * 3 + (1 if i.get('type') in ('library', 'style', 'component', 'effect', 'skill') else 0)
            scored.append((score, has_img, i))
        scored.sort(key=lambda x: (-x[0], -x[1], x[2]['id']))
        picked, seen = [], set()
        for score, has_img, i in scored:
            if i['id'] in seen: continue
            picked.append(i); seen.add(i['id'])
            if len(picked) >= nmax: break
        if len(picked) < nmin:
            for mid in MORE:
                if mid in seen: continue
                it = by.get(mid)
                if it:
                    picked.append(it); seen.add(mid)
                if len(picked) >= nmin: break
        if len(picked) < nmin:
            for i in ITEMS:
                if i['id'] in seen: continue
                if (MEDIA.get(i['id']) or {}).get('img'):
                    picked.append(i); seen.add(i['id'])
                if len(picked) >= nmin: break
        # Prefer real covers in the block (letter placeholders were the weak part of the first pass).
        def _has_img(i):
            return bool((MEDIA.get(i['id']) or {}).get('img'))
        extras = [i for i in ITEMS if i['id'] not in seen and _has_img(i)]
        filled=[]
        for i in picked:
            if _has_img(i) or not extras:
                filled.append(i)
            else:
                nxt=extras.pop(0); filled.append(nxt); seen.add(nxt['id'])
        picked=filled
        # Featured tile = first card; lead with a cover when we have one.
        if picked and not _has_img(picked[0]):
            for j,i in enumerate(picked[1:],1):
                if _has_img(i):
                    picked[0], picked[j] = picked[j], picked[0]
                    break
        return picked[:nmax]
    def library_href(root, article_tags, picked):
        from collections import Counter
        tags = _expand_tags(article_tags)
        mapped_ct = [TAG_CT[t] for t in tags if TAG_CT.get(t)]
        mapped_rt = [TAG_RT[t] for t in tags if TAG_RT.get(t)]
        if mapped_ct:
            return root + '?ct=' + Counter(mapped_ct).most_common(1)[0][0]
        if mapped_rt:
            return root + '?rt=' + Counter(mapped_rt).most_common(1)[0][0]
        c, r = Counter(), Counter()
        for i in picked:
            for ct in i.get('ct') or []: c[ct] += 1
            for rt in i.get('rt') or []: r[rt] += 1
        for ct, n in c.most_common():
            if ct != 'layout' and n >= 2:
                return root + '?ct=' + ct
        for rt, n in r.most_common():
            if rt not in ('inspiration', 'component-demo') and n >= 2:
                return root + '?rt=' + rt
        return root
    def card_title(i):
        zh_name = i.get('name') or ''
        en = g['en_name'](i) or i.get('name_en') or g['_strip_cjk'](zh_name) or zh_name
        # Chinese name only on zh-Hans / zh-Hant; every other locale gets the English / stripped name (no Han).
        zh = zh_name if _HAN.search(zh_name) else en
        return ml({'zh': zh, 'zht': zh, 'en': en, 'ja': en, 'ko': en, 'ms': en, 'vi': en, 'fr': en, 'es': en, 'de': en}, 'span')
    def related_section(e, root='../../../'):
        picked = pick_related_resources(e.get('tags') or [])
        if not picked:
            return ''
        href = library_href(root, e.get('tags') or [], picked)
        cards = []
        for n, i in enumerate(picked):
            mid = MEDIA.get(i['id']) or {}
            img = mid.get('img') or ''
            if img:
                # asset() in app.js already leaves https?/data/blob/protocol-relative
                # / root-relative URLs alone. The same rule is required here: prefixing
                # root ('../../../') onto a hotlinked og:image produced
                # src="../../../https://design.cash.app/..." which resolves to
                # /https://... (and /ui-resource-hub/https://... on GitHub Pages),
                # the 404s Meta HatchFeed was hitting ~1,300 times a day.
                if re.match(r'^(https?:|data:|blob:|//|/)', img):
                    src = img
                else:
                    src = root + img
                thumb = f'<img src="{E(src)}" alt="" loading="lazy" width="640" height="400">'
            else:
                seed = (i.get('name_en') or i.get('name') or '?')
                seed = g['_strip_cjk'](seed) or seed
                initials = E((seed.split('/')[-1][:2]) or '?')
                thumb = f'<span class="rm">{initials}</span>'
            feat = ' is-feature' if n == 0 else ''
            cards.append(
                f'<button type="button" class="kb-rel-card{feat}" data-open="{E(i["id"])}" data-evt="card_click" data-evt-from="kb_related" data-evt-id="{E(i["id"])}">'
                f'<span class="kb-rel-media">{thumb}</span>'
                f'<span class="kb-rel-cap"><b>{card_title(i)}</b></span>'
                f'</button>'
            )
        count = f'{len(ITEMS):,}'
        cta = (
            f'<a class="kb-rel-cta" href="{E(href)}" data-evt="cta_click" data-evt-from="kb_open_library">'
            f'{ml("kb_open_library")}<span class="kb-rel-n">{count}</span></a>'
        )
        # Pointer spotlight is scoped to this block (React Bits Spotlight Card language; see DESIGN_NOTES).
        spot = (
            '<script>(function(){var r=document.getElementById("kb-related");'
            'if(!r||matchMedia("(pointer:coarse)").matches)return;'
            'var raf=0,ev=null;r.addEventListener("pointermove",function(e){'
            'ev=e;if(raf)return;raf=requestAnimationFrame(function(){raf=0;'
            'var el=ev.target.closest(".kb-rel-card");if(!el||!r.contains(el))return;'
            'var b=el.getBoundingClientRect();'
            'el.style.setProperty("--mx",(ev.clientX-b.left)+"px");'
            'el.style.setProperty("--my",(ev.clientY-b.top)+"px")})},{passive:true})})();</script>'
        )
        return (
            f'<section class="refs" id="kb-related">'
            f'<div class="kb-rel-head"><div class="kb-rel-copy"><h2>{ml("kb_related")}</h2><p>{ml("kb_related_lead")}</p></div>{cta}</div>'
            f'<div class="kb-rel-grid" data-n="{len(picked)}">{"".join(cards)}</div>'
            f'{spot}'
            f'</section>'
        )
    def note_sheet_and_loader(root='../../../'):
        idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
        m = re.search(r'window\.__uhV=/\*UHV\*/(\{.*?})/\*/UHV\*/', idx)
        uhv = m.group(1) if m else '{}'
        # Same nodes as index.html (sheet / scrim / toast / play / menu). Clicks stay on
        # the article and open the existing centered modal / bottom sheet — never a drawer.
        return (
            f'<div class="scrim" id="scrim" hidden></div>'
            f'<aside class="sheet" id="sheet" role="dialog" aria-modal="true" aria-hidden="true"></aside>'
            f'<div class="play" id="play" hidden></div>'
            f'<div class="mscrim" id="menuScrim" hidden></div>'
            f'<div class="menu" id="menu" role="menu" hidden></div>'
            f'<div class="toast" id="toast"></div>'
            f'<script>window.__uhEmbed=true;window.__uhRoot={json.dumps(root)};'
            f'(function(){{var V=window.__uhV={uhv};'
            f'function vu(f,k){{return (window.__uhRoot||"")+f+"?h="+(V[k]||"0")}}'
            f'var L=document.documentElement.lang||"en";L={{"zh-Hans":"zh-CN","zh-Hant":"zh-TW"}}[L]||L;window.__uhL=L;'
            f'var EN=[vu("notes.js","notes"),vu("names_en.js","en")];'
            f'window.__uhEN=function(cb){{if(window.UI_EN&&window.UI_NOTES)return cb();var n=0;EN.forEach(function(u){{var e=document.createElement("script");e.src=u;e.async=true;e.onload=e.onerror=function(){{if(++n===EN.length)cb()}};document.body.appendChild(e)}})}};'
            f'function add(u){{var e=document.createElement("script");e.src=u;e.async=false;document.body.appendChild(e)}}'
            f'var q=[vu("split/i18n-"+L+".js","i18n"),(window.__uhRoot||"")+"app.js?v=27"];'
            f'function go(){{q.forEach(add)}}'
            f'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();'
            f'}})();</script>'
        )

    import sys; sys.path.insert(0, os.path.join(ROOT,'kb_src')); from specs import SPECS, NOTES
    src = os.path.join(ROOT,'kb_src','skills'); os.makedirs(src, exist_ok=True)
    if os.path.isdir(SK_SRC):
        for f in glob.glob(SK_SRC+'/*/SKILL.md'):
            n = f.split('/')[-2]
            if n in PRIVATE: continue
            if n in FULL: shutil.copy(f, os.path.join(src, n+'.md')); continue
            t = open(f, encoding='utf-8').read(); m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
            fm = m.group(0) if m else ''; heads = re.findall(r'^#{2,3} .+$', t[len(fm):], re.M)[:24]
            open(os.path.join(src, n+'.md'),'w',encoding='utf-8').write(fm + '\n'.join(heads) + '\n')  # digest only: no full text stored
    entries = []
    for f in sorted(glob.glob(src+'/*.md')):
        n = os.path.basename(f)[:-3]; t = open(f, encoding='utf-8').read()
        m = re.match(r'^---\n(.*?)\n---\n', t, re.S); fm = m.group(1) if m else ''; body = t[m.end():] if m else t
        d = re.search(r'^description:\s*(.+)$', fm, re.M); desc = d.group(1).strip().strip('"\'') if d else ''
        if desc in ('|','>','|-','>-',''):
            d2 = re.search(r'^description:\s*[|>]-?\s*\n((?:[ \t]+.+\n?)+)', fm, re.M); desc = ' '.join(d2.group(1).split()) if d2 else ''
        if n in FULL:
            lic, up = FULL[n]
            md = f"# Skill: {n}\n\n> {desc}\n\n*Licence: {lic}" + (f" · Upstream: {up}" if up else '') + " · Redistributed unmodified below.*\n\n" + body
            full = True
        else:
            up = DIGEST_UP.get(n); heads = re.findall(r'^#{2,3} (.+)$', body, re.M)[:24]
            md = f"# Skill: {n}\n\n> {desc}\n\n*Digest only: full text not redistributed here" + (f"; see upstream {up}" if up else '') + ".*\n\n## Outline\n" + '\n'.join(f'- {h}' for h in heads) + '\n'
            full = False; lic = None
        cat = 'design' if n in ('frontend-design','taste-skill','impeccable','emil-design-eng','redesign-skill','baseline-ui','web-design-guidelines','accessibility') else 'engineering'
        entries.append(dict(type='skill', slug=n, title=n, summary=desc[:300], tags=[cat]+(['full-text'] if full else ['digest']), md=md, license=lic, upstream=up))
    for slug,title,summ,tags,body,refs in SPECS:
        md = f"# {title}\n\n> {summ}\n" + body + ("\n## Sources\n" + '\n'.join(f'- [{a}]({u})' for a,u in refs) if refs else '')
        entries.append(dict(type='spec', slug=slug, title=title, summary=summ, tags=tags, md=md))
    for slug,title,summ,tags,body,refs in NOTES:
        md = f"# {title}\n\n> {summ}\n" + body + ("\n## References\n" + '\n'.join(f'- [{a}]({u})' for a,u in refs) if refs else '')
        entries.append(dict(type='note', slug=slug, title=title, summary=summ, tags=tags, md=md))
    for p in POSTS:
        txt = re.sub(r'<h2>(.*?)</h2>', r'\n## \1\n', p['en']); txt = re.sub(r'<li>', '- ', txt); txt = re.sub(r'<pre><code>(.*?)</code></pre>', lambda m: '\n```\n'+m.group(1)+'\n```\n', txt, flags=re.S)
        txt = re.sub(r'<strong>(.*?)</strong>', r'**\1**', txt); txt = re.sub(r'<code>(.*?)</code>', r'`\1`', txt); txt = re.sub(r'<[^>]+>', '\n', txt)
        txt = re.sub(r'\n{3,}', '\n\n', txt).replace('&lt;','<').replace('&gt;','>').replace('&amp;','&').strip()
        md = f"# {p['t']['en']}\n\n> {p['s']['en']}\n\nBlog post: <{BASE}blog/{p['slug']}/>\n\n{txt}\n\n## References\n" + '\n'.join(f'- [{t}]({u}) — {a}' for t,a,u in p['refs'])
        entries.append(dict(type='note', slug='blog-'+p['slug'], title=p['t']['en'], summary=p['s']['en'], tags=['blog']+p['tags'], md=md))
    for e in entries:
        e['url'] = f"{BASE}kb/{e['type']}/{e['slug']}/"; e['raw'] = f"{BASE}kb/{e['type']}/{e['slug']}.md"
    U.update({'kb':dict(zh='百科',zht='百科',en='Encyclopedia',ja='百科',ko='백과',ms='Ensiklopedia',vi='Bách khoa',fr='Encyclopédie',es='Enciclopedia',de='Enzyklopädie'),
      'kb_title':dict(zh='UI 设计百科',zht='UI 設計百科',en='UI design encyclopedia',ja='UIデザイン百科',ko='UI 디자인 백과',ms='Ensiklopedia reka bentuk UI',vi='Bách khoa thiết kế UI',fr='Encyclopédie du design UI',es='Enciclopedia de diseño UI',de='UI-Design-Enzyklopädie'),
      'kb_lede':dict(zh='组件、资源、skill、设计规范与经验，一处搜索；每条都有固定链接和原始 Markdown，可直接作为 AI Agent 的上下文。',zht='元件、資源、skill、設計規範與經驗，一處搜尋；每條都有固定連結和原始 Markdown，可直接作為 AI Agent 的上下文。',en='Components, resources, skills, design specs and lessons in one search. Every entry has a stable URL and raw Markdown you can feed to an AI agent as context.',ja='コンポーネント、リソース、スキル、デザイン仕様、知見をひとつの検索で。各項目に固定URLと生Markdownがあり、AIエージェントの文脈にそのまま使えます。',ko='컴포넌트, 리소스, 스킬, 디자인 규범, 경험을 한 번에 검색. 모든 항목에 고정 URL과 원본 Markdown이 있어 AI 에이전트 컨텍스트로 쓸 수 있습니다.',ms='Komponen, sumber, kemahiran, spesifikasi reka bentuk dan pengajaran dalam satu carian. Setiap entri ada URL tetap dan Markdown mentah untuk konteks ejen AI.',vi='Component, tài nguyên, skill, quy chuẩn thiết kế và kinh nghiệm trong một ô tìm kiếm. Mỗi mục có URL cố định và Markdown gốc để làm ngữ cảnh cho AI agent.',fr='Composants, ressources, skills, specs de design et leçons dans une seule recherche. Chaque entrée a une URL stable et un Markdown brut utilisable comme contexte d’agent IA.',es='Componentes, recursos, skills, especificaciones de diseño y lecciones en una sola búsqueda. Cada entrada tiene URL estable y Markdown en bruto para usar como contexto de un agente de IA.',de='Komponenten, Ressourcen, Skills, Design-Specs und Erfahrungen in einer Suche. Jeder Eintrag hat eine feste URL und rohes Markdown als Kontext für KI-Agents.'),
      'kb_ph':dict(zh='搜索组件、skill、规范、经验…',zht='搜尋元件、skill、規範、經驗…',en='Search components, skills, specs, lessons…',ja='コンポーネント・スキル・仕様・知見を検索…',ko='컴포넌트, 스킬, 규범, 경험 검색…',ms='Cari komponen, kemahiran, spesifikasi…',vi='Tìm component, skill, quy chuẩn, kinh nghiệm…',fr='Rechercher composants, skills, specs…',es='Buscar componentes, skills, especificaciones…',de='Komponenten, Skills, Specs suchen…'),
      'kb_bundle':dict(zh='复制上下文包',zht='複製上下文包',en='Copy context bundle',ja='コンテキスト一式をコピー',ko='컨텍스트 번들 복사',ms='Salin himpunan konteks',vi='Sao chép gói ngữ cảnh',fr='Copier le pack de contexte',es='Copiar paquete de contexto',de='Kontext-Paket kopieren'),
      'kb_dl':dict(zh='下载上下文包 .md',zht='下載上下文包 .md',en='Download context bundle .md',ja='コンテキスト一式 .md',ko='컨텍스트 번들 .md 다운로드',ms='Muat turun himpunan .md',vi='Tải gói ngữ cảnh .md',fr='Télécharger le pack .md',es='Descargar paquete .md',de='Kontext-Paket .md laden'),
      'kb_raw':dict(zh='原始 Markdown',zht='原始 Markdown',en='Raw Markdown',ja='生Markdown',ko='원본 Markdown',ms='Markdown mentah',vi='Markdown gốc',fr='Markdown brut',es='Markdown en bruto',de='Rohes Markdown'),
      'kb_copy':dict(zh='复制 .md',zht='複製 .md',en='Copy .md',ja='.md をコピー',ko='.md 복사',ms='Salin .md',vi='Sao chép .md',fr='Copier le .md',es='Copiar .md',de='.md kopieren'),
      'kb_en':dict(zh='本条目正文为英文，作为 AI Agent 上下文使用。',zht='本條目正文為英文，作為 AI Agent 上下文使用。',en='',ja='この項目の本文は英語です（AIエージェントの文脈用）。',ko='이 항목의 본문은 영어입니다(AI 에이전트 컨텍스트용).',ms='Kandungan entri ini dalam bahasa Inggeris (untuk konteks ejen AI).',vi='Nội dung mục này bằng tiếng Anh (dùng làm ngữ cảnh cho AI agent).',fr='Le contenu de cette entrée est en anglais (contexte pour agents IA).',es='El contenido de esta entrada está en inglés (contexto para agentes de IA).',de='Der Inhalt dieses Eintrags ist auf Englisch (Kontext für KI-Agents).'),
      'kb_post':dict(zh='阅读博客原文',zht='閱讀部落格原文',en='Read the blog post',ja='ブログ記事を読む',ko='블로그 글 읽기',ms='Baca artikel blog',vi='Đọc bài blog',fr='Lire l’article',es='Leer el artículo',de='Blogbeitrag lesen'),
      'ty_skill':dict(zh='Skill',zht='Skill',en='Skill',ja='スキル',ko='스킬',ms='Kemahiran',vi='Skill',fr='Skill',es='Skill',de='Skill'),
      'ty_spec':dict(zh='设计规范',zht='設計規範',en='Spec',ja='仕様',ko='규범',ms='Spesifikasi',vi='Quy chuẩn',fr='Spécification',es='Especificación',de='Spezifikation'),
      'ty_note':dict(zh='笔记',zht='筆記',en='Note',ja='ノート',ko='노트',ms='Nota',vi='Ghi chú',fr='Note',es='Nota',de='Notiz'),
      'kb_all':dict(zh='全部',zht='全部',en='All',ja='すべて',ko='전체',ms='Semua',vi='Tất cả',fr='Tout',es='Todo',de='Alle'),
      'kb_related':dict(zh='相关资源',zht='相關資源',en='Related resources',ja='関連リソース',ko='관련 리소스',ms='Sumber berkaitan',vi='Tài nguyên liên quan',fr='Ressources similaires',es='Recursos relacionados',de='Ähnliche Ressourcen'),
      'kb_related_lead':dict(zh='与本篇主题相近的资源，点开即可预览。',zht='與本篇主題相近的資源，點開即可預覽。',en='Nearby resources on this topic. Open a card to preview.',ja='この記事に近いリソースです。カードを開くとプレビューできます。',ko='이 글과 가까운 리소스입니다. 카드를 열면 미리볼 수 있습니다.',ms='Sumber berdekatan dengan topik ini. Buka kad untuk pratonton.',vi='Tài nguyên gần với chủ đề bài viết. Mở thẻ để xem trước.',fr='Ressources proches de ce sujet. Ouvrez une carte pour l’aperçu.',es='Recursos cercanos a este tema. Abre una tarjeta para previsualizar.',de='Ressourcen zum Thema dieses Artikels. Öffnen Sie eine Karte für die Vorschau.'),
      'kb_open_library':dict(zh='打开资源库',zht='打開資源庫',en='Open the resource library',ja='リソースライブラリを開く',ko='리소스 라이브러리 열기',ms='Buka pustaka sumber',vi='Mở thư viện tài nguyên',fr='Ouvrir la bibliothèque de ressources',es='Abrir la biblioteca de recursos',de='Ressourcenbibliothek öffnen')})
    css = """<style>.kbs{display:flex;gap:8px;align-items:center;padding:12px 14px;border-radius:14px;background:var(--surf);border:1px solid var(--line2);margin:6px 0 10px}.kbs input{flex:1;font:inherit;font-size:16px;border:0;background:none;color:var(--ink);outline:none}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 14px}.chips button{font:500 12.5px var(--sans);color:var(--ink2);background:var(--surf);border:1px solid var(--line);border-radius:99px;padding:5px 11px;cursor:pointer}.chips button.on{color:var(--bg);background:var(--ink);border-color:var(--ink)}
.res{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));padding-bottom:30px}.r{display:flex;flex-direction:column;gap:6px;padding:14px 16px;border-radius:14px;background:var(--surf);border:1px solid var(--line);text-decoration:none}.r:hover{border-color:var(--acc)}
.r .k{font:500 11px var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--acc)}.r b{font-size:15px}.r p{margin:0;color:var(--ink2);font-size:13px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.cnt{font:500 12px var(--mono);color:var(--ink3);margin:0 0 10px}
.acts{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.btn{font:500 13.5px var(--sans);text-decoration:none;color:var(--ink);background:var(--surf);border:1px solid var(--line2);border-radius:10px;padding:8px 13px;cursor:pointer}.btn.pri{background:var(--ink);color:var(--bg)}
.md table{border-collapse:collapse;width:100%;font-size:13.5px;display:block;overflow:auto}.md th,.md td{border:1px solid var(--line);padding:6px 9px;text-align:left}.md blockquote{margin:0;padding:2px 14px;border-left:3px solid var(--acc);color:var(--ink2)}.md a{color:var(--acc)}.md img{max-width:100%}.kba{margin:4px 0 18px}.kba .btn{font-size:13px;padding:7px 12px}.kbn{font-size:13px;color:var(--ink3);margin:0 0 14px;padding:8px 12px;border-radius:10px;background:var(--mat)}</style>"""
    copyjs = """<script>function cpx(t,b){(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).catch(function(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()}).finally(function(){if(b){var o=b.innerHTML;b.textContent='✓';setTimeout(function(){b.innerHTML=o},1200)}})}</script>"""
    # entry pages
    for e in entries:
        p = f"kb/{e['type']}/{e['slug']}"
        w(p+'.md', e['md'])
        html_body = markdown.markdown(e['md'], extensions=['fenced_code','tables'])
        h1m = re.match(r'\s*(<h1>.*?</h1>)', html_body, re.S); h1 = h1m.group(1) if h1m else ''; rest = html_body[h1m.end():] if h1m else html_body
        if e['slug'].startswith('blog-'):
            rest = re.sub(r'<p>Blog post: <a href="([^"]+)">[^<]*</a></p>', '', rest, count=1)
            postlink = f'<a class="btn" href="../../../blog/{e["slug"][5:]}/">{ml("kb_post")} →</a>'
        else: postlink = ''
        note = ''.join(f'<p class="kbn" data-l="{c}">{E(U["kb_en"][k])}</p>' for c,_,k in g['LANGS'] if U['kb_en'][k])
        ld = {'@context':'https://schema.org','@type':'TechArticle','headline':e['title'],'description':e['summary'],'url':e['url'],'dateModified':UPD[:10],'isPartOf':{'@type':'CollectionPage','name':'UI Hub encyclopedia','url':BASE+'kb/'},'encoding':{'@type':'MediaObject','contentUrl':e['raw'],'encodingFormat':'text/markdown'}}
        is_note = e['type']=='note'
        related = related_section(e) if is_note else ''
        page = head(f"{e['title']} · UI Hub encyclopedia", e['summary'][:160] or e['title'], p+'/', ld, '../../../')
        page_css = css
        if is_note:
            page = page.replace('<style>', '<link rel="stylesheet" href="../../../styles.css?v=15"><link rel="stylesheet" href="../../../kb-related.css?v=3"><style>', 1)
            page_css = css.replace('</style>', 'body{padding-bottom:0}article.md a{text-decoration:underline}</style>', 1)
        page += page_css + copyjs + f"""<body>{topbar('../../../','kb')}<article class="md"><p class="meta"><a href="../../">← {ml('kb')}</a> · {ml('ty_'+e['type'])} · {' · '.join(E(t) for t in e['tags'])}</p>
{h1}<div class="acts kba">{postlink}<a class="btn" href="../{e['slug']}.md">{ml('kb_raw')}</a><button class="btn" type="button" onclick="fetch('../{e['slug']}.md').then(r=>r.text()).then(t=>cpx(t,this))">{ml('kb_copy')}</button></div>{note}{rest}{related}</article>{foot('../../../')}{SCRIPT}{note_sheet_and_loader() if is_note else ''}</body></html>"""
        w(p+'/index.html', page)
    # api
    kbj = [{k:e.get(k) for k in ('type','slug','title','summary','tags','url','raw','license','upstream','md')} for e in entries]
    w('api/kb.json', json.dumps({'updated':UPD,'count':len(kbj),'types':['skill','spec','note'],'entries':kbj}, ensure_ascii=False))
    idx = [{'t':e['title'],'k':e['type'],'u':f"kb/{e['type']}/{e['slug']}/",'r':f"kb/{e['type']}/{e['slug']}.md",'d':e['summary'][:200],'g':e['tags']} for e in entries]
    _han = re.compile(r'[\u3400-\u9fff\uf900-\ufaff]')
    for o in idx:  # kb entries: Chinese titles/summaries stay for zh pages only
        if _han.search(o['t']+o['d']): o['tz'], o['dz'], o['t'], o['d'] = o['t'], o['d'], g['_strip_cjk'](o['t']) or o['u'], g['_strip_cjk'](o['d'])
    for i in ITEMS:
        # t/d are English (shown on every non-zh locale); tz/dz keep the Chinese original for zh-Hans / zh-Hant only
        zt, zd = i['name'], (i.get('note') or i.get('noteEn') or '')[:160]
        ne = i.get('noteEn') or ''
        et, ed = g['en_name'](i), (g['en_note'](i) or ('' if _han.search(ne) else ne))[:160]
        o = {'t':et,'k':'component' if i['type']=='style' else 'resource','u':i['url'],'d':ed,'g':(i.get('ct') or [])+(i.get('vs') or [])+[i['type']]}
        if zt != et and _han.search(zt): o['tz'] = zt
        if zd and zd != ed and _han.search(zd): o['dz'] = zd
        idx.append(o)
    w('api/search-index.json', json.dumps({'updated':UPD,'fields':{'t':'title','k':'kind: skill|spec|note|resource|component','u':'url (relative = on this site)','r':'raw markdown (kb only)','d':'description (English)','tz':'Chinese title (zh pages only)','dz':'Chinese description (zh pages only)','g':'tags'},'items':idx}, ensure_ascii=False, separators=(',',':')))
    # context bundle
    agents = open(os.path.join(ROOT,'AGENTS.md'),encoding='utf-8').read()
    bundle = f"# UI Hub context bundle ({UPD})\n\nSource: {BASE}kb/ · Full skills: {BASE}api/kb.json\n\n" + agents + "\n\n---\n\n# Design specs\n\n" + '\n\n'.join(e['md'] for e in entries if e['type']=='spec') + \
             "\n\n---\n\n# House style & lessons\n\n" + '\n\n'.join(e['md'] for e in entries if e['type']=='note' and not e['slug'].startswith('blog-')) + \
             "\n\n---\n\n# Skills index (fetch raw .md for full text)\n\n" + '\n'.join(f"- **{e['title']}** ({', '.join(e['tags'])}): {e['summary'][:180]} — {e['raw']}" for e in entries if e['type']=='skill') + \
             "\n\n# Blog notes\n\n" + '\n'.join(f"- {e['title']} — {e['raw']}" for e in entries if e['slug'].startswith('blog-')) + "\n"
    w('context-bundle.md', bundle)
    # index page
    from collections import Counter
    cnt = Counter(e['type'] for e in entries)
    chips = ''.join(f'<button type="button" data-k="{k}"{" class=on" if k=="" else ""}>{lab}</button>' for k,lab in [('',ml('kb_all')),('skill','Skills'),('spec','Specs'),('note','Notes'),('component','Components'),('resource','Resources')])
    ld = {'@context':'https://schema.org','@graph':[{'@type':'CollectionPage','name':'UI Hub design encyclopedia','url':BASE+'kb/','dateModified':UPD[:10]},
          {'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':n+1,'url':e['url'],'name':e['title']} for n,e in enumerate(entries)]}],
          'potentialAction':{'@type':'SearchAction','target':BASE+'kb/?q={search_term_string}','query-input':'required name=search_term_string'}}
    static = ''.join(f'<a class="r" href="{e["type"]}/{e["slug"]}/"><span class="k">{e["type"]}</span><b>{E(e["title"])}</b><p>{E(e["summary"])}</p></a>' for e in entries)
    w('kb/index.html', head('UI design encyclopedia · UI Hub', U['kb_lede']['en'], 'kb/', ld, '../') + css + copyjs + f"""<body>{topbar('../','kb')}<main class="wrap"><section class="hero" style="padding-bottom:16px"><p class="eb">KB · {cnt['skill']} skills · {cnt['spec']} specs · {cnt['note']} notes · {len(ITEMS)} resources</p><h1>{ml('kb_title')}</h1><p class="lede">{ml('kb_lede')}</p></section>
<div class="acts"><button class="btn pri" type="button" id="cb">{ml('kb_bundle')}</button><a class="btn" href="../context-bundle.md" download="ui-hub-context.md">{ml('kb_dl')}</a><a class="btn" href="../api/kb.json">api/kb.json</a><a class="btn" href="../api/search-index.json">api/search-index.json</a></div>
<label class="kbs"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input id="q" type="search" autocomplete="off">{''.join(f'<span data-l="{c}" hidden></span>' for c,_,_ in g['LANGS'])}</label>
<div class="chips" id="chips">{chips}</div><p class="cnt" id="cnt"></p><div class="res" id="res">{static}</div></main>{foot('../')}{SCRIPT}
<script>(function(){{var PH={json.dumps(U['kb_ph'],ensure_ascii=False)},M={{'zh-Hans':'zh','zh-Hant':'zht'}};function ph(){{var l=document.documentElement.lang;q.placeholder=PH[M[l]||l]||PH.en}}var q=document.getElementById('q'),res=document.getElementById('res'),cnt=document.getElementById('cnt'),K='',D=null;ph();document.getElementById('ls').addEventListener('change',function(){{ph();setTimeout(run,0)}});
var p=new URLSearchParams(location.search);if(p.get('q'))q.value=p.get('q');
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return{{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function run(){{if(!D)return;var t=q.value.trim().toLowerCase().split(/\\s+/).filter(Boolean),out=[];for(var i=0;i<D.length;i++){{var x=D[i];if(K&&x.k!==K)continue;var h=(x.t+' '+x.d+' '+(x.tz||'')+' '+(x.dz||'')+' '+(x.g||[]).join(' ')).toLowerCase(),ok=true,s=0;for(var j=0;j<t.length;j++){{var at=h.indexOf(t[j]);if(at<0){{ok=false;break}}s+=x.t.toLowerCase().indexOf(t[j])>=0?3:1}}if(ok)out.push([s+(x.r?2:0),x])}}
var Z=/^zh/.test(document.documentElement.lang);out.sort(function(a,b){{return b[0]-a[0]}});cnt.textContent=out.length+' results';res.innerHTML=out.slice(0,120).map(function(o){{var x=o[1],ext=!x.r&&/^https?:/.test(x.u);return '<a class="r" href="'+esc(x.r?'../'+x.u:x.u)+'"'+(ext?' target="_blank" rel="noopener"':'')+'><span class="k">'+x.k+(x.r?' · md':'')+'</span><b>'+esc(Z&&x.tz||x.t)+'</b><p>'+esc(Z&&x.dz||x.d)+'</p></a>'}}).join('')}}
fetch('../api/search-index.json').then(function(r){{return r.json()}}).then(function(j){{D=j.items;run()}});q.addEventListener('input',run);
document.querySelectorAll('#chips button').forEach(function(b){{b.addEventListener('click',function(){{K=b.dataset.k;document.querySelectorAll('#chips button').forEach(function(x){{x.classList.toggle('on',x===b)}});run()}})}});
document.getElementById('cb').addEventListener('click',function(){{var b=this;fetch('../context-bundle.md').then(function(r){{return r.text()}}).then(function(t){{cpx(t,b)}})}})}})();</script></body></html>""")
    return entries
