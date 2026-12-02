# 潘冠成的个人主页与博客

纯静态站点：手写 HTML 结构 + 一份 CSS + 一小段 JS，外加一个只依赖 Python 标准库的生成脚本 `tools/build.py`。不需要 Ruby、Node、Hugo，也不需要 `pip install`。结构和风格参考了 wenhaochai.com，细节见 `REFERENCE_NOTES.md`。

GitHub 账号按 `ephemeral6` 配置，目标地址 https://ephemeral6.github.io 。

## 目录

```
personal-blog/
├── config.json                 站点名、网址、GitHub 账号
├── src/home.html               首页正文（简介、论文、动态），{{latest_posts}} 处自动填入最新文章
├── posts/*.md                  文章源文件（Markdown + 顶部 front matter）
├── tools/build.py              生成脚本
├── assets/style.css            全站样式（含深浅色、移动端）
├── assets/site.js              深浅色切换按钮
├── index.html                  生成结果：首页
├── blog.html                   生成结果：博客列表
├── blog/*.html                 生成结果：文章页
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
- `draft: true` 是草稿。草稿页面带"草稿"标签、提示条和 `noindex`。

## 本地预览

需要 Python 3（本机已有 Python 3.12）。在 `personal-blog` 目录下：

```
python tools/build.py --drafts
python -m http.server 8000
```

浏览器打开 http://127.0.0.1:8000/ 。`--drafts` 表示把草稿也生成出来；不加则跳过草稿，并删除 `blog/` 下旧的草稿页面。

右上角按钮切换深浅色，默认跟随系统。

## 部署到 GitHub Pages

1. 在 GitHub 上用账号 `ephemeral6` 新建公开仓库，仓库名必须是 `ephemeral6.github.io`（用户主页仓库，站点挂在根路径）。
2. 决定草稿是否公开：
   - 不公开草稿：`python tools/build.py`
   - 连草稿一起公开（带草稿标签、noindex）：`python tools/build.py --drafts`
3. 在 `personal-blog` 目录下初始化并推送（逐个 add，不用 `git add -A`）：

   ```
   git init -b main
   git add .nojekyll config.json README.md REFERENCE_NOTES.md index.html blog.html blog assets src posts tools
   git commit -m "Initial site"
   git remote add origin https://github.com/ephemeral6/ephemeral6.github.io.git
   git push -u origin main
   ```

4. 仓库 Settings → Pages → Build and deployment：Source 选 "Deploy from a branch"，分支选 `main`，目录选 `/ (root)`。
5. 等一两分钟，访问 https://ephemeral6.github.io 。

以后每次改动：重新运行 `python tools/build.py`（或加 `--drafts`），提交生成的文件，再 push。

如果 `ephemeral6` 不是你的 GitHub 账号，改 `config.json` 里的 `site_url`、`github_handle`，以及 `src/home.html` 里的 GitHub 链接，然后重新生成。

## 待填写（TODO）

页面上所有黄色 TODO 标记都是待填项：

- `src/home.html`：头像照片、邮箱、Google Scholar / 其他社交链接、动态（News）条目。
- `tools/build.py` 页脚：邮箱（搜索 `TODO：邮箱`）。
- `tools/build.py` 博客列表页：一句话导语（搜索 `TODO：一句话介绍`）。
- `posts/turning-tokens-into-intelligence.md`：front matter 里的 `date: 2026-12-02` 是建站当天的日期，发布时改成真实发布日期，并把 `draft` 改成 `false`。
