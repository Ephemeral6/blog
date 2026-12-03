import argparse
import datetime
import html
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "posts"
BLOG_DIR = ROOT / "blog"

CJK = r"㐀-䶿一-鿿豈-﫿"
CJK_RE = re.compile(f"[{CJK}]")
CJK_ANY_RE = re.compile(f"[{CJK}　-〿＀-￯]")
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['’.-][A-Za-z0-9]+)*")
FN_DEF_RE = re.compile(r"^\[\^([A-Za-z0-9_-]+)\]:\s*(.*)$")
FN_REF_RE = re.compile(r"\[\^([A-Za-z0-9_-]+)\]")
HIDDEN_RE = re.compile(r'<span[^>]*aria-hidden="true"[^>]*>.*?</span>', re.S)
FIGURE_RE = re.compile(r"<figure\b.*?</figure>", re.S)
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
CJK_PER_MIN = 450
WORDS_PER_MIN = 220
LANG_LABELS = {"zh": "中文", "en": "English"}
SUB_TEXT = {
    "zh": ("有新文章时，发到你的邮箱。", "你的邮箱", "订阅",
           '也可以用 RSS 阅读器订阅 <a href="{base}feed.xml">feed.xml</a>。邮件由 <a href="https://follow.it" target="_blank" rel="noopener">follow.it</a> 发送，随时可以退订。'),
    "en": ("Get new posts by email.", "your email", "Subscribe",
           'Or subscribe to <a href="{base}feed.xml">feed.xml</a> in an RSS reader. Posts go out in Chinese; each has an English version. Emails are sent by <a href="https://follow.it" target="_blank" rel="noopener">follow.it</a>; unsubscribe any time.'),
}


def subscribe_block(cfg, lang, base):
    lead, placeholder, button, note = SUB_TEXT.get(lang, SUB_TEXT["zh"])
    action = html.escape(cfg["follow_it_action"])
    return f"""<section class="sub" aria-label="订阅" lang="{lang}">
  <p class="sub-cmd"><span aria-hidden="true">$ </span>subscribe</p>
  <p>{lead}</p>
  <form class="sub-form" action="{action}" method="post" target="_blank">
    <input type="email" name="email" required placeholder="{placeholder}" aria-label="{placeholder}" spellcheck="false" autocomplete="email">
    <button type="submit">{button}</button>
  </form>
  <p class="sub-note">{note.format(base=base)}</p>
</section>"""


def load_config():
    return json.loads((ROOT / "config.json").read_text(encoding="utf-8"))


def plain_text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", HIDDEN_RE.sub("", FIGURE_RE.sub("", fragment))))


def char_count(fragment):
    return len(re.sub(r"\s+", "", plain_text(fragment)))


def reading_minutes(fragment):
    text = plain_text(fragment)
    cjk = len(CJK_RE.findall(text))
    words = len(WORD_RE.findall(CJK_RE.sub(" ", text)))
    return max(1, math.ceil(cjk / CJK_PER_MIN + words / WORDS_PER_MIN))


def parse_post(path):
    raw = path.read_text(encoding="utf-8")
    text = raw.replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit(f"{path.name}: missing front matter")
    meta = {}
    for line in m.group(1).split("\n"):
        if line.strip():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    body = text[m.end():]
    lines = body.split("\n")
    title = meta.get("title")
    if lines and lines[0].startswith("# "):
        title = title or lines[0][2:].strip()
        lines = lines[1:]
    if not title:
        raise SystemExit(f"{path.name}: missing title")
    meta["title"] = title
    meta["draft"] = meta.get("draft", "false").lower() == "true"
    meta["listed"] = meta.get("list", "true").lower() != "false"
    meta["slug"] = meta.get("slug") or path.stem
    meta["lang"] = meta.get("lang") or "zh"
    meta["date"] = datetime.date.fromisoformat(meta["date"])
    try:
        content, toc = markdown_to_html("\n".join(lines))
    except ValueError as exc:
        raise SystemExit(f"{path.name}: {exc}")
    meta["content"] = content
    meta["toc"] = toc
    meta["chars"] = char_count(content)
    meta["minutes"] = reading_minutes(content)
    meta["source"] = path
    return meta


class Footnotes:
    def __init__(self, defs):
        self.defs = defs
        self.order = []
        self.refs = {}

    def ref(self, match):
        key = match.group(1)
        if key not in self.defs:
            raise ValueError(f"undefined footnote [^{key}]")
        if key not in self.order:
            self.order.append(key)
        n = self.order.index(key) + 1
        self.refs[key] = self.refs.get(key, 0) + 1
        rid = f"fnref-{key}" if self.refs[key] == 1 else f"fnref-{key}-{self.refs[key]}"
        return f'<sup class="fn-ref"><a id="{rid}" href="#fn-{key}" aria-label="脚注 {n}">[{n}]</a></sup>'


def inline(text, notes=None):
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\[([^\]^][^\]]*)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', out)
    if notes is not None:
        out = FN_REF_RE.sub(notes.ref, out)
    elif FN_REF_RE.search(out):
        raise ValueError(f"footnote not allowed here: {text[:40]!r}")
    return out


