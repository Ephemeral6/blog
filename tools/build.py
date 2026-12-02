import argparse
import datetime
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "posts"
BLOG_DIR = ROOT / "blog"


def load_config():
    return json.loads((ROOT / "config.json").read_text(encoding="utf-8"))


def parse_post(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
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
    meta["slug"] = meta.get("slug") or path.stem
    meta["date"] = datetime.date.fromisoformat(meta["date"])
    content, toc = markdown_to_html("\n".join(lines))
    meta["content"] = content
    meta["toc"] = toc
    return meta


def inline(text):
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', out)
    return out


def markdown_to_html(src):
    blocks = [b for b in re.split(r"\n\s*\n", src.strip("\n")) if b.strip()]
    parts = []
    toc = []
    for block in blocks:
        lines = block.split("\n")
        first = lines[0]
        if first.startswith("## ") and len(lines) == 1:
            sid = f"s{len(toc) + 1}"
            heading = first[3:].strip()
            toc.append((sid, heading))
            parts.append(f'<h2 id="{sid}">{inline(heading)}</h2>')
        elif first.startswith("### ") and len(lines) == 1:
            parts.append(f"<h3>{inline(first[4:].strip())}</h3>")
        elif all(line.startswith(">") for line in lines):
            inner = "<br>\n".join(inline(line[1:].strip()) for line in lines)
            parts.append(f"<blockquote><p>{inner}</p></blockquote>")
        elif all(re.match(r"[-*] ", line) for line in lines):
            items = "\n".join(f"<li>{inline(line[2:].strip())}</li>" for line in lines)
            parts.append(f"<ul>\n{items}\n</ul>")
        elif all(re.match(r"\d+\. ", line) for line in lines):
            items = "\n".join(f"<li>{inline(line.split('. ', 1)[1].strip())}</li>" for line in lines)
            parts.append(f"<ol>\n{items}\n</ol>")
        elif any(line.startswith(("#", ">", "- ", "* ")) or re.match(r"\d+\. ", line) for line in lines):
            raise SystemExit(f"unsupported markdown block: {first[:40]!r}")
        else:
            inner = "<br>\n".join(inline(line.strip()) for line in lines)
            parts.append(f"<p>{inner}</p>")
    return "\n".join(parts), toc


def zh_date(d):
    return f"{d.year} 年 {d.month} 月 {d.day} 日"


def page(cfg, *, title, body, active, base, description=None, noindex=False, canonical=""):
    full_title = title if title == cfg["site_name"] else f"{title} · {cfg['site_name']}"
    desc = html.escape(description or cfg["description"])
    robots = '\n<meta name="robots" content="noindex">' if noindex else ""
    year = datetime.date.today().year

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
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#17181B" media="(prefers-color-scheme: dark)">
<script>try{{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<link rel="stylesheet" href="{base}assets/style.css">
</head>
<body>
<a class="skip-link" href="#main">跳到正文</a>
<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="{base or './'}">{html.escape(cfg['site_name'])}</a>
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
    <div>
      <div class="foot-brand">{html.escape(cfg['site_name'])} <span lang="en">{html.escape(cfg['site_name_en'])}</span></div>
      <div class="foot-links"><span class="todo">TODO：邮箱</span><a href="https://github.com/{cfg['github_handle']}" target="_blank" rel="noopener">GitHub · {cfg['github_handle']}</a></div>
    </div>
    <div class="foot-meta">© {year} {html.escape(cfg['site_name'])}</div>
  </div>
</footer>
<script src="{base}assets/site.js"></script>
</body>
</html>
"""


def draft_tag(post):
    return '<span class="tag-draft">草稿</span>' if post["draft"] else ""


def render_post(cfg, post):
    toc_items = "\n".join(f'<li><a href="#{sid}">{inline(h)}</a></li>' for sid, h in post["toc"])
    toc = f"""<aside class="ar-toc" aria-label="目录">
  <h3>目录</h3>
  <ol>
{toc_items}
  </ol>
</aside>""" if post["toc"] else ""
    notice = '<p class="draft-notice">这是一篇草稿，内容可能还会修改。</p>' if post["draft"] else ""
    body = f"""<div class="ar-page">
<div class="ar-head" id="main" tabindex="-1">
  <div class="ar-crumb"><b><a href="../blog.html">博客</a></b><span>›</span><span>{inline(post['title'])}</span></div>
  <div class="ar-eyebrow"><time datetime="{post['date'].isoformat()}">{zh_date(post['date'])}</time>{draft_tag(post)}</div>
  <h1>{inline(post['title'])}</h1>
  <div class="ar-authors"><span class="av" aria-hidden="true">潘</span><span>作者 {html.escape(cfg['author'])}</span></div>
  {notice}
</div>
{toc}
<article class="ar-main article">
{post['content']}
</article>
</div>"""
    return page(cfg, title=post["title"], body=body, active="blog", base="../",
                noindex=post["draft"], canonical=f"blog/{post['slug']}.html")


def render_blog_index(cfg, posts):
    if posts:
        rows = "\n".join(f"""      <article class="post-row">
        <div class="post-meta"><time datetime="{p['date'].isoformat()}">{zh_date(p['date'])}</time>{draft_tag(p)}</div>
        <h3 class="post-title"><a href="blog/{p['slug']}.html">{inline(p['title'])}</a></h3>
        <div class="post-links"><a href="blog/{p['slug']}.html">阅读</a></div>
      </article>""" for p in posts)
    else:
        rows = '      <p class="empty">还没有已发布的文章。</p>'
    body = f"""<section class="page-hero">
  <div class="page" id="main" tabindex="-1">
    <h1>博客</h1>
    <p class="lede"><span class="todo">TODO：一句话介绍这个博客写什么。</span></p>
  </div>
</section>
<section class="journal">
  <div class="page">
    <div class="post-list">
{rows}
    </div>
  </div>
</section>"""
    return page(cfg, title="博客", body=body, active="blog", base="", canonical="blog.html")


def render_home(cfg, posts):
    if posts:
        items = "\n".join(
            f'      <li><span class="post-meta">{zh_date(p["date"])}{draft_tag(p)}</span>'
            f'<a class="post-title" href="blog/{p["slug"]}.html">{inline(p["title"])}</a></li>'
            for p in posts[:5])
        latest = f'<ul class="blog-list">\n{items}\n    </ul>'
    else:
        latest = '<p class="empty">还没有已发布的文章。</p>'
    fragment = (ROOT / "src" / "home.html").read_text(encoding="utf-8")
    body = fragment.replace("{{latest_posts}}", latest)
    return page(cfg, title=cfg["site_name"], body=body, active="home", base="", canonical="")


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
    posts.sort(key=lambda p: p["date"], reverse=True)
    if BLOG_DIR.exists():
        for old in BLOG_DIR.glob("*.html"):
            old.unlink()
    for post in posts:
        write(BLOG_DIR / f"{post['slug']}.html", render_post(cfg, post))
    write(ROOT / "blog.html", render_blog_index(cfg, posts))
    write(ROOT / "index.html", render_home(cfg, posts))
    for p in skipped:
        print(f"skipped draft {p['slug']} (use --drafts to include)")
    print(f"done: {len(posts)} post(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
