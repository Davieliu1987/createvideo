// 任务队列脚本

let autoRefreshInterval = null;

// 页面加载时初始化
document.addEventListener('DOMContentLoaded', () => {
    loadTasks();
});

// 加载任务列表
async function loadTasks() {
    const container = document.getElementById('tasksContainer');
    const statusFilter = document.getElementById('statusFilter').value;
    
    try {
        container.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
        
        let url = '/api/tasks';
        if (statusFilter) {
            url += `?status_filter=${statusFilter}`;
        }
        
        const response = await fetch(url);
        if (!response.ok) throw new Error('Failed to load tasks');
        
        const tasks = await response.json();
        
        // 更新统计
        updateStats(tasks);
        
        if (tasks.length === 0) {
            container.innerHTML = `
                <div class="text-center" style="padding: 2rem; color: var(--text-secondary);">
                    暂无任务
                </div>
            `;
            return;
        }
        
        container.innerHTML = `
            <table class="table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>项目ID</th>
                        <th>Provider</th>
                        <th>状态</th>
                        <th>进度</th>
                        <th>开始时间</th>
                        <th>完成时间</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${tasks.map(task => renderTaskRow(task)).join('')}
                </tbody>
            </table>
        `;
        
    } catch (error) {
        console.error('Error loading tasks:', error);
        container.innerHTML = `
            <div class="alert alert-error">加载任务失败: ${error.message}</div>
        `;
    }
}

// 渲染任务行
function renderTaskRow(task) {
    const statusBadgeClass = {
        'pending': 'badge-pending',
        'processing': 'badge-processing',
        'completed': 'badge-completed',
        'failed': 'badge-failed',
        'cancelled': 'badge-secondary'
    }[task.status] || 'badge-secondary';
    
    const statusText = {
        'pending': '⏳ 待处理',
        'processing': '⚙️ 处理中',
        'completed': '✅ 已完成',
        'failed': '❌ 失败',
        'cancelled': '🚫 已取消'
    }[task.status] || task.status;
    
    let actions = `<button class="btn btn-secondary btn-sm" onclick="viewTaskDetail(${task.id})">详情</button>`;
    
    if (task.status === 'completed') {
        actions += ` <a href="/api/tasks/${task.id}/download" class="btn btn-success btn-sm">下载</a>`;
    }
    
    if (task.status === 'completed' || task.status === 'failed') {
        actions += ` <button class="btn btn-danger btn-sm" onclick="deleteTask(${task.id})">删除</button>`;
    }
    
    return `
        <tr>
            <td>${task.id}</td>
            <td><a href="/projects.html" style="color: var(--primary-color);">#${task.project_id}</a></td>
            <td>${task.provider_name}</td>
            <td><span class="badge ${statusBadgeClass}">${statusText}</span></td>
            <td>
                <div class="progress">
                    <div class="progress-bar" style="width: ${task.progress}%"></div>
                </div>
                <small style="color: var(--text-secondary);">${task.progress}%</small>
            </td>
            <td>${task.started_at ? new Date(task.started_at).toLocaleString('zh-CN') : '-'}</td>
            <td>${task.completed_at ? new Date(task.completed_at).toLocaleString('zh-CN') : '-'}</td>
            <td>${actions}</td>
        </tr>
    `;
}

// 更新统计信息
function updateStats(tasks) {
    const pending = tasks.filter(t => t.status === 'pending').length;
    const processing = tasks.filter(t => t.status === 'processing').length;
    const completed = tasks.filter(t => t.status === 'completed').length;
    
    document.getElementById('pendingCount').textContent = pending;
    document.getElementById('processingCount').textContent = processing;
    document.getElementById('completedCount').textContent = completed;
}