def with_count(tag, attrs, inner):
    count = char_count(inner)
    return f"<{tag}{attrs} data-c=\"{count}\">{inner}</{tag}>"


def figure(alt, src):
    target = (ROOT / src).resolve()
    if src.startswith("/") or not target.is_relative_to(ROOT) or not target.is_file():
        raise ValueError(f"image not found under site root: {src!r}")
    if target.suffix.lower() == ".svg":
        svg = target.read_text(encoding="utf-8").strip()
        if not svg.startswith("<svg"):
            raise ValueError(f"svg must start with <svg: {src!r}")
        return f'<figure class="fig">\n{svg}\n</figure>'
    return f'<figure class="fig"><img src="../{html.escape(src)}" alt="{html.escape(alt)}" loading="lazy"></figure>'


def quote_line(line, notes):
    text = line[1:].strip()
    if CJK_ANY_RE.search(text):
        return '<p class="q-zh">' + inline(text, notes) + "</p>"
    return '<p class="q-en" lang="en">' + inline(text, notes) + "</p>"


def markdown_to_html(src):
    defs = {}
    kept = []
    for line in src.split("\n"):
        m = FN_DEF_RE.match(line)
        if m:
            key, value = m.group(1), m.group(2).strip()
            if key in defs:
                raise ValueError(f"duplicate footnote definition [^{key}]")
            if not value:
                raise ValueError(f"empty footnote definition [^{key}]")
            defs[key] = value
        else:
            kept.append(line)
    notes = Footnotes(defs)
    blocks = [b for b in re.split(r"\n\s*\n", "\n".join(kept).strip("\n")) if b.strip()]
    parts = []
    toc = []
    for block in blocks:
        lines = block.split("\n")
        first = lines[0]
        if first.startswith("## ") and len(lines) == 1:
            sid = f"s{len(toc) + 1}"
            heading = first[3:].strip()
            toc.append((sid, heading))
            parts.append(with_count("h2", f' id="{sid}"', inline(heading)))
        elif first.startswith("### ") and len(lines) == 1:
            parts.append(with_count("h3", "", inline(first[4:].strip())))
        elif len(lines) == 1 and IMAGE_RE.fullmatch(first.strip()):
            m = IMAGE_RE.fullmatch(first.strip())
            parts.append(figure(m.group(1), m.group(2)))
        elif all(line.startswith(">") for line in lines):
            rendered = [quote_line(line, notes) for line in lines]
            kinds = {("en" if 'class="q-en"' in r else "zh") for r in rendered}
            cls = "bilingual" if len(kinds) == 2 else "mono-" + kinds.pop()
            parts.append(with_count("blockquote", f' class="{cls}"', "\n".join(rendered)))
        elif all(re.match(r"[-*] ", line) for line in lines):
            items = "\n".join(f"<li>{inline(line[2:].strip(), notes)}</li>" for line in lines)
            parts.append(with_count("ul", "", f"\n{items}\n"))
        elif all(re.match(r"\d+\. ", line) for line in lines):
            items = "\n".join(f"<li>{inline(line.split('. ', 1)[1].strip(), notes)}</li>" for line in lines)
            parts.append(with_count("ol", "", f"\n{items}\n"))
        elif any(line.startswith(("#", ">", "- ", "* ")) or re.match(r"\d+\. ", line) for line in lines):
            raise ValueError(f"unsupported markdown block: {first[:40]!r}")
        else:
            inner = "<br>\n".join(inline(line.strip(), notes) for line in lines)
            parts.append(with_count("p", "", inner))
    unused = [k for k in defs if k not in notes.order]
    if unused:
        raise ValueError("unused footnote definition(s): " + ", ".join(f"[^{k}]" for k in unused))
    if notes.order:
        items = "\n".join(
            f'<li id="fn-{key}">{inline(defs[key], None)} <a class="fn-back" href="#fnref-{key}" aria-label="返回正文">↩</a></li>'
            for key in notes.order)
        parts.append(with_count("section", ' class="footnotes" aria-label="脚注"',
                                f'\n<p class="fn-head"><span aria-hidden="true">-- </span>脚注<span aria-hidden="true"> --</span></p>\n<ol>\n{items}\n</ol>\n'))
    return "\n".join(parts), toc


