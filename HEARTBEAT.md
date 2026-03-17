# HEARTBEAT.md - 统一多Agent框架心跳任务

## 心跳配置
- **触发频率**: 每30分钟
- **配置文件**: `COLLAB.yaml`
- **状态文件**: `shared/STATE.yaml`

---

## 定时任务清单

### 每次心跳 (每30分钟)

- [ ] **检查 STATE.yaml 锁状态**
  - 如果锁已过期（>10分钟），自动释放
  - 如果自己持有锁，检查是否需要续锁
  - 清理僵尸锁

- [ ] **检查阻塞任务**
  - 查看 blocked 列表
  - 检查阻塞原因是否已解除
  - 尝试自动解决（依赖满足/资源释放）

- [ ] **检查待处理任务**
  - 查看 next_actions
  - 检查依赖是否已满足
  - 自动执行可并行任务

- [ ] **同步状态**
  - 读取 STATE.yaml 最新状态
  - 检查版本号是否有冲突
  - 更新本地缓存

### 每日 09:00 (晨间简报)

- [ ] **生成晨间简报**
  - 统计昨日完成的任务
  - 更新 metrics
  - 识别阻塞项
  - 输出到 `logs/morning-brief-{date}.md`

- [ ] **今日任务规划**
  - 从 backlog 拉取高优先级任务
  - 检查今日 deadline 的任务
  - 更新 next_actions

- [ ] **健康检查**
  - 检查所有Agent心跳
  - 标记失联Agent的任务

### 每日 18:00 (晚间报告)

- [ ] **更新今日进展**
  - 记录完成的任务到 today_progress
  - 统计今日 metrics

- [ ] **生成日报告**
  - 测试通过率
  - 任务完成率
  - 阻塞项统计
  - 输出到 `logs/daily-report-{date}.md`

- [ ] **清理过期数据**
  - 释放超过1小时的锁
  - 归档7天前的日志
  - 清理临时文件

### 每周一 09:00 (周会)

- [ ] **生成周报**
  - 本周任务完成情况
  - 质量指标趋势
  - 阻塞项分析
  - 输出到 `logs/weekly-report-{date}.md`

- [ ] **规划下周**
  - 从 backlog 规划下周任务
  - 评估资源分配
  - 更新 GOALS.md 进度

---

## 自动任务执行规则

### 锁管理
```yaml
# 获取锁
lock:
  holder: "@dev"
  expires: "2026-03-17T10:30:00Z"  # 10分钟后过期
  
# 释放锁
lock:
  holder: null
  expires: null
```

### 锁获取规则
1. 执行任务前先检查 lock
2. 如果 lock.holder 不是自己，等待或跳过
3. 获取锁时设置 10 分钟过期
4. 任务完成后立即释放锁
5. Heartbeat 时清理过期锁（>10分钟）

### 错误重试
```yaml
errors:
  retry_count: 0
  max_retries: 3
  failed_tasks:
    - task_id: "TASK-001"
      error: "执行失败原因"
      last_attempt: "2026-03-17T10:00:00Z"
      next_retry: "2026-03-17T10:05:00Z"
```

### 任务状态流转
```
研究模式:
  pending → assigned → researching/writing → completed → delivered
                  ↓
              blocked
                  ↓
              ready (阻塞解除)

开发模式:
  pending → assigned → in_progress → review → done
                  ↓
              blocked
                  ↓
              ready
```

---

## 触发方式

### 手动触发
```
@all 触发心跳检查
```

### 自动触发
OpenClaw 配置：
```yaml
agents:
  defaults:
    heartbeat:
      every: "30m"
```

---

## 监控指标

### 健康指标
- 锁等待时间 < 5分钟
- 阻塞任务数 < 3个
- 心跳响应时间 < 30秒

### 预警阈值
| 指标 | 警告 | 严重 |
|------|------|------|
| 阻塞任务数 | ≥3 | ≥5 |
| 锁等待时间 | ≥5min | ≥15min |
| 错误重试次数 | ≥2 | ≥3 |
| 任务逾期率 | ≥20% | ≥50% |

---

## 故障处理

### 锁无法释放
1. 检查持有锁的Agent是否存活
2. 如Agent失联，强制释放锁
3. 记录到日志

### 状态文件损坏
1. 从Git历史恢复
2. 通知所有Agent重新读取
3. 人工检查一致性

### Agent失联
1. 标记该Agent的任务为blocked
2. 尝试重新唤醒Agent
3. 如无法恢复，任务重新分配
