# 统一多Agent协作框架 v2.0

融合**软件开发**与**通用任务**的多Agent协作框架，支持两种工作模式的无缝切换。

---

## 🎯 框架概述

```
┌─────────────────────────────────────────────────────────────────┐
│                      统一多Agent协作框架                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   用户输入                                                        │
│      │                                                           │
│      ▼                                                           │
│   ┌─────────────┐                                                │
│   │  Commander  │◄───────────────────────────┐                   │
│   │  Architect  │                            │                   │
│   └──────┬──────┘                            │                   │
│          │ 任务分配                           │                   │
│     ┌────┴────┐                              │                   │
│     ▼         ▼                              │                   │
│  Research    Developer                      │                   │
│  Mode         Mode                           │                   │
│     │            │                           │                   │
│     ▼            ▼                           │                   │
│  Writer      Tester ─────────────────────────┘                   │
│     │            │                                               │
│     └────┬───────┘                                               │
│          ▼                                                       │
│       最终交付                                                    │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎭 角色系统

### 双模式角色设计

| 角色 | 研究模式 | 开发模式 | 核心能力 |
|------|----------|----------|----------|
| **指挥官/架构师** | 任务拆解、进度监控 | 需求分析、架构设计 | 规划、协调、决策 |
| **研究员/开发工程师** | 信息搜集、数据验证 | 代码实现、单元测试 | 分析、实现、验证 |
| **写手/测试工程师** | 内容整合、润色输出 | 测试用例、质量报告 | 整合、质量把控 |

### 模式切换
- **研究模式** (`mode: research`): 研究报告、文档撰写、信息分析
- **开发模式** (`mode: dev`): 软件开发、代码实现、测试验证

---

## 📁 项目结构

```
unified-agent-framework/
├── 📄 COLLAB.yaml                 # 框架核心配置
├── 📄 STATE.yaml                  # 状态协调文件
├── 📄 HEARTBEAT.md                # 心跳任务配置
├── 📄 README.md                   # 本文件
│
├── 🎭 roles/                      # 角色剧本
│   ├── commander-architect.md     # 指挥官/架构师
│   ├── researcher-developer.md    # 研究员/开发工程师
│   └── writer-tester.md           # 写手/测试工程师
│
├── 📋 shared/                     # 共享工作区
│   ├── STATE.yaml                 # 状态文件
│   ├── tasks/                     # 任务看板
│   ├── messages/                  # 消息总线
│   ├── context/                   # 项目背景
│   └── output/                    # 产出目录
│       ├── draft/                 # 草稿
│       └── final/                 # 最终交付
│
├── 🛠️  scripts/                   # 工具脚本
│   └── state_manager.py           # 状态管理工具
│
├── 📄 templates/                  # 文档模板
│   ├── REQUIREMENTS.md            # 需求文档模板
│   ├── DESIGN.md                  # 设计文档模板
│   ├── API.md                     # API文档模板
│   ├── research_report.md         # 研究报告模板
│   └── final_document.md          # 最终文档模板
│
└── 🚀 start.sh                    # 启动脚本
```

---

## 🚀 快速开始

### 1. 启动框架

```bash
cd unified-agent-framework
./start.sh
```

### 2. 查看状态

```bash
python3 scripts/state_manager.py status
```

### 3. 添加任务

```bash
# 研究模式任务
python3 scripts/state_manager.py task add \
  --id TASK-001 \
  --title "搜集AI发展资料" \
  --desc "搜集2024-2025年AI领域的重要突破" \
  --agent commander

# 开发模式任务
python3 scripts/state_manager.py task add \
  --id DEV-001 \
  --title "实现用户登录API" \
  --desc "基于设计文档实现JWT认证" \
  --agent architect
```

### 4. 更新任务状态

```bash
python3 scripts/state_manager.py task update \
  --id TASK-001 \
  --agent researcher-1 \
  --status in_progress \
  --progress 50
```

### 5. 锁管理

```bash
# 获取锁
python3 scripts/state_manager.py lock acquire --agent developer-1

# 释放锁
python3 scripts/state_manager.py lock release --agent developer-1