def illustrative_chunks(text):
    chunks = []
    for m in re.finditer(rf"\s*[A-Za-z]+|\s*\d+|\s*[{CJK}]|\s*[^\sA-Za-z\d{CJK}]+|\s+", text):
        piece = m.group(0)
        core = piece.lstrip()
        lead = piece[: len(piece) - len(core)]
        if core.isascii() and core.isalpha() and len(core) > 5:
            for suffix in ("ence", "ance", "tion", "ing", "ers", "ed", "ly", "s"):
                if core.lower().endswith(suffix) and len(core) - len(suffix) >= 3:
                    chunks += [lead + core[: -len(suffix)], core[-len(suffix):]]
                    break
            else:
                chunks.append(piece)
        else:
            chunks.append(piece)
    return chunks


def token_title(title):
    spans = "".join(
        f'<span class="tk tk{i % 6}" title="chunk #{i + 1}">{html.escape(c)}</span>'
        for i, c in enumerate(illustrative_chunks(title)))
    return f'<span class="sr-only">{html.escape(title)}</span><span class="tks" aria-hidden="true">{spans}</span>'


def fmt(n):
    return f"{n:,}"


def page(cfg, *, title, body, active, base, description=None, noindex=False, canonical="", head_extra="", tail=""):
    full_title = title if title == cfg["site_name"] else f"{title} · {cfg['site_name']}"
    desc = html.escape(description or cfg["description"])
    robots = '\n<meta name="robots" content="noindex">' if noindex else ""
    today = datetime.date.today()

    def nav(href, label, key):
        current = ' class="active" aria-current="page"' if active == key else ""
        return f'<a href="{base}{href}"{current}>{label}</a>'

    return f"""<!DOCTYPE html>
<html lang="{cfg['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{desc}">{robots}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{html.escape(cfg['site_name'])}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{cfg['site_url']}/{canonical}">
<link rel="canonical" href="{cfg['site_url']}/{canonical}">
<meta name="theme-color" content="#F5F5F0" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0B0D0A" media="(prefers-color-scheme: dark)">
<link rel="alternate" type="text/plain" href="{base}llms.txt" title="llms.txt">
<link rel="alternate" type="application/json" href="{base}posts.json" title="posts.json">
<link rel="alternate" type="application/atom+xml" href="{base}feed.xml" title="{html.escape(cfg['site_name'])}">{head_extra}
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<script>try{{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<link rel="stylesheet" href="{base}assets/style.css">
</head>
<body>
<a class="skip-link" href="#main">跳到正文</a>
<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="{base}index.html"><span class="brand-path" aria-hidden="true">~/</span>{html.escape(cfg['site_name'])}</a>
    <nav class="nav" aria-label="主导航">
      {nav('index.html', '首页', 'home')}
      {nav('blog.html', '博客', 'blog')}
      <button class="theme-toggle" type="button" aria-label="切换深浅色" title="切换深浅色">
        <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg>
        <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>
      </button>
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="foot">
  <div class="foot-inner">
    <div class="foot-who">{html.escape(cfg['site_name'])} <span lang="en">{html.escape(cfg['site_name_en'])}</span></div>
    <div class="foot-links">
      <a href="https://github.com/{cfg['github_handle']}" target="_blank" rel="noopener">github</a>
      <a href="mailto:3250101086@zju.edu.cn">email</a>
      <a href="{base}feed.xml">rss</a>
      <a href="{base}llms.txt">llms.txt</a>
      <a href="{base}posts.json">posts.json</a>
    </div>
    <div class="foot-meta"><span>build {today.isoformat()}</span><span>python tools/build.py</span><span>stdlib only</span><span>© {today.year}</span></div>
  </div>
</footer>{tail}
<script src="{base}assets/site.js"></script>
</body>
</html>
"""


