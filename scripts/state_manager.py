#!/usr/bin/env python3
"""
统一多Agent协作框架 - 状态管理工具
支持锁管理、状态更新、冲突检测
"""

import os
import sys
import yaml
import fcntl
import time
from datetime import datetime, timedelta

STATE_FILE = "shared/STATE.yaml"

def acquire_lock(timeout=30):
    """获取文件锁"""
    lock_file = STATE_FILE + ".lock"
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            fd = open(lock_file, 'w')
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd
        except (IOError, OSError):
            time.sleep(0.5)
    
    return None

def release_lock(fd):
    """释放文件锁"""
    if fd:
        fcntl.flock(fd, fcntl.LOCK_UN)
        fd.close()
        lock_file = STATE_FILE + ".lock"
        if os.path.exists(lock_file):
            os.remove(lock_file)

def read_state():
    """读取状态文件"""
    try:
        with open(STATE_FILE, 'r') as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        return {}

def write_state(state):
    """写入状态文件"""
    with open(STATE_FILE, 'w') as f:
        yaml.dump(state, f, default_flow_style=False, allow_unicode=True)

def get_lock(state):
    """获取锁状态"""
    lock = state.get('lock', {})
    holder = lock.get('holder')
    expires = lock.get('expires')
    
    if holder and expires:
        expires_dt = datetime.fromisoformat(expires.replace('Z', '+00:00'))
        if datetime.now().astimezone() > expires_dt:
            # 锁已过期
            return None, True
    
    return holder, False

def acquire_state_lock(agent_id, duration_minutes=10):
    """为Agent获取状态锁"""
    fd = acquire_lock()
    if not fd:
        print("❌ 无法获取文件锁，请稍后重试")
        return False
    
    try:
        state = read_state()
        holder, expired = get_lock(state)
        
        if holder and holder != agent_id and not expired:
            print(f"❌ 锁被 {holder} 持有")
            return False
        
        # 设置锁
        expires = datetime.now().astimezone() + timedelta(minutes=duration_minutes)
        state['lock'] = {
            'holder': agent_id,
            'expires': expires.isoformat(),
            'acquired_at': datetime.now().isoformat()
        }
        
        write_state(state)
        print(f"✅ 锁已获取，持有者: {agent_id}，过期时间: {expires.strftime('%H:%M:%S')}")
        return True
        
    finally:
        release_lock(fd)

def release_state_lock(agent_id):
    """释放状态锁"""
    fd = acquire_lock()
    if not fd:
        print("❌ 无法获取文件锁")
        return False
    
    try:
        state = read_state()
        holder, _ = get_lock(state)
        
        if holder != agent_id:
            print(f"❌ 锁由 {holder} 持有，您无权释放")
            return False
        
        state['lock'] = {
            'holder': None,
            'expires': None,
            'acquired_at': None
        }
        
        write_state(state)
        print(f"✅ 锁已释放")
        return True
        
    finally:
        release_lock(fd)

def check_lock_status():
    """检查锁状态"""
    state = read_state()
    holder, expired = get_lock(state)
    
    if not holder:
        print("✅ 当前无锁，可立即获取")
        return True
    
    if expired:
        print(f"⚠️  锁已过期（原持有者: {holder}）")
        return True
    
    lock = state.get('lock', {})
    expires = lock.get('expires', '未知')
    print(f"🔒 锁被 {holder} 持有，过期时间: {expires}")
    return False

def auto_release_expired_locks():
    """自动释放过期锁"""
    fd = acquire_lock()
    if not fd:
        return
    
    try:
        state = read_state()
        holder, expired = get_lock(state)
        
        if holder and expired:
            print(f"🧹 自动释放过期锁（原持有者: {holder}）")
            state['lock'] = {
                'holder': None,
                'expires': None,
                'acquired_at': None
            }
            write_state(state)
            
    finally:
        release_lock(fd)

def add_task(task_id, title, description, assignee=None, priority="medium", deadline=None, dependencies=None):
    """添加新任务"""
    fd = acquire_lock()
    if not fd:
        print("❌ 无法获取文件锁")
        return False
    
    try:
        state = read_state()
        
        if 'tasks' not in state:
            state['tasks'] = []
        
        # 检查任务ID是否已存在
        for task in state['tasks']:
            if task['id'] == task_id:
                print(f"❌ 任务 {task_id} 已存在")
                return False
        
        task = {
            'id': task_id,
            'title': title,
            'description': description,
            'status': 'pending',
            'assignee': assignee,
            'priority': priority,
            'deadline': deadline,
            'dependencies': dependencies or [],
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'progress': 0
        }
        
        state['tasks'].append(task)
        state['updated'] = datetime.now().isoformat()
        state['version'] = state.get('version', 1) + 1
        
        write_state(state)
        print(f"✅ 任务 {task_id} 已添加")
        return True
        
    finally:
        release_lock(fd)

