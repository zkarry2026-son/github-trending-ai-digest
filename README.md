# GitHub Trending AI Digest · 开源速览

让自己的 AI Agent 阅读 GitHub 热榜，把每个项目讲成一句中文，生成一个可以离线打开的 HTML 文件。每条都有使用场景、适用人群、Star 数和原仓库链接。

## 直接阅读 · v0.4

[打开开源速览](https://zkarry2026-son.github.io/github-trending-digest-pages/) · [公开网页仓库](https://github.com/zkarry2026-son/github-trending-digest-pages)

无需登录、安装或提供模型额度。每天计划在北京时间 09:00 开始生成标准版，页面底部标明实际抓取时间。没有成功更新时，网站会保留上次发布的内容。

想自己生成不同版本或保留个人历史，可以继续使用独立 Skill。[维护者的每日发布流程](DAILY.md) 在单独目录运行，只发布公开日报。安装 Skill 不会启用发布或定时任务。

## 安装开源速览 Skill · v0.3

需要 Python 3.10+ 和能联网、执行命令、写文件的 Agent。选下面一种方式即可。

**收到 ZIP 的朋友**　把 `github-trending-digest-v0.3.zip` 和这句话一起发给 Codex，无需仓库权限。

> 请把附件里的开源速览 Skill 安装到我的 Codex 技能目录。先检查内容，如果已经安装过，请保留原版并提示我。

也可以手动解压，把含有 `SKILL.md` 的 `github-trending-digest` 文件夹放进 `$CODEX_HOME/skills/`。默认路径是 `~/.codex/skills/github-trending-digest/SKILL.md`。注意别多套一层同名目录。

**有仓库权限的朋友**　把这句话发给 Codex。

> $skill-installer 请从 https://github.com/zkarry2026-son/github-trending-ai-digest/tree/v0.3/skills/github-trending-digest 安装开源速览。

### 安装后怎么用

下一轮对话在想保存日报的工作目录发送下面任意一句。

- `$github-trending-digest 生成快速版中文速览，给我能打开的 HTML。`
- `$github-trending-digest 生成深度版，讲讲这些项目的实现原理和使用门槛。`
- `$github-trending-digest 继续上次没有写完的速览。`
- `$github-trending-digest 打开已保存的历史速览，不抓新数据。`

安装版默认生成 `当前工作目录/github-trending-digest/index.html`。每次在同一工作目录运行，才能接上已有草稿和历史。可以在提示词里明确指定固定的输出文件夹。脚本使用 Python 标准库，中文摘要由你的 Agent 撰写。

### 不安装也能用

如果你的 Agent 能访问这个仓库，可以直接发下面这句话。仓库版默认写入项目根目录。

> 请使用 https://github.com/zkarry2026-son/github-trending-ai-digest ，本地没有就先克隆到新目录。阅读 AGENTS.md，生成快速版中文速览，给我可打开的 HTML。

已有本地副本时，直接在项目里说「按 AGENTS.md 生成开源速览」。中断后说「按 AGENTS.md 继续上次任务」。

| 模式 | 获取范围 | 每个 README 的节选上限 |
| --- | --- | --- |
| 快速 quick | 仅日榜，适合首次试用 | 3,000 字符 |
| 标准 standard（默认） | 日、周、今年新项目 | 6,000 字符 |
| 深度 deep | 三榜，展开可看实现原理和使用门槛 | 12,000 字符 |

[手机截图](docs/home-375.png) · [Agent 说明](AGENTS.md) · [实现讲解](LEARN.md)

![桌面示例](docs/home-1280.png)

## 回看历史

在首页顶部先选「历史日期」，再选当天生成过的版本。快速版只有日榜。日期按北京时间标注，**只显示你实际保存的日子**，不会补出未抓取的日期。第一次只有一个日期是正常的。

- 每次成功生成会更新首页，并在 `archive/` 中保存单期文件。标准版名为 `YYYY-MM-DD.html`，快速、深度版分别加 `-quick`、`-deep`。同日同版本会更新同一份归档。
- 从 v0.2 升级时，在旧项目里运行 `python3 digest.py history`，即可用已有归档重建首页。也可以告诉 Skill 旧项目目录，请它回看历史。保留 `archive/`，后续每次生成都要用它重建日期列表。
- **分享单期**就发送 `archive/` 中的相应文件。**分享全部历史**才发送 `index.html`。首页内嵌所有可读取的归档，断网也能切换，文件会随期数增大。

生成时由你选择的 Agent 处理公开 README，按该工具的模型和额度计费。阅读、搜索、排序和收藏均在本地完成，不调用模型。没有服务器、账号系统或内置定时任务。若希望每日更新，可将上面的提示词交给支持定时运行的 Agent，工作目录指向本项目。

## 页面上有什么

| 范围 | 数据来源 | 读法 |
| --- | --- | --- |
| 今日 | [GitHub Trending 日榜](https://github.com/trending?since=daily) | 默认按原榜顺序，显示当日新增 Star |
| 本周 | [GitHub Trending 周榜](https://github.com/trending?since=weekly) | 显示本周新增 Star |
| 今年新项目 | GitHub 公开仓库搜索 | 从当年 1 月 1 日到抓取日创建、非 Fork、超过 1 万 Star 的仓库，按总 Star 取前 10 |
| 我的收藏 | 浏览器本地存储 | 跨榜去重，只展示本期仍收录的收藏 |

年度列表由本项目整理，创建日期使用 GitHub 返回的 UTC 日期。按「最近创建」只会重排已入选的项目。不同浏览器或本地文件路径之间的收藏可能不互通。AI 摘要供快速了解项目使用，安装前请核对原仓库。

## 运行流程

在项目目录运行下列命令。Windows 可将 `python3` 替换为 `py -3`。

| 命令 | 做什么 |
| --- | --- |
| `python3 digest.py fetch` | 下载榜单与去重后的 README，创建待办清单和摘要草稿 |
| `python3 digest.py finish` | Agent 填完草稿后，检查字段、生成首页和归档 |
| `python3 digest.py history` | 从 archive 离线重建带日期选择器的首页，跳过损坏的归档 |
| `python3 package_skill.py` | 打包可分享的 Skill ZIP，只含指令、界面配置、脚本、模板和 MIT 许可 |
| `python3 digest.py build` | 用根目录自带的样例数据离线重建首页，会替换当前 index.html |
| `python3 -m unittest -v` | 运行离线测试，无需模型或 GitHub 凭证 |

执行 `python3 digest.py` 等价于 fetch。可加 `--mode quick` 或 `--mode deep`。脚本会显示榜单、下载进度、摘要完成数及工作目录。标准版写入 `.sources/`，快速和深度版分别放在其 quick 和 deep 子目录。先看 briefs 里的节选，必要时核对原文。待办见 pending.json，摘要填入 notes.json。均已完成时直接生成网页。

**断点续跑**　执行 `python3 digest.py resume` 会重新检查已落盘的草稿，跳过字段齐全的项目。默认继续最近一次任务，也可显式指定模式。重新运行同模式 fetch 也会续写未完成的这一期，不重抓。下载阶段中断需重试 fetch。确实要重新抓取并重写摘要，使用 `fetch --refresh`，会保留最近一份未完成草稿 previous-draft.json。不要同时运行多份任务。运行 finish 后才会把摘要写入下一期的复用缓存。

### 可选的命令行模型接口

如果你有一个**纯文本、无工具权限**的模型命令，能从标准输入读取提示并向标准输出只写一个 JSON 对象，可以一次执行完整流程。将下面的 `YOUR_MODEL_CLI` 换成你实际使用的命令及参数。

```bash
python3 digest.py run --agent YOUR_MODEL_CLI
```

程序逐个发送待写项目的仓库名和对应模式的节选（空节选回退到原文前 16,000 字符）。深度模式另需 mechanism 和 requirements 字符串。中断后可用相同命令续跑。命令必须在 240 秒内返回以下格式，不带 Markdown 围栏或日志。不要将不受信任的 README 直接交给拥有执行权限的无人值守命令。普通交互式编程 Agent 请用前面的提示词方式。

```json
{
  "headline": "把家庭相册搬回自己的服务器",
  "category": "照片管理",
  "summary": "在自己的服务器上集中保存和浏览手机照片与视频。",
  "example": "让手机自动上传旅行照片，再按日期回看。",
  "audience": "有自建服务器、愿意维护存储和备份的用户。"
}
```

## 常见问题

- **无法下载**　检查 GitHub、api.github.com 和 raw.githubusercontent.com 是否可访问。脚本优先使用 curl，未安装时使用 Python 标准库。GitHub 限流、搜索未完成或页面结构变化都可能导致抓取失败。请稍后重试，不要手动修改数据日期。
- **找不到 README**　请 Agent 核对对应公开仓库。命令行模型模式会暂停，保留已写入的草稿，补全后运行 `finish`。
- **只想看本地结果**　用浏览器打开 HTML 并允许 JavaScript。归档和下载缓存默认不纳入 Git，重新生成不自动发布。

项目代码使用 [MIT License](LICENSE)。第三方仓库、名称和原始文档的权利归各自权利人。
