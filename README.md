# 🔮 牌外之言 · Beyond the Cards

**从一个困惑开始，读一组牌，聊聊你的经历，留下对你有用的提示。**

作者：钱泽楠 · 中央美术学院设计学院 · LLM Agent 课程作业

牌外之言是一个结合塔罗资料检索、对话与回看的 Agent 原型。它关注的是：当一句解读让人觉得“说中了”，能否进一步说清楚它对应哪件具体的事，并根据真实经历调整理解？

用户提出问题、确认三张牌的牌阵并选牌；系统结合资料生成解读，再通过交流经历重新理解牌面，最后由用户选择是否保存一句提示。

## 项目逻辑与体验流程

![牌外之言：用户需求、研究问题与体验流程](docs/project-flow.svg)

[查看完整流程图](docs/project-flow.svg)

## 1. 功能与指南索引

| 功能 | 实现文件 | 作用 | 使用指南 |
| --- | --- | --- | --- |
| 问题澄清与牌阵确认 | `app.py` | 将困惑整理为具体问题，确认“时间线”或“处境”牌阵 | [使用与演示](guides/usage.md) |
| 随机选牌与整体解读 | `app.py`、`duipai_assets/` | 22 张大阿卡纳、正逆位、三张牌整体解读 | [使用与演示](guides/usage.md) |
| 本地书库检索 | `book_rag.py`、`sources/` | 解析 PDF，按牌名及正逆位检索牌义和象征，并展示出处 | [Agent 实现](guides/agent.md) |
| 联网资料解读 | `app.py` | 通过 Tavily 检索资料，结合问题生成附来源的解读 | [使用与演示](guides/usage.md) |
| 经历交流与重新理解 | `app.py` | 根据用户补充的事实回看解读，比较理解的变化 | [Agent 实现](guides/agent.md) |
| 提示保存与回看 | `reminders.py` | 用户确认后保存到本地 SQLite，之后继续回看 | [使用与演示](guides/usage.md) |

所有功能共用一套依赖，入口为 **`app.py`**。

## 2. 快速开始

建议使用 **Python 3.12**。先在终端确认版本：

```bash
python3 --version
```

### macOS / MacBook：首次运行（推荐下载 ZIP）