def update_task(task_id, agent_id, **kwargs):
    """更新任务状态"""
    fd = acquire_lock()
    if not fd:
        print("❌ 无法获取文件锁")
        return False
    
    try:
        state = read_state()
        
        for task in state.get('tasks', []):
            if task['id'] == task_id:
                # 检查权限
                if task.get('assignee') and task['assignee'] != agent_id:
                    print(f"❌ 任务由 {task['assignee']} 负责，您无权更新")
                    return False
                
                # 更新字段
                for key, value in kwargs.items():
                    if key in ['status', 'progress', 'assignee', 'notes']:
                        task[key] = value
                
                task['updated_at'] = datetime.now().isoformat()
                state['updated'] = datetime.now().isoformat()
                state['version'] = state.get('version', 1) + 1
                
                write_state(state)
                print(f"✅ 任务 {task_id} 已更新")
                return True
        
        print(f"❌ 任务 {task_id} 不存在")
        return False
        
    finally:
        release_lock(fd)

def show_status():
    """显示状态概览"""
    auto_release_expired_locks()
    state = read_state()
    
    print("\n" + "="*60)
    print(f"📊 项目状态: {state.get('project', 'Unknown')}")
    print("="*60)
    
    # 锁状态
    holder, expired = get_lock(state)
    if holder and not expired:
        print(f"🔒 当前锁持有者: {holder}")
    else:
        print("✅ 当前无锁")
    
    # 模式
    print(f"🎯 当前模式: {state.get('mode', 'unknown')}")
    
    # 任务统计
    tasks = state.get('tasks', [])
    if tasks:
        status_counts = {}
        for task in tasks:
            status = task.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print(f"\n📋 任务统计 ({len(tasks)} 个):")
        for status, count in sorted(status_counts.items()):
            print(f"   {status}: {count}")
    else:
        print("\n📋 暂无任务")
    
    # 阻塞项
    blocked = state.get('blocked', [])
    if blocked:
        print(f"\n🚫 阻塞项: {len(blocked)} 个")
    
    print()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='统一多Agent框架状态管理工具')
    subparsers = parser.add_subparsers(dest='command')
    
    # lock 命令
    lock_parser = subparsers.add_parser('lock', help='锁管理')
    lock_parser.add_argument('action', choices=['acquire', 'release', 'status'])
    lock_parser.add_argument('--agent', '-a', help='Agent ID')
    lock_parser.add_argument('--duration', '-d', type=int, default=10, help='锁持续时间(分钟)')
    
    # task 命令
    task_parser = subparsers.add_parser('task', help='任务管理')
    task_parser.add_argument('action', choices=['add', 'update', 'list'])
    task_parser.add_argument('--id', help='任务ID')
    task_parser.add_argument('--agent', '-a', help='Agent ID')
    task_parser.add_argument('--title', '-t', help='任务标题')
    task_parser.add_argument('--desc', help='任务描述')
    task_parser.add_argument('--status', '-s', help='状态')
    task_parser.add_argument('--progress', '-p', type=int, help='进度(0-100)')
    
    # status 命令
    subparsers.add_parser('status', help='查看状态')
    
    args = parser.parse_args()
    
    if args.command == 'lock':
        if args.action == 'acquire':
            if not args.agent:
                print("错误: 需要提供 --agent")
                sys.exit(1)
            acquire_state_lock(args.agent, args.duration)
        elif args.action == 'release':
            if not args.agent:
                print("错误: 需要提供 --agent")
                sys.exit(1)
            release_state_lock(args.agent)
        elif args.action == 'status':
            check_lock_status()
    
    elif args.command == 'task':
        if args.action == 'add':
            if not all([args.id, args.title, args.desc]):
                print("错误: add 需要提供 --id, --title, --desc")
                sys.exit(1)
            add_task(args.id, args.title, args.desc, args.agent)
        elif args.action == 'update':
            if not all([args.id, args.agent]):
                print("错误: update 需要提供 --id, --agent")
                sys.exit(1)
            kwargs = {}
            if args.status:
                kwargs['status'] = args.status
            if args.progress is not None:
                kwargs['progress'] = args.progress
            update_task(args.id, args.agent, **kwargs)
    
    elif args.command == 'status':
        show_status()
    
    else:
        parser.print_help()
