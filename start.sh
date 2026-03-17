#!/bin/bash
# 统一多Agent协作框架 - 启动脚本

set -e

FRAMEWORK_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$FRAMEWORK_DIR"

echo "🚀 统一多Agent协作框架 v2.0"
echo "=============================="

# 检查依赖
check_dependency() {
    if ! command -v "$1" &> /dev/null; then
        echo "❌ 未安装: $1"
        return 1
    else
        echo "✅ 已安装: $1"
        return 0
    fi
}

echo ""
echo "📋 检查依赖..."
check_dependency python3
check_dependency pip3
check_dependency git

# 检查Python包
echo ""
echo "📦 检查Python包..."
python3 -c "import yaml" 2>/dev/null && echo "✅ PyYAML 已安装" || {
    echo "📥 安装 PyYAML..."
    pip3 install pyyaml
}

# 创建必要目录
echo ""
echo "📁 创建目录结构..."
mkdir -p shared/{tasks,messages/{inbox,broadcast,archive},context,output/{draft,final,archive},logs}
mkdir -p logs
mkdir -p docs

echo "✅ 目录结构已创建"

# 检查状态文件
echo ""
echo "📄 检查状态文件..."
if [ ! -f "shared/STATE.yaml" ]; then
    echo "📝 创建初始 STATE.yaml..."
    cat > shared/STATE.yaml << 'EOF'
project: unified-agent-demo
updated: $(date -Iseconds)
version: 1

lock:
  holder: null
  expires: null

status: ready
mode: research

tasks: []
blocked: []
next_actions: []

errors:
  retry_count: 0
  max_retries: 3
  failed_tasks: []
  last_error: null

metrics:
  total_tasks: 0
  completed_tasks: 0
  blocked_tasks: 0
  research:
    sources_verified: 0
    contradictions_found: 0
    documents_produced: 0
  dev:
    test_coverage: 0
    open_bugs: 0
    code_files_created: 0
    unit_tests_passed: 0
    unit_tests_total: 0

timeline:
  phase_1_init: "进行中"
  phase_2_execution: "待开始"
  phase_3_review: "待开始"
  phase_4_delivery: "待开始"

today_progress: []
code_stats: {}

context:
  last_task_id: null
  last_agent: null
  pending_review: []
  pending_questions: []

decisions:
  log_file: "DECISIONS.md"
  recent_decisions: []

goals:
  log_file: "GOALS.md"
  current_okr: {}
EOF
    echo "✅ STATE.yaml 已创建"
else
    echo "✅ STATE.yaml 已存在"
fi

# 显示状态
echo ""
echo "📊 当前状态:"
python3 scripts/state_manager.py status

echo ""
echo "=============================="
echo "✅ 框架初始化完成!"
echo ""
echo "🎯 快速开始:"
echo "   1. 查看状态: python3 scripts/state_manager.py status"
echo "   2. 添加任务: python3 scripts/state_manager.py task add --id TASK-001 --title '任务标题' --desc '任务描述' --agent commander"
echo "   3. 更新任务: python3 scripts/state_manager.py task update --id TASK-001 --agent developer --status in_progress --progress 50"
echo "   4. 获取锁:   python3 scripts/state_manager.py lock acquire --agent developer"
echo "   5. 释放锁:   python3 scripts/state_manager.py lock release --agent developer"
echo ""
echo "📚 详细文档:"
echo "   - COLLAB.yaml      - 框架配置"
echo "   - HEARTBEAT.md     - 心跳任务"
echo "   - roles/           - 角色剧本"
echo ""
echo "🎭 可用角色:"
echo "   - commander/architect  (指挥官/架构师)"
echo "   - researcher/developer (研究员/开发工程师)"
echo "   - writer/tester        (写手/测试工程师)"
echo ""
