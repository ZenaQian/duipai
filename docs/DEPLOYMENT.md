# 运行排查与可选在线部署

## macOS 运行排查

| 现象 | 处理 |
| --- | --- |
| `python: command not found` | 首次创建环境使用 `python3 -m venv .venv`；然后执行 `source .venv/bin/activate` |
| `HTTP2 framing layer`、克隆超时或连接中断 | 使用 README 的 Code → Download ZIP 方式；或按可选 Git 命令切换 HTTP/1.1 并浅克隆 |
| 找不到 `requirements.txt` 或 `app.py` | 尚未进入项目根目录；在终端输入 `cd `，拖入解压后的文件夹并回车 |
| `No module named streamlit` | 在项目目录激活 `.venv`，执行 `python -m pip install -r requirements.txt` |
| Python 版本过旧或安装依赖失败 | 用 Python 3.12 创建环境；如果旧 `.venv` 已存在，先重命名保留，再用 `python3.12 -m venv .venv` 创建新环境 |
| 浏览器没有自动打开 | 手动访问终端显示的 Local URL，通常为 `http://localhost:8501` |
| 8501 端口被占用 | 执行 `python -m streamlit run app.py --server.port 8502`，打开新显示的地址 |
| 模型 401 / 403 / 404 | 检查 Key、Base URL、模型名、余额和模型权限是否与服务商一致 |
| 无法读取本地书库 | 检查 `sources/The_Pictorial_Key_to_the_Tarot.pdf` 是否下载完整；也可在设置里重新上传 PDF |
| 联网模式无法搜索 | 在“联网搜索服务”填写 Tavily Key；本地书库模式无需此 Key |

克隆失败后不要继续执行进入目录、安装与启动命令。README 的 macOS 命令使用 `&&` 串联，并先检查项目文件，避免在错误目录创建虚拟环境。若之前已在用户主目录误建环境，先用 `deactivate` 退出，再进入正确的项目目录。

## 提交与本地查看

提交仓库链接：<https://github.com/ZenaQian/duipai>。

老师可优先按 README 下载 ZIP 后本地运行；也提供 Git 克隆方式。GitHub 展示代码和文档；交互页面由 Streamlit 启动。本机的 `localhost` 地址只供本机访问。

## 可选：Streamlit Community Cloud

若另需在线交互地址，可在 <https://share.streamlit.io/> 创建应用，选择仓库 `ZenaQian/duipai`、分支 `main`、入口 `app.py` 和 Python 3.12。部署成功并验证后，再把实际生成的地址加入 README。本仓库未提供已验证的在线体验地址。

云端本地文件不保证重启后保留，且当前提示数据库没有多用户隔离。长期多人使用前需要增加账户隔离和持久化存储。
