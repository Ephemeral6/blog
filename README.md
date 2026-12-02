# 潘冠成的个人主页与博客

纯静态站点：手写 HTML 结构 + 一份 CSS + 一小段 JS，外加一个只依赖 Python 标准库的生成脚本 `tools/build.py`。不需要 Ruby、Node、Hugo，也不需要 `pip install`。

视觉方向是「上下文窗口」（见 `DESIGN_RESEARCH.md` 方向 B）：界面和元数据用等宽字体 JetBrains Mono（jsDelivr 上 `@fontsource/jetbrains-mono@5.2.8`，取不到时退回系统等宽字体），中文正文用系统黑体；主色磷光绿，副色琥珀。

GitHub 账号按 `ephemeral6` 配置，站点地址 https://ephemeral6.github.io/blog （`config.json` 的 `site_url`）。站内链接全部是相对路径，挂在 `/blog/` 子路径下也能用。

## 目录

```
personal-blog/
├── config.json                 站点名、网址、GitHub 账号
├── src/home.html               首页正文（whoami、文章、论文），{{latest_posts}} 处自动填入最新文章
├── posts/*.md                  文章源文件（Markdown + 顶部 front matter）
├── tools/build.py              生成脚本
├── assets/style.css            全站样式（含深浅色、移动端）
├── assets/site.js              深浅色切换、阅读进度计数器、目录高亮
├── assets/avatar.jpg           头像
├── index.html                  生成结果：首页
├── blog.html                   生成结果：博客列表
├── blog/*.html                 生成结果：文章页
├── blog/*.md                   生成结果：已发布文章的 Markdown 原文副本
├── llms.txt                    生成结果：给 AI 读者的入口（只含已发布文章）
├── posts.json                  生成结果：已发布文章的元数据
└── .nojekyll                   让 GitHub Pages 原样发布，不跑 Jekyll
```

`index.html`、`blog.html`、`blog/` 都由脚本生成，不要手改；改 `src/home.html`、`posts/*.md`、`config.json` 后重新生成。

## 写文章

在 `posts/` 下新建 `xxx.md`：

```
---
slug: my-post
date: 2026-12-31
draft: true
---
# 文章标题

正文……
```

- 第一行 `# ` 是标题；`## ` 是小节标题，会自动进入文章目录。
- 支持：段落、`##`/`###` 标题、`>` 引用、`-` 无序列表、`1.` 有序列表、`**粗体**`、`` `代码` ``、`[链接](网址)`。段落内的单个换行会保留为换行。遇到不支持的写法脚本会报错退出，而不是静默吞掉。
- 脚注：正文里写 `[^1]`，文末单独一行写 `[^1]: 注释内容`。按首次出现的顺序编号为 [1]、[2]……，汇总在文末。引用了未定义的注号、或定义了没用到的注号，脚本都会报错退出。
- 引用块里，不含中文的行按英文原文排（等宽），含中文的行按译文排；同一个引用块里先写英文原文、再写中文译文，会显示成双语对照。
- 字符数和阅读时长自动计算：字符数是正文渲染后的非空白字符数（不是 token 数），阅读时长按中文每分钟 450 字、英文每分钟 220 词估算。文章页右下角的 `ctx 已读 / 总数 字符` 用的是同一个字符数。
- `draft: true` 是草稿。草稿页面带 draft 标签、提示条和 `noindex`；草稿永远不会进入 `llms.txt`、`posts.json`，也不会复制 `.md` 原文。

## 本地预览

需要 Python 3（本机已有 Python 3.12）。在 `personal-blog` 目录下：

```
python tools/build.py --drafts
python -m http.server 8000
```

浏览器打开 http://127.0.0.1:8000/ 。`--drafts` 表示把草稿也生成出来；不加则跳过草稿，并删除 `blog/` 下旧的草稿页面。

右上角按钮切换深浅色，默认跟随系统。

## 部署到 GitHub Pages

站点已部署在公开仓库 https://github.com/Ephemeral6/blog ，GitHub Pages 从 `main` 分支根目录发布，地址 https://ephemeral6.github.io/blog/ 。

以后每次改动：
1. 运行 `python tools/build.py`（不公开草稿）。
2. 逐个 `git add` 改动的文件，不用 `git add -A`。草稿源文件 `posts/` 和内部笔记 `DESIGN_RESEARCH.md`、`REFERENCE_NOTES.md` 不提交。
3. `git commit` 后 `git push`，等一两分钟生效。

如果 `ephemeral6` 不是你的 GitHub 账号，改 `config.json` 里的 `site_url`、`github_handle`，以及 `src/home.html` 里的 GitHub 链接，然后重新生成。

## 发布前要改的

- `posts/turning-tokens-into-intelligence.md`：front matter 里的 `date: 2026-12-02` 是建站当天的日期，发布时改成真实发布日期，并把 `draft` 改成 `false`。
- 换头像：替换 `assets/avatar.jpg`（正方形）即可。
