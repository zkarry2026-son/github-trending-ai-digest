# v0.4 实验课 · 一份日报怎么服务很多人？

试试在手机上打开[公开网址](https://zkarry2026-son.github.io/github-trending-digest-pages/)。手机里没有这个项目的 Python 脚本，也能看到完整日报。原因是生成和阅读发生在不同的时间、不同的机器上。

1. 本地定时任务在早上启动 Codex。Python 抓取当天的榜单，按仓库名去重，比较 README 内容是否发生变化。排名和 Star 每天更新，文档没变时可以复用摘要。
2. Codex 补写待办清单里的项目。首期三榜共 40 条记录，合并后有 39 个项目。其中 35 份说明可以复用，实际只写了 4 份。
3. 打开 [publish.py](publish.py) 看 `issue` 和 `render_site`。前者检查当天任务是否完整，后者把公开历史和当天数据写进网页。临时目录只连接独立的公开仓库，所以私有项目的提交历史不会随网页一起发布。
4. GitHub Pages 把 HTML 提供给读者。每多一个人阅读，会增加一次网页传输，不会触发 Codex。想知道网站是否更新，看页脚的北京时间，比看自己的电脑是否开机更可靠。

[查看每日运行说明](DAILY.md)

---

# v0.3 实验课 · 一个 Skill 怎样把一句话变成网页？

试着说「用 $github-trending-digest 做一份快速版」。这句话里没有网址、命令、文件名。Agent 从哪里知道如何继续？

## 打开安装包看一看

1. 打开 [SKILL.md](skills/github-trending-digest/SKILL.md)。最上面两条横线之间是给程序读取的说明，叫做元数据。看 `name` 就知道用什么名字点名调用。看 `description`，Agent 就能判断「帮我回看昨天的开源热榜」这类请求适不适合用它。
2. 继续往下看，正文是给 Agent 的操作步骤。它把「快速版」对应到 `--mode quick`，告诉 Agent 去哪里读 README、把中文摘要写到哪个文件、哪些情况必须停下来说明原因。写 Skill 的关键是把你每次都要解释的步骤写清楚。
3. [Python 脚本](skills/github-trending-digest/scripts/trending_digest.py) 下载和整理资料。比如程序知道一个仓库有多少 Star，读懂它适合谁则交给用户已有的 Agent。双方通过 `notes.json` 这份草稿交接，脚本能检查有没有漏填，摘要是否符合原文仍要由人或 Agent 核对。
4. 当 Agent 执行 `finish`，脚本把榜单和摘要填进 [网页模板](skills/github-trending-digest/assets/template.html)，生成可以双击打开的 HTML。包里还带有 [界面名称和提示词](skills/github-trending-digest/agents/openai.yaml) 与 MIT 许可。

所以别人拿到 ZIP 后，可以直接用自己的 Agent 工作。包里没有模型、账号、私钥或你的历史日报。根目录的 [digest.py](digest.py) 仍然保留，负责从旧命令进入同一套程序。以后改一次生成逻辑，两种用法都会生效。

## 历史日期选择器从哪里拿数据？

假设周一生成快速版，周三生成标准版和深度版。硬盘上就有三份归档。周二没运行过，日期下拉框里就只有周一和周三。选周三后，旁边可以在标准版和深度版之间切换。

- **生成时**，Python 的 `history()` 遍历归档，`read_archive()` 只读取每期的榜单数据并校验。每份归档只存一期，首页则把所有有效期数装在一起。
- **阅读时**，浏览器里的 `selectDate()` 找出当天有哪些版本，`selectEdition()` 取出所选榜单，最后用 `render()` 重新显示项目。选中快速版时，网页会收起没有数据的周榜和年度按钮。

做个小实验。断开网络，打开生成过多期的首页，切换日期，再打开 `archive/` 中的一份单期文件。比较两个下拉框里的日期数量。这样就能看出为什么只发送首页也能把历史带给朋友，以及为什么分享单期要选归档文件。

---

# v0.2 实验课 · 写到第五条时中断了怎么办？

日榜有 14 个项目，Agent 写完 5 个，电脑突然关机。重新启动后，程序怎么知道还剩 9 个？

## 从进度提示读懂程序

在 [trending_digest.py](skills/github-trending-digest/scripts/trending_digest.py) 中依次搜索下面的函数名。

1. **main** 读取选项。快速模式只取日榜，标准和深度模式取三榜。每个模式使用独立目录，所以你可以先做完快速版，再回到深度版继续。
2. **fetch** 获取榜单，再让最多 4 个下载任务并行工作。用 as_completed 接收最先完成的任务，每返回一个就更新进度。这里的完成数表示已经尝试下载，缺失原文会另行提示。
3. **brief** 在本机先清理图片、徽章、代码块等内容，再给简介、功能、示例和安装条件分配篇幅。如果只取文件开头，排在末尾的系统要求很可能被遗漏。节选有取舍，必要时 Agent 要回看原文。
4. **prepare** 把没有变动的已完成摘要从缓存取回。新任务会有一个 active.json 标记。Agent 往 notes.json 写入草稿，命令行模型每写完一条就保存一次，交互式助手要主动分批保存。
5. **resume** 重新检查每条摘要的必填字段。5 条齐全，14 减 5 就是待写的 9 条。即使 pending.json 来不及更新，也能从草稿恢复。这个方法叫断点续跑，只能恢复已经写进文件的内容。抓取阶段中断需要重新抓取。
6. **build** 先校验、再生成文件。write 会先写临时文件，写完才替换目标，这叫原子替换。它保护单个文件，避免读到半个网页。成功后清除任务标记，下一次启动才会抓新榜单。

## 前端怎样知道现在是哪种模式？

在 [template.html](skills/github-trending-digest/assets/template.html) 里搜索 button.hidden。快速版没有周榜和年度数据，浏览器会隐藏相应按钮。深度版的项目多出 mechanism 和 requirements 两个字段，展开时显示「实现原理」和「使用门槛」。三个模式共用一套排版。

## 自己动手验证

在项目目录运行 `python3 -m unittest -v`，不联网也能看到结果。打开 [test_digest.py](test_digest.py) 搜索 test_resume_skips_complete_notes。它造了两个项目，写好一个，再禁止程序联网。此时如果程序还要重新下载，测试就会失败。把这次踩过的坑写成自动测试，以后改代码时就能及时发现同一个问题，这叫回归测试。

---

# 点一下「本周」，谁在干活？

先打开 index.html，搜索 `reverse-api-engineer`，从「今日」切到「本周」。在 2026 年 12 月 26 日这期，排名从第 6 变成第 3，新增 Star 从 1,522 变成 3,416。中文简介保持不变。两榜独立抓取，总 Star 数有时会略有差异。

## 浏览器里的工作叫前端

用编辑器打开 [template.html](skills/github-trending-digest/assets/template.html)，依次搜索下面三处。

| 搜索内容 | 你会看到什么 | 概念 |
| --- | --- | --- |
| data-view="weekly" | 一个写着「本周」的按钮 | HTML 定义页面内容和结构 |
| aria-pressed=true | 选中项变成朱红色，底下出现横线 | CSS 控制外观和排版 |
| changeView(button.dataset.view) | 点击后记住选中的榜单，再调用 render() | JavaScript 响应操作并更新页面 |

这里的 view 是个变量，可以理解成记录当前选择的位置。点「本周」后，它的值是 weekly。render() 是一个函数，也就是一组能重复执行的步骤。它用 current[view] 找到周榜，按搜索词过滤，再把结果排进页面。切换榜单时没有向 GitHub 发送请求。

## 这次点击经过了哪些代码？

打开 [template.html](skills/github-trending-digest/assets/template.html)，可以按下面的顺序搜索函数名。函数就是一组取了名字、能反复调用的操作。

1. HTML 里的 `<button data-view="weekly">本周</button>` 给人看「本周」，给程序读 `weekly`。
2. `button.onclick` 是点击时要执行的操作。这里它调用 `changeView("weekly")`，记住当前榜单并更新按钮的选中状态。
3. `render()` 读取搜索框、排序方式，再调用 `findProjects()` 取得当前应该展示的项目。它也会把日期、项目数和来源一起更新。
4. `projectHTML()` 负责把一个项目的标题、摘要、Star 等填进一段 HTML。程序用 `map` 对每个项目做一遍，再用 `join` 把这些片段连起来，放进 `<div id="list">`。这一步叫渲染。

## 为什么首页像一本杂志？

在电脑上清空搜索、切回原榜顺序，再慢慢缩窄窗口。下方的三栏会变两栏，最后变一栏。浏览器根据窗口宽度自动选用不同的 CSS 规则，叫作响应式布局。

- **颜色与字体**。模板开头的 `:root` 集中定义纸色 `--paper`、墨色 `--ink`、朱红色 `--accent`。标题优先使用宋体，正文优先使用黑体，具体字体取决于设备。
- **网格**。`#list` 的 `grid-template-columns: repeat(3, minmax(0, 1fr))` 把可用宽度平分成三栏。第一名和其他名次共用同一个 article 模板，排名只决定数字和默认顺序。
- **图标**。页头标志和收藏图标都由 SVG 路径绘制，不需要联网下载图片。
- **展开详情**。`<details>` 和 `<summary>` 是浏览器自带的折叠组件。点击标题就能展开，CSS 只负责让箭头旋转。

## 数据什么时候来的？

在你打开网页之前，[trending_digest.py](skills/github-trending-digest/scripts/trending_digest.py) 可以完成下面的工作。

1. fetch 通过网络获取日榜和周榜的 HTML，再从网页里提取仓库名和数字。年度搜索用的是 GitHub 的 API。API 是程序之间约定的沟通方式，这里程序提交日期和排序条件，GitHub 返回一份结构化结果。
2. finish 从 .sources/ 读取本次抓取的榜单和 Agent 填好的中文说明，生成 index.html 和当天归档。
3. 如果只想重建随仓库提供的离线样例，build 读取 [ranking.json](ranking.json) 中各榜的数字，用仓库名找到 [notes.json](notes.json) 中的中文说明，合并后填进模板，生成 index.html。JSON 是一种用字段名和值组织数据的文本格式，可以直接打开阅读。

在 fetch 和 finish 之间还有一步，由 AI 读 README，整理中文说明。当前由 Codex 按需完成。网页里的搜索、排序和切换都不会调用模型。

## 后端在哪里？

假设以后你在手机上收藏项目，希望电脑上也能看见。手机需要把收藏请求发给一个在线程序，由它确认你的身份、保存记录，再在电脑请求时返回。这段运行在服务器上的逻辑叫后端。保存用户和收藏记录的地方可以是数据库。

现在的收藏用浏览器自带的 localStorage 保存，因此只能在当前浏览器环境读取。当前项目有离线数据处理脚本，还没有持续运行、接收用户请求的后端服务。预先生成的静态网页也可以有交互。

## 做一个小实验

在模板里找到 `oldDay ? '当周' : '本周'`，把两个文字都改成「周榜」，保留 weekly。然后在项目目录运行以下命令，重建样例首页。

```bash
python3 digest.py build
```

刷新网页。按钮文字变了，周榜数据保持不变。若只改 index.html，下次生成时改动就会被覆盖。这就是模板与生成文件的区别。也可以让 Codex 带你做这一步，先看改动，再运行和验证。