1. 点击仓库上方绿色 **Code → Download ZIP**，下载完成后双击解压。也可点击 [下载项目 ZIP](https://github.com/ZenaQian/duipai/archive/refs/heads/main.zip)。此方式不需要 Git，不下载提交历史。
2. 打开“终端”，输入 `cd `（后面保留一个空格），把解压后的 **`duipai-main` 文件夹**拖进终端，然后按回车。以实际解压后的文件夹名为准。
3. 确认进入项目后，复制下面整段执行。命令之间的 `&&` 表示上一步成功后才继续；如果报错，先处理该错误。

```bash
test -f app.py && test -f requirements.txt &&
python3 -m venv .venv &&
source .venv/bin/activate &&
python -m pip install -r requirements.txt &&
python -m streamlit run app.py
```

如果执行后立即返回提示符、没有其他输出，请运行 `pwd` 和 `ls`，确认当前目录能看到 `app.py` 与 `requirements.txt`，再继续。不要在用户主目录直接创建环境或运行程序。

启动后在浏览器打开终端显示的 Local URL，通常为 <http://localhost:8501>。运行期间保持终端打开；按 `Control + C` 停止。

### macOS：可选使用 Git 下载

下面命令使用 HTTP/1.1，并且只下载最新版本。遇到 `HTTP2 framing layer`、超时或连接中断时，可直接改用上面的 ZIP 方式。两种方式任选一种。

```bash
git -c http.version=HTTP/1.1 clone --depth 1 https://github.com/ZenaQian/duipai.git &&
cd duipai &&
test -f app.py && test -f requirements.txt &&
python3 -m venv .venv &&
source .venv/bin/activate &&
python -m pip install -r requirements.txt &&
python -m streamlit run app.py
```

如提示 `duipai` 目录已存在，请先检查该目录里的内容，或使用 ZIP 下载到其他位置。

### macOS：之后再次启动

先进入原来的项目文件夹，再执行：

```bash
test -f app.py && test -f .venv/bin/activate &&
source .venv/bin/activate &&
python -m streamlit run app.py
```

安装依赖和运行程序会使用同一个虚拟环境，无需每次重新创建。首次安装依赖仍需连接 Python 软件包下载服务，生成解读还需可用的模型 API；下载 ZIP 只能绕开 Git 克隆连接问题。

### Windows（PowerShell）

下载 ZIP 并解压，进入项目文件夹后执行：

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

详细排查见 [运行与部署](docs/DEPLOYMENT.md)。

## 3. 配置与体验

1. 打开网页左侧 **设置 → 模型设置**，填写自己的 **API Key、Base URL、模型名**。使用 OpenAI 兼容的 Chat Completions 接口；Base URL 和模型名须与提供 Key 的服务商一致。默认值只是界面预填值。
2. 选择 **本地书库**：程序自动读取随仓库提供的 Waite 牌义书 PDF；也可在 **牌义书库** 上传其他可提取文字的 PDF。生成解读仍需模型 API。
3. 选择 **联网搜索**：另在 **联网搜索服务** 中填写 Tavily API Key。仅用本地书库时不需要 Tavily。
4. 输入具体问题，按页面步骤确认牌阵、选牌、读牌、交流经历，最后选择是否保存提示。

完整示例见 [使用与演示](guides/usage.md)。不填 Key 也能打开首页、查看已有提示；生成解读和后续交流需要有效的模型配置。

## 4. Agent 的实现逻辑

问题输入 → 模型澄清 → 用户确认 → Python 随机抽牌 → 本地资料检索或联网搜索 → 模型整合解读 → 用户补充经历 → 模型重新理解 → 用户确认保存 → 之后回看。

程序负责阶段切换、随机抽牌、检索、引用校验和数据保存；模型负责问题整理、结合资料解读与对话。当前采用由应用编排的任务流程，本地检索依据牌名、正逆位及章节匹配，不使用向量数据库，也没有本地 MCP 服务依赖。详见 [Agent 实现](guides/agent.md)。

## 5. 文件说明

| 路径 | 用途 |
| --- | --- |
| `app.py` | Streamlit 页面、提示词与 Agent 主流程 |
| `book_rag.py` | PDF 解析、切块、牌义和象征检索 |
| `reminders.py` | 提示的编辑、保存与回看 |
| `duipai_assets/` | 22 张牌面、内置牌义摘要、头像与样式 |
| `sources/` | 随项目提供的牌义书 PDF 与资料说明 |
| `guides/` | 使用指南与实现说明 |
| `docs/DEPLOYMENT.md` | 运行排查与可选在线部署 |
| `requirements.txt` | Python 依赖 |
| `.streamlit/config.toml` | 页面主题配置 |

## 6. 资料与数据说明

- 牌义参考：A. E. Waite，*The Pictorial Key to the Tarot*（1910）。[本地 PDF](sources/The_Pictorial_Key_to_the_Tarot.pdf) · [Wikisource 原文](https://en.wikisource.org/wiki/The_Pictorial_Key_to_the_Tarot)。
- 牌面素材：Roses & Lilies 大阿卡纳 22 张，沿用课程原型中的资源。
- 课程示例参考：[PearlLHF/LLMtools](https://github.com/PearlLHF/LLMtools)。
- API Key 在网页运行时输入，不随项目分发。问题、相关资料和提交的经历会发送给所选模型服务商；联网检索词会发送给 Tavily。
- 提示保存在运行机器的 `data/tarot_reminders.sqlite3`，首次保存时自动创建。仓库不包含个人记录。当前版本没有多用户数据隔离。
- 牌面用于联想与反思，不作为未来事实或重大决定的依据。
