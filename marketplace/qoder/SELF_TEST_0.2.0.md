# 企业财税专家 Qoder 技能自测报告

## 1. 基本信息

- 名称：企业财税专家
- 类型：技能（Skill）
- 版本：0.2.0
- 构建命令：`python -B scripts/build_qoder_skill_package.py -o outputs/qoder/business-fin-tax-0.2.0-qoder-revised-20261208.zip`
- 测试日期：2026-12-08
- 测试环境：Windows；Python 3.15.0；本地 Qoder 技能包目录
- 测试包：`outputs/qoder/business-fin-tax-0.2.0-qoder-revised-20261208.zip`
- 当前包校验：55 个文件，120626 字节，SHA256 `0350c9f174a3a2c68fd8573e05e7c24c3f50436043c7de96f1eb93e78ebcf006`。

## 2. 包结构与安全检查

- 结果：通过。
- 检查项：ZIP 根目录存在 `SKILL.md`；`SKILL.md` 含 `name` 与 `description` 前置元数据；相对路径均落在 `references/`、`scripts/`、`assets/` 或许可/依赖说明文件内；无外层重复目录、隐藏文件、`.env`、凭据、生成输出和嵌套 `SKILL.md`。
- 验证命令：`python -B scripts/build_qoder_skill_package.py -o outputs/qoder/business-fin-tax-0.2.0-qoder-revised-20261208.zip`。

## 3. 核心回归测试

- 操作：在仓库根目录执行 `python -B -m unittest discover -s tests -v`。
- 预期：核心计算、导入、勾稽、税费、政策门槛和月结工作流测试全部通过。
- 实际：仓库内 40 项测试通过；将开发测试文件复制到新包解压目录后，同样 40 项通过。测试文件不包含在上传 ZIP 中。

## 4. 技能资源读取与脚本执行

- 操作：从 ZIP 解压到新目录，读取根目录 `SKILL.md` 和 `references/skill-guides/`；执行：
  - `python -B scripts/fin_ratios.py -i assets/samples/fin_data_sample.json --md`
  - `python -B scripts/tax_calc.py -i assets/samples/tax_input_sample.json --mode simulation --md`
  - `python -B scripts/close_workflow.py -i assets/samples/month_close/workflow.json -o outputs/self-test-month-close`
- 预期：资源可读取；脚本返回结构化结果；月结输出状态为 `ready_for_review`，不跳过勾稽或最终复核。
- 实际：三个入口均可执行；月结示例生成资产 213000 元、负债 42000 元、权益 171000 元、净利润 21000 元、经营现金 30000 元，九项比较通过，状态为 `ready_for_review`。

## 5. 边界与失败行为

- 空输入、非法数字、重复记录、期间不符、科目余额不平、政策未核验和缺少复核证据会返回错误、`blocked` 或 `unverified`，不会伪装成通过。
- 旧的异常科目余额表示例仍作为负向用例保留。

## 6. 未测试与限制

- 根据发布者反馈，上一包因环境说明包含站外平台名称被驳回；本次已改为通用 Node.js 环境说明，并扫描全部随包 Markdown 文档。本次修订包尚未重新提交审核，也未完成端内安装验收。
- 未使用原生 Excel 重算；XLSX 和工作簿导出依赖用户环境中的可选组件。
- 不包含在线 MCP、OAuth、API Key 或外部服务，发布时无需填写 MCP 审核测试账号。

## 7. 结论

本地包结构、资源引用和核心脚本自测通过，可提交 Qoder 技能审核；发布者资料、图标/案例图和审核后的端内安装仍需在发布中心完成。

## 8. 本次审核修订

- 将工作流说明中的环境注释改为通用 Node.js 环境说明；README 中同步调整。工作簿导出仍要求预先安装脚本实际引用的可选依赖。
- 打包校验覆盖全部随包 Markdown 文档，并排除 Python 缓存文件；原驳回包保留，上传时请选择本报告中的修订包。
- 已验证含站外平台名称的参考文档及 Python 缓存条目会被打包校验拒绝；税费 review 示例仍返回 exit 2，不放行未核验政策。
