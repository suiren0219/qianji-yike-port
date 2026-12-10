# 更新日志

本日志分别记录主线源码变化、待合并修复和已发布版本；源码版本号不等于 GitHub Release。

## 主线源码 1.4.1（2026-11-29，尚无对应 GitHub Release）

源码依据：`d23aadeb79355873d1788aabe6707916d87e291a`，应用 ID 为 `suiren.qianji`，Release 版本码 `1040100`，Debug 包名附加 `.debug`。

- 整理 `common/` 与 `opensource/` 单仓构建入口，统一应用版本与包名配置。
- 增加 ARM64 Release 构建工作流和发行产物校验，配置钱迹与 widget 单元测试及 APK 元数据、签名、权限、ABI 检查。
- 整理 Gradle wrapper 配置、忽略规则和 README 构建说明。

本次仅核对已提交源码及配置；存在工作流不表示本轮已经执行构建、通过测试或发布安装包。

## 待合并修复

- [PR #2：修复运行通知和微信账单详情识别](https://github.com/suiren0219/qianji-yike-port/pull/2) 仍开放，尚未合入 `main`。这些修复不属于上方主线源码记录，也未取得本轮运行验收或新版本发布证据。

## 已发布版本

- [v1.0.2](https://github.com/suiren0219/qianji-yike-port/releases/tag/v1.0.2)：2026-11-14 发布的历史版本，具体内容与附件以该发布说明为准。
- [research-4.5.5-20261114](https://github.com/suiren0219/qianji-yike-port/releases/tag/research-4.5.5-20261114)：2026-11-14 的历史研究包，单独保留原发布标识，不作为主线 `1.4.1` 的发布记录。

截至本次核查，未发现对应 `1.4.1` 的 GitHub Release；全部版本见 [Releases](https://github.com/suiren0219/qianji-yike-port/releases)。本次日志修订未重新构建、安装或验证应用行为。
