# CET-4 冲刺 · 网页版 + 安卓 APK

四级（CET-4）13 天冲刺学习应用：**625 个高频词卡（间隔复习）、同义替换测验、写作/翻译模板、听力 12 场景、13 天打卡计划**。
同一套内容同时提供**网页版**（GitHub Pages）与**安卓 APK**（离线可用，启动自检更新）。

> **已上线**：<https://wangji330330-ops.github.io/CETS/>
> APK 直链：<https://wangji330330-ops.github.io/CETS/download/cet4.apk>（约 0.2 MB）
> 仓库：<https://github.com/wangji330330-ops/CETS>（Pages 源：main / 根目录）

---

## 0. 在这台机器上怎么推送（重要）

本机系统 DNS **无法解析 github.com**（`Could not resolve host`，8.8.8.8 也超时），但通过阿里 DoH 能拿到真实 IP。
所以仓库里带了一个本地 CONNECT 代理 `scripts/ghproxy.py`，它按主机名做 DoH 解析后直连真实 IP，TLS 仍由 git 自己完成（证书有效，不用关 `sslVerify`）。

```powershell
# 一键：自动起代理 → commit → push
powershell -ExecutionPolicy Bypass -File scripts\push.ps1 -Message "content: 新增 20 词"
```

也可以手动：

```powershell
python scripts\ghproxy.py 8899              # 另开一个窗口常驻
git config http.proxy http://127.0.0.1:8899 # 已经配好，重新克隆时需要再设
git push origin main
```

> 认证用系统凭据管理器里的 GitHub 凭据（账号 `wangji330330-ops`），无需再输 token。

---

## 1. 目录结构

```
CETS/
├─ index.html              网页入口（单页应用）
├─ assets/app.css          样式（浅色/深色、移动端优先）
├─ assets/app.js           全部逻辑：路由、词卡、测验、计划、更新检查
├─ data/content.js         内容包（window.CET4_CONTENT，625 词 + 词组 + 同义词 + 计划 + 模板）
├─ data/content.json       同上，供网页/APP 做"内容热更新"对比
├─ data/version.json       APK 版本清单（versionCode / versionName / apk / sha256 / notes）
├─ download/cet4.apk       签名后的安装包
├─ icon-192.png / icon-512.png / manifest.webmanifest / sw.js   PWA 与图标
├─ android-src/            安卓外壳源码（WebView + 原生桥），不含构建产物
├─ data-src/               人工编写的内容源（话题预测、13 天计划、技巧、模板、词库）
└─ scripts/                构建脚本（内容合并、图标、APK 打包、截图自检）
```

## 2. 部署到 GitHub Pages（已完成，此处留档）

仓库 `wangji330330-ops/CETS` 已推送 main，Pages 已启用（Sources: main / root，`https_enforced: true`）。
换机器或要重建站点时：

```bash
cd CETS
git init -b main            # 若还没初始化
git add -A
git commit -m "feat: CET-4 冲刺 网页版 + APK"
git remote add origin https://github.com/wangji330330-ops/CETS.git
git push -u origin main
```

然后在 GitHub 仓库页：**Settings → Pages → Source: Deploy from a branch → main / (root) → Save**。
1–2 分钟后打开 <https://wangji330330-ops.github.io/CETS/> 即可（首次发布有几分钟延迟）。

> 不想用命令行：把 `CETS-site.zip` 解压后的文件通过 GitHub 网页 "Add file → Upload files" 上传到仓库根目录，同样开启 Pages。

本地预览（不需要服务器）：直接双击 `index.html` 也能用；更接近线上环境可执行：

```bash
python -m http.server 8777
# 打开 http://127.0.0.1:8777/
```

仓库里的 `.nojekyll` 用来跳过 Jekyll 处理，别删。

## 3. 版本与"实时同步"机制

两条独立的更新通道：

| 通道 | 触发 | 行为 |
|---|---|---|
| **内容热更新** | 每次启动静默拉 `data/content.json` | 远端 `v` 大于本地就写入 localStorage，提示后自动刷新，**不用重装 APK** |
| **APK 版本更新** | 启动时拉 `data/version.json`，比对原生 `versionCode` | 有新版弹出更新卡片，点"下载并安装"跳到浏览器下载，覆盖安装后学习记录保留 |

改动内容后要做的只有两步：重新生成 `content.json`（见下）→ push。APK 里的网页资源是内置的，所以**改 UI 才需要重新打包 APK**。

## 4. 改内容 / 出新版本

```bash
# 1) 改 data-src/*.json 或 scripts 里抓取的词表后，重新合并内容
python scripts/build_content.py       # 生成 data/content.js + data/content.json

# 2) 重新打包 APK（版本号必须递增，否则已装用户收不到更新）
python scripts/build_apk.py --code 2 --name 1.0.1 --notes "新增 60 个阅读高频词"

# 3) 推上去
git add -A && git commit -m "content: v1.0.1" && git push
```

构建脚本会自动：`aapt2` 编译资源 → `javac` → `d8` → 打包 `classes.dex` → `zipalign` → `apksigner` 签名，
最后写回 `download/cet4.apk` 与 `data/version.json`（含 sha256，可直接校验下载完整性）。

签名密钥：`build_tools/cet4.keystore`（别名 `cet4`，口令 `cet4sprint`）。
**同一个应用升级必须用同一把钥匙**，请连同这个文件一起备份。

> 构建环境说明：本机工具链放在 `build_tools/`（JDK 17 + build-tools 34 + platform-35，共约 300 MB，可随时删除重下）。
> 这些工具对中文路径会报 `数据无效 / Illegal byte sequence`，所以脚本会先把工具镜像到 `C:\cet4tools` 再调用，构建产物在 `C:\cet4build`。

## 5. 交互设计要点

- **词卡**：点击卡片 3D 翻转；三个按钮"不认识 / 模糊 / 认识"驱动记忆盒（间隔 10 分钟 → 1 → 2 → 4 → 7 → 15 天）；
  右上角可朗读（系统 TTS）与收藏；底部实时显示今日已背、待复习、已掌握。
- **测验**：10 题一组，三种题型（英→中、中→英、同义替换）随机；答错立刻显示正确项与完整释义、例句，并计入错题本。
- **计划**：13 天逐日任务，点开看全部要点，一键打卡；首页只显示"今天该做什么"。
- **技巧**：听力/阅读/翻译/写作/考场/背词六组要点（手风琴），写作三套模板一键切换，翻译词库、听力 12 场景可按场景筛选。
- **数据**：所有进度存 localStorage，换设备不迁移；深色模式跟随手动开关。

## 6. 已知限制

- APK 为**侧载**分发：安装时需在系统里允许"安装未知应用"，首次打开可能被手机管家提示风险（无病毒，可自行用 `apksigner verify` 校验）。
- 未在真机上跑过 UI 自动化（本机无 Android 模拟器）；已验证 APK 结构、签名、`versionCode/versionName`、资源与 `assets/www` 完整性。
- 朗读依赖系统 TTS 语音包；部分机型英文语音包缺失时无声音。
- 内容为备考资料整理（近五年真题高频词 + 常考话题），不等同官方真题；具体考试时间与流程以准考证和考场指令为准。

## 7. 内容来源

词表、词组、同义替换、写作模板、翻译词库、13 天计划均整理自本项目的四级冲刺手册（`../CET4冲刺/cet4.html`，同目录另有 55 页 PDF），
并按考试主题重新分组、补充例句，便于在 App 中做间隔复习与测验。
> �� git push �� schannel: server closed abruptly���� -c http.sslBackend=openssl���ű����Ѿ����ϣ��ֿ� config Ҳ���裩��

