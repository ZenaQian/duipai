# 🔮 牌外之言 · Beyond the Cards

**从一个困惑开始，读一组牌，聊聊你的经历，留下对你有用的提示。**

这是一个用 Streamlit 构建的塔罗解读与经历交流 Agent，供「物理智能」课程作业展示。它将抽牌、资料检索和模型解读分开，并让用户补充事实、纠正读法，选择保存适用于下次类似情境的个人提示。

## 老师从这里开始

- **界面预览：** [查看首页](docs/home.png)（不需要 API Key）。
- **完整代码：** [app.py](app.py)，下方提供安装、运行与体验步骤。
- **在线交互版：** 尚未部署。GitHub 是代码仓库，本仓库链接不会自动运行 Python；README 图片是实际程序的界面预览。
- **部署入口：** [Streamlit Community Cloud](https://share.streamlit.io/)，选择仓库 `ZenaQian/duipai`、分支 `main`、入口 `app.py`。详细步骤见 [部署说明](docs/DEPLOYMENT.md)。

![牌外之言首页](docs/home.png)

## 如何运行

需要 Python 3.11 或 3.12。克隆仓库后执行：

```bash
git clone https://github.com/ZenaQian/duipai.git
cd duipai
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Windows 激活虚拟环境的命令为 `.venv\Scripts\activate`。浏览器打开终端显示的 Local URL（通常是 `http://localhost:8501`）。`localhost` 地址仅在运行程序的电脑上可用。

## 快速体验

1. 在左侧「模型设置」填写自己的 API Key、Base URL 和服务商支持的模型名称。支持 OpenAI 兼容的 Chat Completions 接口及 JSON 格式回复。
2. 选择「本地书库」，可直接使用内置牌义摘要，也可以上传有权使用的 PDF。当前 PDF 解析针对可提取文字的文档及已实现的牌名、章节规则，不保证任意图书都能正确建索引；不包含 OCR、通用向量检索或 Embedding 模型。
3. 输入一个问题，例如：“明天要汇报方案，我可以留意哪些准备和沟通上的问题？”
4. 按引导确认简短问题与牌阵，点击牌背完成选牌，生成首次解读。
5. 点击「聊聊你想到的事」，补充一件具体经历。可以使用回忆提示，也可以明确指出“不符合”或“暂时想不到”。
6. 查看事实、读法变化、仍不能判断的部分和可选行动；确认理解后，可编辑并保存个人提示。
7. 在「我的提示」中主动回看；需要时可清空测试记录。

选择「联网搜索」时，另需在「联网搜索服务」填写 **Tavily API Key**。Tavily 负责查找公开网页片段，对话模型负责理解和生成回复；模型与搜索服务的费用分别计算。密钥仅在运行中的输入框填写，不要提交到 GitHub。

## 运作流程

```mermaid
flowchart TD
    A[输入问题] --> B{问题是否清楚}
    B -->|需要补充| C[Agent 中性追问，最多两轮]
    C --> B
    B -->|确认或手动编辑| D[确认问题与牌阵]
    D --> E[程序随机洗牌、决定正逆位，用户选牌]
    E --> F{资料来源}
    F --> G[本地书库或内置摘要]
    F --> H[Tavily 联网搜索]
    G --> I[模型整体解读并展示依据]
    H --> I
    I --> J{用户是否想补充经历}
    J -->|先看到这里| K[结束本轮，可稍后继续]
    J -->|愿意聊| L[补充事实，Agent 中性引导回忆]
    L --> M[重读：事实、变化、未知、可选行动]
    M --> N{用户确认理解}
    N -->|需要纠正| L
    N -->|认可| O[自行编辑并选择是否保存提示]
```

## 实现与文件结构

| 文件 | 作用 |
| --- | --- |
| `app.py` | 页面、提问澄清、随机选牌、模型请求、联网检索、经历对话 |
| `book_rag.py` | PDF 解析、按牌名与正逆位组织资料、牌面说明检索 |
| `reminders.py` | 用户确认后的提示编辑、本地保存与再次讨论 |
| `duipai_assets/` | 22 张大阿卡纳图片、内置牌义、头像与样式 |
| `.streamlit/config.toml` | Streamlit 主题配置 |
| `sources/` | 可选的本地 PDF 目录，书籍由使用者自行提供 |
| `docs/` | 界面预览、部署与提交说明 |
| `tests/` | 不调用真实模型的基础运行检查 |

抽牌使用 `random.sample()` 产生不重复的牌堆，`random.getrandbits(1)` 决定正逆位。这是程序伪随机抽样，抽牌不由语言模型决定；随机性本身不证明预测有效。当前使用 **22 张大阿卡纳**，不是完整 78 张牌。

## 资料、数据与限制

- 内置牌义与牌面说明参考 A. E. Waite 的 [The Pictorial Key to the Tarot](https://en.wikisource.org/wiki/The_Pictorial_Key_to_the_Tarot)。不同资料的象征解释及模型的情境联想不等同于事实判断。
- 本次提交不包含完整图书 PDF、API Key、个人对话、提示数据库、缓存或已移除功能的旧版副本。原有代码历史保留在 Git 提交记录与旧分支中。
- 本地提示保存在 `data/tarot_reminders.sqlite3`，该文件被 Git 忽略。**本版本按个人本地使用设计，数据库没有多用户隔离；不要在公开部署中输入或保存私人经历。**
- 提交问题、资料片段及经历会发送给所配置的模型服务商；联网检索词会发送给 Tavily。
- 目前没有语音输入和六爻模块，也没有后台推送或定时提醒。“我的提示”需要用户主动打开。
- 本项目用于反思与交互探索，没有验证占卜预测准确率，不替代医疗、法律、投资等专业判断。

## 基础检查

```bash
python -m unittest discover -s tests -v
```

基础测试不需要真实 API Key。完整解读效果取决于服务商可用性、模型权限与资料质量。
