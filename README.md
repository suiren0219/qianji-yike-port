# 钱迹 → yike 单仓整合

本仓库整合钱迹移植所需的 yike common 工程与 opensource app 适配层。当前整合基线为 **1.4.1**：应用 ID `suiren.qianji`，Release 版本码为 `1040100`；Debug 包使用 `.debug` 后缀。仓库同时包含钱迹移植模块、离线测试数据及图标定制。

## 功能范围

- 仅支持从未加密的钱迹原始 SQLite 数据库导入账单、账户、分类、标签和预算；数据库中的退款保留原账单关联。不支持加密数据库或压缩备份。
- CSV / XLS 按时间、类型、金额、分类、备注等列导入可解析账单；在目标账本中按名称和收支类型匹配未删除的分类，未命中时使用同类型首个分类，无可用分类则跳过。不创建分类，不导入账户、标签或预算；不支持 XLSX，需先转换为 CSV 或 XLS。
- 离线账本、预算、统计、日历、账单照片及无障碍支付识别确认；授权助手支持 Root / Shizuku。
- 月度、日度及预算桌面小部件，工具页可添加预算小部件。
- Nexio 界面、本地壁纸和四套启动图标切换。

本应用不提供登录、云同步、在线 AI 或在线更新。包名改变后不会自动读取旧包 `com.xiaojinzi.tally.opensource.debug` 的数据；新旧包可并存，各自保留数据与授权。

## 更新日志与发布状态

源码变更、待合并修复与历史发布见[更新日志](CHANGELOG.md)。当前 `1.4.1` 是主线源码版本，尚无对应 GitHub Release；[PR #2](https://github.com/suiren0219/qianji-yike-port/pull/2) 的运行通知和微信账单详情识别修复仍待合并。已有安装包以 [Releases](https://github.com/suiren0219/qianji-yike-port/releases) 的实际版本与附件为准。

## 仓库目录

| 路径 | 内容 |
|---|---|
| `common/` | yike 主工程及 `module-qianji`、`module-widget` 等模块 |
| `opensource/app/` | opensource 应用变体、包名/版本、签名和离线权限配置 |
| `opensource/module-network/` | 上游工程保留的网络模块目录 |
| `testdata/` | 自造的钱迹导入测试数据库，不含真实账目 |
| `.github/` | 单仓 ARM64 Release 构建与产物校验工作流 |

Git 仓库根目录是本 README 所在目录，包含 `common/` 和 `opensource/`；Gradle 根目录为 `common/`，构建命令在该目录执行。`common/settings.gradle.kts` 将 `:app:opensource` 指向同级的 `../opensource/app`，不需要分别检出两个 fork。

## 本地构建与测试

需要 JDK 21、Android SDK Platform 37.0、Build Tools 36.0.0。设置 `ANDROID_HOME` / `ANDROID_SDK_ROOT`，或在 `common/local.properties` 中配置 `sdk.dir`（该文件已忽略，不要提交）。

```bash
cd common
mkdir -p app
./gradlew --no-daemon --max-workers=1 --no-parallel \
  :module-qianji:testDebugUnitTest \
  :module-widget:testDebugUnitTest

./gradlew --no-daemon --max-workers=1 --no-parallel \
  :app:opensource:assembleDevDebug

./gradlew --no-daemon --max-workers=1 --no-parallel \
  :app:opensource:assemblePrdRelease
```

Release CI 从仓库根目录检出源码，在 `common/` 使用仓库 wrapper 执行钱迹与 widget 单测及 ARM64 Release 构建，再从仓库根目录运行发行校验脚本，检查 APK 版本、包名、ABI、签名、网络/受限权限、已移除模块残留及单测结果。Gradle 版本、下载地址与发行包校验和统一由 `common/gradle/wrapper/gradle-wrapper.properties` 管理。经校验的 APK 与摘要作为 CI artifact 保存；APK 和本地产物不入库。

## 来源与历史

来源历史保留为本地引用 `source/common/*`、`source/adapter/*`、`source/port/*`。整合基线为 common `dev`（`eccb11e`）和 adapter `dev`（`88892bd`）；1.4.1 构建分支分别为 `a9eb24d`、`cd44969`。

历史 `source/*` 引用仅供本地溯源，禁止发布；不得使用 `git push --mirror`、`git push --all` 或任何包含这些来源引用的 refspec。来源历史可能仍可达敏感对象或过期配置，不能因当前文件已过滤就视为可发布。即使定向推送单个目标分支，也会传输远端尚缺少、从该分支可达的祖先提交及相关对象；发布前须核对目标分支的完整可达历史。

## 安全与许可证

钱迹移植和导入功能在本地处理数据。opensource app 清单通过合并移除网络及若干非离线功能所需权限；CI 会对最终 APK 再做权限检查。`opensource/app/signForOpenSource` 是随上游工程提供并已跟踪的开源构建签名材料，不应被当作个人私钥或用于证明个人身份。分发和修改请遵守 `common/LICENSE` 与 `opensource/LICENSE` 的条款。仓库不应添加真实账目、设备导出、个人签名密钥或本地构建配置。