def langs(post):
    extra = f" · {post['translation_lang']}" if post.get("translation") else ""
    return html.escape(post["lang"] + extra)


def status_tag(post):
    if post["draft"]:
        return '<span class="st st-draft">draft</span>'
    return '<span class="st">v1</span>'


def render_post(cfg, post):
    count = len(post["toc"])
    toc_items = "\n".join(
        f'    <li><a href="#{sid}"><span class="tree" aria-hidden="true">{"└─" if i == count - 1 else "├─"}</span><span class="toc-t">{inline(h)}</span></a></li>'
        for i, (sid, h) in enumerate(post["toc"]))
    toc = f"""<aside class="ar-toc" aria-label="目录">
  <p class="toc-head"><span aria-hidden="true">$ </span>tree --sections</p>
  <ol>
{toc_items}
  </ol>
</aside>""" if post["toc"] else ""
    notice = '<p class="draft-notice"><span aria-hidden="true">! </span>这是一篇草稿，内容可能还会修改。</p>' if post["draft"] else ""
    slug = post["slug"]
    src_row = "" if post["draft"] else f'<div><dt>src</dt><dd><a href="{slug}.md">{slug}.md</a></dd></div>'
    head_extra = "" if post["draft"] else f'\n<link rel="alternate" type="text/markdown" href="{slug}.md" title="Markdown 原文">'
    switch = ""
    if post.get("translation"):
        t, tl = html.escape(post["translation"]), html.escape(post["translation_lang"])
        head_extra += f'\n<link rel="alternate" hreflang="{tl}" href="{t}.html">'
        opts = sorted([(post["lang"], None), (post["translation_lang"], t)], key=lambda o: o[0] != "zh")
        links = "".join(
            f'<span class="lsw-on" aria-current="page" lang="{html.escape(code)}">{LANG_LABELS.get(code, code)}</span>' if href is None
            else f'<a href="{href}.html" hreflang="{html.escape(code)}" lang="{html.escape(code)}">{LANG_LABELS.get(code, code)}</a>'
            for code, href in opts)
        switch = f'\n  <nav class="lsw" aria-label="语言 / Language">{links}</nav>'
    body = f"""<div class="ar-page">
<header class="ar-head" id="main" tabindex="-1">
  <nav class="ar-crumb" aria-label="路径"><a href="../index.html">~</a><span aria-hidden="true">/</span><a href="../blog.html">blog</a><span aria-hidden="true">/</span><span class="crumb-file">{html.escape(slug)}.md</span></nav>
  <h1>{inline(post['title'])}</h1>{switch}
  <dl class="fm">
    <div><dt>date</dt><dd><time datetime="{post['date'].isoformat()}">{post['date'].isoformat()}</time></dd></div>
    <div><dt>chars</dt><dd>{fmt(post['chars'])} 字符</dd></div>
    <div><dt>read</dt><dd>约 {post['minutes']} 分钟</dd></div>
    <div><dt>lang</dt><dd>{html.escape(post['lang'])}</dd></div>
    <div><dt>status</dt><dd>{status_tag(post)}</dd></div>
    {src_row}
  </dl>
  {notice}
</header>
{toc}
<article class="ar-main article" lang="{html.escape(post['lang'])}" data-chars="{post['chars']}">
{post['content']}
</article>
{subscribe_block(cfg, post['lang'], '../')}
<footer class="ar-end"><span class="eof" aria-hidden="true">EOF</span><a href="../blog.html"><span aria-hidden="true">$ </span>cd ../blog</a></footer>
</div>"""
    tail = f"""
<div class="ctx" hidden aria-hidden="true" title="阅读进度：已读字符数 / 全文字符数（按字符计，不是 token）"><span class="ctx-k">ctx</span> <span class="ctx-n">0</span> / {fmt(post['chars'])} <span class="ctx-u">字符</span></div>"""
    return page(cfg, title=post["title"], body=body, active="blog", base="../",
                noindex=post["draft"], canonical=f"blog/{slug}.html", head_extra=head_extra, tail=tail)


