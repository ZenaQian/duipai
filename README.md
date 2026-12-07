# 🔮 牌外之言 · Beyond the Cards

**从一个困惑开始，读一组牌，聊聊你的经历，留下对你有用的提示。**

[项目代码](https://github.com/ZenaQian/duipai) · [界面预览](docs/home.png) · [Streamlit 部署](https://share.streamlit.io/)

一个结合塔罗解读、具体经历交流与个人提示的 Agent。用户提出问题、确认牌阵并选牌；Agent 依据牌义资料或联网检索结果进行整体解读，再根据用户补充的事实调整理解。

![牌外之言首页](docs/home.png)

## 使用流程

提出问题 → 明确问题 → 确认牌阵 → 随机选牌 → 阅读解读 → 补充经历 → 调整理解 → 选择保存提示。

支持 22 张大阿卡纳及正逆位。用户可补充事实、指出不符合、暂时跳过，或修正 Agent 的理解。

## 运行

使用 Python 3.11 或 3.12，在项目目录执行：

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

在左侧填写模型 API Key、Base URL 和模型名。选择联网搜索时，另填 Tavily API Key。

## 牌义资料

参考 A. E. Waite 的 [The Pictorial Key to the Tarot](https://en.wikisource.org/wiki/The_Pictorial_Key_to_the_Tarot)。书籍 PDF 放在 `sources/` 目录时，程序会自动读取，也可通过页面上传。完整 PDF 正在补入仓库。

## 主要文件

| 文件 | 用途 |
| --- | --- |
| `app.py` | 网页与 Agent 主流程 |
| `book_rag.py` | PDF 解析与牌义检索 |
| `reminders.py` | 个人提示保存与回看 |
| `duipai_assets/` | 牌面、牌义摘要、头像与样式 |
| `requirements.txt` | 运行依赖 |
| `.streamlit/config.toml` | 主题配置 |

## 部署

在 [Streamlit Community Cloud](https://share.streamlit.io/) 选择仓库 `ZenaQian/duipai`、分支 `main`、入口 `app.py`，Python 版本选择 3.12。部署完成后，通过平台生成的地址使用 Agent。GitHub 仓库链接本身不运行 Python。

## 数据

个人提示保存在运行机器的 `data/tarot_reminders.sqlite3`，不随项目分发。当前版本未提供多用户数据隔离。问题、资料片段和提交的经历会发送给所选模型服务商，联网检索词会发送给 Tavily。项目不包含 API Key。
