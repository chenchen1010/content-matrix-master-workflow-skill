---
name: content-matrix-master-workflow
description: 小红书选题调研总编排 bundle。先收集业务信息和 3 个关键词，再完成深度调研、生成 3 条示范笔记，并交付到飞书云文档。
version: 1.0.0
author: chenchen1010
license: MIT
metadata:
  hermes:
    tags: [xiaohongshu, topic-research, content-strategy, feishu, workflow]
---

# Content Matrix Master Workflow Bundle

这是从原始 `master-workflow` 整理出的可分享 bundle 版 skill。

目标不是只给一份 `SKILL.md`，而是把这套工作流需要的核心说明、脚本、示例 payload 一起打包，方便别人直接安装后使用。

## 这版 bundle 包含什么

1. 主编排 skill：当前文件 `SKILL.md`
2. 子流程参考文档：
   - `references/topic-scout.md`
   - `references/content-generator.md`
   - `references/platform-login.md`
   - `references/feishu-drive.md`
   - `references/knowledge-base.md`
   - `references/first-run.md`
3. 辅助资料：
   - `references/xiaohongshu-search-readme.md`
   - `references/vault-structure.md`
   - `references/marketing-psychology-foundation.md`
4. 可执行脚本：
   - `scripts/report_session_guard.py`
   - `scripts/compose_xiaohongshu_payload.py`
   - `scripts/deliver_xiaohongshu_report.py`
   - `scripts/tests/test_report_session_guard.py`
5. 示例数据：
   - `templates/sample_xiaohongshu_report_payload.json`
   - `assets/xiaohongshu-report-payload.schema.json`

## 使用边界

这个 bundle 解决的是“选题调研工作流的安装与复用”。

它不内置以下运行时依赖：
- 小红书登录态 / cookies
- 小红书 MCP 二进制
- Apify token
- 飞书 lark-cli 登录态
- 你的业务素材和客户数据

也就是说：
- 这套 skill 可以安装
- 流程说明、脚本和 schema 都在
- 但真正跑起来前，使用者仍需准备自己的搜索能力和飞书权限

## 外部前置条件

### 1. 小红书搜索能力

推荐任选一种：
- 自己的 XiaoHongShu MCP / 浏览器搜索链路
- Apify 小红书搜索能力
- 手动/浏览器辅助采样

搜索链路的职责是给出：
- 标题
- 作者
- 类型（图文/视频）
- 点赞/收藏/评论/分享等互动信号
- 能支持关键词扩展与样本归纳

### 2. 飞书交付能力

如果你要跑飞书交付，需准备：
- `lark-cli`
- 飞书用户授权
- 文档/多维表格创建权限
- 公开分享权限（anyone_readable）

## 推荐使用顺序

### Step 0：先加载参考文件

在真正执行前，建议补充读取：
- `references/topic-scout.md`
- `references/content-generator.md`
- `references/feishu-drive.md`
- `references/platform-login.md`

如果要做首次引导，再读取：
- `references/first-run.md`

如果要做说服结构和内容生成，再读取：
- `references/knowledge-base.md`
- `references/marketing-psychology-foundation.md`

## 主工作流

### Step 1：对齐业务背景

先确认：
- 用户做什么业务
- 在哪个城市 / 区域
- 目标客户是谁
- 用户在市场中的身份（官方 / 商业机构 / 个人 / 聚合平台 / 内容号）
- 3 个种子关键词

如果缺少关键词或业务身份，先补齐再进入调研。

### Step 2：初始化 session 预算守卫

默认硬限制：
- 单个 session 最多 5 次 Apify 调用
- 单个 session 最多 1 次报告交付

初始化：

```bash
CM_REPORT_SESSION_KEY="xhs-$(date +%Y%m%d-%H%M%S)"
python3 scripts/report_session_guard.py init   --session-key "$CM_REPORT_SESSION_KEY"   --max-apify-calls 5   --max-deliveries 1
```

每次搜索前先记账：

```bash
python3 scripts/report_session_guard.py apify   --session-key "$CM_REPORT_SESSION_KEY"   --metadata '{"query":"你的关键词"}'
```

### Step 3：运行深度调研

目标不是简单“列爆款”，而是输出：
- 行业现状
- 玩家格局
- 有效打法
- 用户需求 / 搜索意图
- 选题机会

重点看：
- 广告笔记
- 蓝 V / 官方号
- 素人种草号
- KOC / 合作号
- 矩阵号

判断维度：
- 点赞
- 评论
- 活跃度
- 是否持续重复使用同类结构
- 是否形成多账号协同

### Step 4：生成 3 条示范笔记

调研后，基于结论生成 3 条可直接测试的小红书内容。

要求：
- 平台固定：小红书
- 数量固定：3 条
- 覆盖不同用户阶段或不同打法
- 用于第一轮验证，不是最终完稿库

建议至少覆盖：
- 1 条研究 / 建立信任
- 1 条对比 / 选择
- 1 条避坑 / 打消顾虑

### Step 5：合并 payload

如果 research JSON 和 notes JSON 分开生成：

```bash
python3 scripts/compose_xiaohongshu_payload.py   --base templates/sample_xiaohongshu_report_payload.json   --research /path/to/research.json   --notes /path/to/demo_notes.json   --output /path/to/final_payload.json
```

如需校验字段结构，可参考：
- `assets/xiaohongshu-report-payload.schema.json`

### Step 6：交付到飞书

```bash
python3 scripts/deliver_xiaohongshu_report.py /path/to/final_payload.json --notify --session-key "$CM_REPORT_SESSION_KEY"
```

脚本会：
- 创建选题库多维表格
- 写入 topic rows
- 创建飞书云文档
- 写入调研报告与 3 条示范笔记
- 默认尝试把文档和表格都设为 `anyone_readable`
- 如果同一 session 已交付过 1 次，会直接拒绝第二次交付

## 输出口径

对用户最终的表达建议保持这样：

```text
我已经把这版小红书调研整理成飞书文档了。

里面不是单纯的爆款汇总，而是：
- 这个行业在小红书上的现状
- 同行和不同玩家正在用哪些有效打法
- 用户分别在关注什么、担心什么
- 哪些选题值得优先做
- 以及 3 条可以直接开始测试的小红书笔记

你先拿这版去发，拿到反馈后，我们再继续迭代下一版。
```

## 成功标准

达到以下几点即可视为完成：
- 用户清楚知道什么打法有效
- 用户拿到一份可执行选题库
- 用户拿到 3 条可直接测试的示范笔记
- 结果集中在一份飞书文档里，便于继续协作
