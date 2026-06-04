# content-matrix-master-workflow

这是一个可安装的 skills bundle，来源于原始 `content-matrix/skills/master-workflow` 的整理版。

它把“业务背景对齐 → 小红书深度调研 → 3 条示范笔记 → 飞书交付”这套工作流打成一个可分享仓库，方便别人直接安装。

## 安装

```bash
npx skills add chenchen1010/content-matrix-master-workflow-skill -g -y
```

如果想先查看仓库里有什么 skill：

```bash
npx skills add chenchen1010/content-matrix-master-workflow-skill -l
```

## 安装后会得到什么

安装后可获得一个 skill：

- `content-matrix-master-workflow`

并可访问随包附带的：
- 子流程参考文档
- 飞书交付脚本
- session 守卫脚本
- payload 合并脚本
- schema 与示例 payload

## 适合谁

适合已经有或准备搭建以下能力的人：
- 小红书搜索 / 样本采集能力
- 飞书文档 / 多维表格交付能力
- 想把“小红书选题调研”变成标准化工作流的人

## 重要说明

这个仓库不包含：
- 任何登录态、cookies、token、密钥
- 机器私有路径
- 小红书 MCP 二进制
- 用户业务数据

也就是说，它是“工作流 bundle”，不是“一键免配置 SaaS”。

## 主要文件

```text
.
├── SKILL.md
├── README.md
├── LICENSE
├── references/
├── scripts/
├── templates/
└── assets/
```

## 验证脚本

如果你想检查 session 守卫逻辑：

```bash
python3 scripts/tests/test_report_session_guard.py
```

## License

MIT