# 查看锁状态
python3 scripts/state_manager.py lock status
```

---

## 📡 通信协议

### 消息类型

| 类型 | 用途 | 方向 |
|------|------|------|
| `task_assign` | 任务分配 | 指挥官 → Agent |
| `status_report` | 进度报告 | Agent → 指挥官 |
| `question` | 提问/澄清 | Agent → 指挥官 |
| `handoff` | 工作交接 | 研究员 → 写手 |
| `escalate` | 升级/求助 | Agent → 指挥官 |
| `final_delivery` | 最终交付 | 写手 → 指挥官 |
| `code_review_request` | 代码审查请求 | 开发 → 架构师 |
| `code_review_result` | 审查结果 | 架构师 → 开发 |
| `bug_report` | Bug报告 | 测试 → 开发 |
| `error_notification` | 错误通知 | Agent → 指挥官 |

### 消息格式示例

```yaml
header:
  type: status_report
  from: researcher-1
  to: commander
  timestamp: "2026-03-17T08:00:00+08:00"

body:
  task_id: "TASK-001"
  status: "in_progress"
  progress_pct: 50
  notes: "已完成初步搜索，发现5个相关来源"

metadata:
  mode: "research"
  next_report: "2026-03-17T08:05:00+08:00"
```

---

## 🔒 状态管理

### 乐观锁机制

```yaml
# STATE.yaml
version: 1  # 每次更新 +1

lock:
  holder: "@developer-1"
  expires: "2026-03-17T10:30:00Z"
  acquired_at: "2026-03-17T10:20:00Z"
```

### 锁规则
1. 执行任务前先获取锁
2. 锁10分钟后自动过期
3. 任务完成后立即释放锁
4. Heartbeat自动清理过期锁

### 冲突处理
- 版本号不匹配时自动重试（最多3次）
- 指数退避策略：5s, 15s, 30s

---

## ⚠️ 错误处理

### 错误码体系

| 错误码 | 类型 | 处理策略 |
|--------|------|----------|
| E001 | 网络错误 | 指数退避重试3次 |
| E002 | 权限错误 | 标记blocked，上报 |
| E003 | 冲突错误 | 尝试自动解决 |
| E004 | 超时错误 | 重试1次 |
| E005 | 验证错误 | 直接修改 |
| E006 | 锁冲突 | 等待并重试5次 |

---

## ✅ 质量门禁

### 研究模式
- [ ] 关键信息来源可靠
- [ ] 至少2个独立来源验证
- [ ] 矛盾信息被标记
- [ ] 格式符合规范

### 开发模式
- [ ] 测试覆盖率 ≥ 80%
- [ ] 代码审查通过
- [ ] 所有测试通过
- [ ] 设计文档完整

---

## 💓 心跳机制

### 定时任务

| 频率 | 任务 |
|------|------|
| 每30分钟 | 检查锁状态、阻塞任务、待处理任务 |
| 每日09:00 | 生成晨间简报、规划今日任务 |
| 每日18:00 | 生成日报告、清理过期数据 |
| 每周一09:00 | 生成周报、规划下周 |

### 配置
```yaml
# COLLAB.yaml
heartbeat:
  enabled: true
  interval: "30m"
```

---

## 📊 监控指标

### 通用指标
- 总任务数 / 已完成数 / 阻塞数
- 平均任务完成时间
- 锁等待时间

### 研究模式指标
- 验证来源数
- 发现的矛盾数
- 产出文档数

### 开发模式指标
- 测试覆盖率
- 待修复Bug数
- 代码审查时间

---

## 🔗 与原始框架的关系

```
┌─────────────────────────────────────────────────────────┐
│                  统一多Agent框架 v2.0                     │
├─────────────────────────────────────────────────────────┤
│                                                          │
│   ┌─────────────────┐    ┌─────────────────┐            │
│   │ playbook-agent  │    │ dev-team        │            │
│   │ -framework      │◄──►│ -framework      │            │
│   │ (通用任务)       │    │ (软件开发)       │            │
│   └─────────────────┘    └─────────────────┘            │
│          │                        │                      │
│          └────────┬───────────────┘                      │
│                   ▼                                      │
│           unified-agent-framework                        │
│           - 双模式支持                                    │
│           - 增强状态管理                                  │
│           - 统一通信协议                                  │
│           - 完善错误处理                                  │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## 📚 扩展阅读

- **COLLAB.yaml** - 完整的框架配置说明
- **roles/** - 详细的角色剧本
- **HEARTBEAT.md** - 心跳任务配置指南
- **templates/** - 各种文档模板

---

## 🤝 贡献

欢迎提交Issue和PR来改进这个框架！

---

**框架版本**: 2.0  
**最后更新**: 2026-03-17