// 查看任务详情
async function viewTaskDetail(id) {
    const modal = document.getElementById('taskDetailModal');
    const content = document.getElementById('taskDetailContent');
    
    modal.classList.add('active');
    content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
    
    try {
        const response = await fetch(`/api/tasks/${id}`);
        if (!response.ok) throw new Error('Failed to load task detail');
        
        const task = await response.json();
        
        // 获取项目信息
        const projectResponse = await fetch(`/api/projects/${task.project_id}`);
        const project = projectResponse.ok ? await projectResponse.json() : null;
        
        const statusText = {
            'pending': '⏳ 待处理',
            'processing': '⚙️ 处理中',
            'completed': '✅ 已完成',
            'failed': '❌ 失败',
            'cancelled': '🚫 已取消'
        }[task.status] || task.status;
        
        content.innerHTML = `
            <div style="line-height: 1.8;">
                <h4 style="margin-bottom: 1rem;">任务信息</h4>
                <p><strong>任务ID:</strong> ${task.id}</p>
                <p><strong>项目ID:</strong> ${task.project_id}</p>
                ${project ? `<p><strong>项目标题:</strong> ${project.title}</p>` : ''}
                <p><strong>状态:</strong> ${statusText}</p>
                <p><strong>进度:</strong> ${task.progress}%</p>
                <p><strong>Provider:</strong> ${task.provider_name}</p>
                ${task.celery_task_id ? `<p><strong>Celery任务ID:</strong> ${task.celery_task_id}</p>` : ''}
                ${task.provider_job_id ? `<p><strong>Provider任务ID:</strong> ${task.provider_job_id}</p>` : ''}
                
                <h4 style="margin: 1.5rem 0 1rem;">时间信息</h4>
                <p><strong>创建时间:</strong> ${new Date(task.created_at).toLocaleString('zh-CN')}</p>
                ${task.started_at ? `<p><strong>开始时间:</strong> ${new Date(task.started_at).toLocaleString('zh-CN')}</p>` : ''}
                ${task.completed_at ? `<p><strong>完成时间:</strong> ${new Date(task.completed_at).toLocaleString('zh-CN')}</p>` : ''}
                
                ${task.output_video_url ? `
                    <h4 style="margin: 1.5rem 0 1rem;">输出结果</h4>
                    <p><strong>视频路径:</strong> ${task.output_video_url}</p>
                    <a href="/api/tasks/${task.id}/download" class="btn btn-success" download>下载视频</a>
                ` : ''}
                
                ${task.error_message ? `
                    <h4 style="margin: 1.5rem 0 1rem;">错误信息</h4>
                    <div class="alert alert-error">
                        ${task.error_message}
                    </div>
                ` : ''}
                
                ${project && project.final_prompt ? `
                    <h4 style="margin: 1.5rem 0 1rem;">生成Prompt</h4>
                    <pre style="background: var(--bg-color); padding: 1rem; border-radius: 6px; overflow-x: auto; white-space: pre-wrap;">${project.final_prompt}</pre>
                ` : ''}
            </div>
        `;
        
    } catch (error) {
        console.error('Error loading task detail:', error);
        content.innerHTML = `
            <div class="alert alert-error">加载失败: ${error.message}</div>
        `;
    }
}

// 删除任务
async function deleteTask(id) {
    if (!confirm('确定要删除这个任务吗？相关的视频文件也会被删除。')) return;
    
    try {
        const response = await fetch(`/api/tasks/${id}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) throw new Error('Failed to delete task');
        
        loadTasks();
        alert('删除成功！');
        
    } catch (error) {
        console.error('Error deleting task:', error);
        alert('删除失败: ' + error.message);
    }
}

// 切换自动刷新
function toggleAutoRefresh() {
    const checkbox = document.getElementById('autoRefresh');
    
    if (checkbox.checked) {
        // 启动自动刷新
        autoRefreshInterval = setInterval(loadTasks, 10000); // 每10秒刷新
        console.log('Auto refresh enabled');
    } else {
        // 停止自动刷新
        if (autoRefreshInterval) {
            clearInterval(autoRefreshInterval);
            autoRefreshInterval = null;
        }
        console.log('Auto refresh disabled');
    }
}

// 关闭模态框
function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

// 点击模态框外部关闭
window.addEventListener('click', (event) => {
    if (event.target.classList.contains('modal')) {
        event.target.classList.remove('active');
    }
});

// 页面卸载时清理定时器
window.addEventListener('beforeunload', () => {
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
    }
});

