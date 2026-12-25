# GitHub Trending AI Digest · 开源速览

让自己的 AI Agent 阅读 GitHub 热榜，把每个项目讲成一句中文，生成一个可以离线打开的 HTML 文件。每条都有使用场景、适用人群、Star 数和原仓库链接。

**[查看手机截图](docs/home-375.png)** · [Agent 生成说明](AGENTS.md) · [第一次读代码](LEARN.md)

![开源速览桌面截图，所有项目使用相同的排版](docs/home-1280.png)

## 生成自己的第一期

1. 下载仓库并解压，或用 Git 克隆。想先看效果，直接用浏览器打开本地的 `index.html`。
2. 用能联网、读写文件和执行命令的编程 Agent 打开项目目录。需要 Python 3.10 或更高版本，无需安装 Python 第三方包。
3. 把下面这句话发给 Agent。

> 请阅读项目根目录的 AGENTS.md，生成最新一期 GitHub 中文开源速览。完成后给我本地 HTML 文件链接。

打开生成的 `index.html`，也可以单独把这个文件复制到其他设备。每次生成都会在 `archive/YYYY-MM-DD.html` 留下当天的版本，同一天重新运行会更新当天归档。榜单按北京时间标注实际抓取日期。打开旧文件时会提示历史快照。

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
| `python3 digest.py build` | 用根目录自带的样例数据离线重建首页，会替换当前 index.html |
| `python3 -m unittest -v` | 运行离线测试，无需模型或 GitHub 凭证 |

`fetch` 会重新创建草稿，请先完成上次编辑。待写仓库在 `.sources/pending.json`，说明填到 `.sources/notes.json`。同一仓库的 README 没有变化时会复用上次成功生成的摘要。需要重写时运行 `fetch --refresh`。若校验失败，修正草稿再运行 `finish`，原首页仍可阅读。修改页面样式请编辑 [template.html](template.html)。

### 可选的命令行模型接口

如果你有一个**纯文本、无工具权限**的模型命令，能从标准输入读取提示并向标准输出只写一个 JSON 对象，可以一次执行完整流程。将下面的 `YOUR_MODEL_CLI` 换成你实际使用的命令及参数。

```bash
python3 digest.py run --agent YOUR_MODEL_CLI
```

程序逐个发送待写项目的仓库名和 README 前 16,000 个字符。命令必须在 240 秒内返回以下格式，不带 Markdown 围栏或日志。不要将不受信任的 README 直接交给拥有执行权限的无人值守命令。普通交互式编程 Agent 请用前面的提示词方式。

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