def render_blog_index(cfg, posts):
    if posts:
        rows = "\n".join(f"""      <article class="post-row">
        <div class="post-meta"><time datetime="{p['date'].isoformat()}">{p['date'].isoformat()}</time><span>{fmt(p['chars'])} 字符</span><span>约 {p['minutes']} 分钟</span><span>{langs(p)}</span>{status_tag(p)}</div>
        <h2 class="post-title"><a href="blog/{p['slug']}.html">{inline(p['title'])}</a></h2>
      </article>""" for p in posts)
    else:
        rows = '      <p class="empty">还没有已发布的文章。</p>'
    body = f"""<section class="page-hero">
  <div class="page" id="main" tabindex="-1">
    <p class="cmd"><span class="ps1">~/guancheng</span> <span class="dollar" aria-hidden="true">$</span> ls -l posts/</p>
    <h1>博客</h1>
    <p class="lede">关于 AI agent、AI for Science，以及怎样把 token 变成智能。</p>
  </div>
</section>
<section class="term">
  <div class="page">
    <p class="total">total {len(posts)}</p>
    <div class="post-list">
{rows}
    </div>
{subscribe_block(cfg, 'zh', '')}
  </div>
</section>"""
    return page(cfg, title="博客", body=body, active="blog", base="", canonical="blog.html")


def render_home(cfg, posts):
    if posts:
        items = "\n".join(
            f'      <li class="ls-row"><span class="ls-meta"><time datetime="{p["date"].isoformat()}">{p["date"].isoformat()}</time>'
            f'<span>{fmt(p["chars"])} 字符</span><span>{langs(p)}</span>{status_tag(p)}</span>'
            f'<a class="ls-title" href="blog/{p["slug"]}.html">{token_title(p["title"])}</a></li>'
            for p in posts[:5])
        latest = (f'<p class="total">total {len(posts)}</p>\n    <ul class="ls">\n{items}\n    </ul>\n'
                  '    <p class="note"><span aria-hidden="true">※ </span>标题的彩色分块只是示意，按简单规则切分，并非真实 tokenizer 的输出。</p>')
    else:
        latest = '<p class="total">total 0</p>\n    <p class="empty">还没有已发布的文章。</p>'
    fragment = (ROOT / "src" / "home.html").read_text(encoding="utf-8")
    body = fragment.replace("{{latest_posts}}", latest)
    return page(cfg, title=cfg["site_name"], body=body, active="home", base="", canonical="")


def post_record(cfg, p):
    return {
        "slug": p["slug"],
        "title": p["title"],
        "date": p["date"].isoformat(),
        "lang": p["lang"],
        "chars": p["chars"],
        "reading_minutes": p["minutes"],
        "path": f"blog/{p['slug']}.html",
        "url": f"{cfg['site_url']}/blog/{p['slug']}.html",
        "markdown": f"{cfg['site_url']}/blog/{p['slug']}.md",
    }


def render_posts_json(cfg, published):
    data = {
        "site": cfg["site_url"],
        "author": cfg["author"],
        "author_en": cfg["site_name_en"],
        "generated": datetime.date.today().isoformat(),
        "chars_note": "chars = non-whitespace characters of the rendered post body, not tokens",
        "posts": [post_record(cfg, p) for p in published],
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def render_llms(cfg, published):
    url = cfg["site_url"]
    if published:
        lines = "\n".join(
            f"- [{p['title']}]({url}/blog/{p['slug']}.md): {p['date'].isoformat()}, {p['lang']}, {fmt(p['chars'])} 字符, 约 {p['minutes']} 分钟"
            for p in published)
    else:
        lines = "- 暂无已发布的文章。"
    return f"""# {cfg['site_name']} {cfg['site_name_en']}

> {cfg['description']}

本站是纯静态页面。每篇已发布文章都有同名的 Markdown 原文（把 .html 换成 .md），元数据见 posts.json。字符数按正文非空白字符计，不是 token 数。

## Posts

{lines}

## Optional

- [posts.json]({url}/posts.json): 已发布文章的元数据
- [首页]({url}/index.html)
- [GitHub](https://github.com/{cfg['github_handle']})
"""


def render_feed(cfg, published):
    url = cfg["site_url"]
    items = [p for p in published if p.get("feed", "true").lower() != "false"]
    updated = max((p["date"] for p in items), default=datetime.date(2026, 1, 1)).isoformat() + "T00:00:00Z"
    entries = []
    for p in items:
        link = f"{url}/blog/{p['slug']}.html"
        body = FIGURE_RE.sub("", p["content"])
        entries.append(f"""  <entry xml:base="{url}/blog/" xml:lang="{html.escape(p['lang'])}">
    <title>{html.escape(p['title'])}</title>
    <link rel="alternate" href="{link}"/>
    <id>{link}</id>
    <published>{p['date'].isoformat()}T00:00:00Z</published>
    <updated>{p['date'].isoformat()}T00:00:00Z</updated>
    <content type="html">{html.escape(body)}</content>
  </entry>""")
    return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>{html.escape(cfg['site_name'])} {html.escape(cfg['site_name_en'])}</title>
  <subtitle>{html.escape(cfg['description'])}</subtitle>
  <link rel="self" href="{url}/feed.xml"/>
  <link rel="alternate" href="{url}/blog.html"/>
  <id>{url}/</id>
  <updated>{updated}</updated>
  <author><name>{html.escape(cfg['author'])}</name></author>
{chr(10).join(entries)}
</feed>
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {path.relative_to(ROOT).as_posix()}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--drafts", action="store_true")
    args = parser.parse_args()
    cfg = load_config()
    posts = [parse_post(p) for p in sorted(POSTS_DIR.glob("*.md"))]
    skipped = [p for p in posts if p["draft"] and not args.drafts]
    posts = [p for p in posts if args.drafts or not p["draft"]]
    by_slug = {p["slug"]: p for p in posts}
    for p in posts:
        if p.get("translation"):
            if p["translation"] not in by_slug:
                raise SystemExit(f"{p['slug']}: translation {p['translation']!r} not found")
            p["translation_lang"] = by_slug[p["translation"]]["lang"]
    posts.sort(key=lambda p: p["date"], reverse=True)
    published = [p for p in posts if not p["draft"]]
    if BLOG_DIR.exists():
        for old in list(BLOG_DIR.glob("*.html")) + list(BLOG_DIR.glob("*.md")):
            old.unlink()
    for post in posts:
        write(BLOG_DIR / f"{post['slug']}.html", render_post(cfg, post))
        print(f"  {post['slug']}: {fmt(post['chars'])} chars, ~{post['minutes']} min, {len(post['toc'])} sections{', draft' if post['draft'] else ''}")
    for post in published:
        source = post["source"].read_text(encoding="utf-8").replace("\r\n", "\n")
        write(BLOG_DIR / f"{post['slug']}.md", re.sub(r"^(!\[[^\]]*\]\()(?![a-z]+:|/)", r"\1../", source, flags=re.M))
    listed = [p for p in posts if p["listed"]]
    write(ROOT / "blog.html", render_blog_index(cfg, listed))
    write(ROOT / "index.html", render_home(cfg, listed))
    write(ROOT / "posts.json", render_posts_json(cfg, published))
    write(ROOT / "llms.txt", render_llms(cfg, published))
    write(ROOT / "feed.xml", render_feed(cfg, published))
    for p in skipped:
        print(f"skipped draft {p['slug']} (use --drafts to include)")
    print(f"done: {len(posts)} post(s), {len(published)} published")
    return 0


if __name__ == "__main__":
    sys.exit(main())
