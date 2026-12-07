# 在线体验与提交

## GitHub 和运行网址的区别

- 提交代码链接：https://github.com/ZenaQian/duipai
- GitHub README 可展示介绍、图片、流程和代码，不能直接执行 Streamlit。
- 实际交互网址需要托管 Python 服务。GitHub Pages 是静态页面服务，不能直接运行这个 Agent。
- 当前还没有已验证的在线运行地址，不要把本机 `localhost` 地址当作老师可访问的网址。

## Streamlit Community Cloud 部署

1. 打开 https://share.streamlit.io/ ，使用仓库所有者的 GitHub 账户登录。
2. 点击 **Create app**，选择已有 GitHub 项目。
3. 填入 Repository：`ZenaQian/duipai`；Branch：`main`；Main file path：`app.py`。
4. Python 版本选择 **3.12**，点击部署，等待安装依赖并启动。
5. 成功后复制平台实际生成的 `https://….streamlit.app` 地址，打开验证，再添加到仓库 README 顶部。
6. 测试者在网页设置中填写自己的模型 Key；联网模式另填 Tavily Key。不要把任何 Key 写进仓库或公开截图。

本版本的提示数据库是本地共享存储，未提供多用户登录与隔离。课堂公开体验只使用虚构案例，不保存私人内容；若需要长期多人使用，应先增加会话/用户数据隔离。云端本地文件也不保证在重启或重新部署后保留。

## 老师本地查看

老师可以按照 README 下载并运行程序。不填 Key 时可以打开首页、阅读项目介绍和查看牌面；生成解读需要可用的模型 Key。模型授权和余额由所选服务商提供，不随本仓库附赠。

## 本次整理

保留：当前 `app.py`、`book_rag.py`、`reminders.py`、依赖、主题及牌面资源。

未上传：压缩包内 `sources/` 下重复的旧 Python 文件、停用的六爻相关代码、个人提示数据库、`__pycache__`、`.DS_Store`、开发工具目录及完整图书 PDF。同一图片直接复用 GitHub 已有内容对象。
