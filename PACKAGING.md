# 打包说明 / Packaging — local-llm-helper（一键部署本地大模型）

## 普通用户：直接下载使用（推荐）
1. 打开本仓库右侧 **Releases**，下载对应系统的文件：
   - Windows：`local-llm-helper-windows.exe`，双击运行（命令行工具会打开窗口显示用法；带参数时在终端运行 `local-llm-helper-windows.exe --help`）
   - macOS：`local-llm-helper-macos`，首次打开若提示未验证开发者，右键 → 打开
   - Linux：`local-llm-helper-linux`，先 `chmod +x local-llm-helper-linux` 再运行
2. 无需安装 Python，无需联网（工具本身零依赖、本地运行）。

> 若 Releases 暂无文件，说明维护者还没打 tag 发布；可用下面的源码一键启动，或等自动打包完成。

## 源码一键启动（已装 Python 3.10+）
- Windows：双击 `start-windows.bat`（可把要处理的文件拖到它上面）
- macOS：双击 `start-mac.command`
- Linux：`./start-linux.sh`
- 命令行：`PYTHONPATH=src python -m local_llm_helper --help`

## 维护者：自动打包发布
推一个版本 tag 即自动打包三系统并发布到 Releases：
```bash
git tag v0.1.0 && git push origin v0.1.0
```
GitHub Actions（`.github/workflows/build-release.yml`）会在 Windows/macOS/Linux 上用 PyInstaller 打单文件，
产物 `local-llm-helper-windows.exe` / `local-llm-helper-macos` / `local-llm-helper-linux` 自动上传到该 tag 的 Release。
也可手动触发：仓库 Actions 页 → Build downloadable binaries → Run workflow（只产 artifact，不发 Release）。

## 本地手动打包
```bash
pip install pyinstaller
pyinstaller --onefile --name local-llm-helper --paths src pack_entry.py
# 产物在 dist/ 下
```

## 图形窗口

- 双击 exe（无参数）打开简约风格窗口（白底、浅灰侧边栏、胶囊按钮，与全部应用统一；统一图标见 `assets/icon.svg`，Windows exe 内嵌 `assets/icon.ico`）；Windows 打包带 `--windowed`，无黑框。`--tk` 打开旧 tkinter 窗口，`--self-test` 无界面冒烟（打包流水线发布前自动跑）。
- 带参数运行（如 `local-llm-helper-windows.exe --help`）仍走原命令行，输出显示在控制台。
- 源码：双击 `start-windows.bat` / `start-mac.command` 或 `./start-linux.sh` 打开窗口；加参数则走命令行。

## 代码保护（混淆 / 加密打包 / 签名校验）

发布包（Releases 的 exe 等）不含源码：CI 打包前运行
`python tools/protect_build.py build`，把业务代码去注释/文档字符串、
字节码优化编译、抹除源码路径与行号后逐模块加密（随机 nonce、
encrypt-then-MAC），生成带 HMAC 签名的 `payload.bin` + `manifest.json`，
PyInstaller 以 `--exclude-module` 排除源码包、只把加密载荷打进发布包。
启动时 `protected_loader.py` 先校验签名与每模块哈希，通过才在内存中
解密加载；载荷被篡改会拒绝启动并写日志。本地验证：
`python tools/protect_build.py build && python tools/protect_build.py verify`。

边界（说实话）：这是提高逆向门槛的保护，不是 DRM——密钥随程序分发，
有决心的逆向者仍可提取；源码仓库本身公开（MIT），保护对象是发布包
不被直接解包抄走、以及防篡改冒充。更强一层是操作系统代码签名
（Windows Authenticode / macOS 公证），需要购买开发者证书后在 CI
配置签名密钥启用；未配置前发布包附 `.sha256` 校验文件供核对真伪。
