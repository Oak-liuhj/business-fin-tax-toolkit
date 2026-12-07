# Qoder 技能发布清单

状态：本地 ZIP 已准备；尚未登录 Qoder 发布中心或提交审核。

## 上传对象

- 类型：技能（Skill），不要选择“插件（Plugin）”。
- ZIP：运行 `python -B scripts/build_qoder_skill_package.py` 生成 `outputs/qoder/business-fin-tax-0.2.0.zip`。
- ZIP 根目录：直接包含 `SKILL.md`；同时包含 `references/`、`scripts/`、`assets/`。
- 包内不包含隐藏文件、凭据、`.env`、生成输出或嵌套 `SKILL.md`。
- 包体积应小于 Qoder 发布中心限制（当前官方文档为 20 MB）。

## 发布中心步骤

1. 登录 Qoder 开放平台或客户端的扩展发布入口，完善发布者资料与认证。
2. 进入“我的扩展 → 开始发布”，选择“技能”。
3. 上传 ZIP，确认解析到的名称、版本和资源无误。
4. 填写展示名称、分类、简介、详细说明和更新说明，并上传 `LISTING.md` 中整理的文案。
5. 上传 `SELF_TEST_0.2.0.md` 作为自测报告。
6. 预览并提交审核，在“我的扩展”跟踪状态；审核通过后再验证市场搜索和端内安装。

发布流程中的身份认证、市场分类、图标和截图由发布者按页面要求补充。不要把账号、密码、API Key、Cookie 或真实企业数据写进 ZIP、文案、自测报告或截图。
