// 项目工作台脚本

let characters = [];
let scenes = [];

// 页面加载时初始化
document.addEventListener('DOMContentLoaded', () => {
    loadAssets();
    loadProjects();
    
    // 监听表单变化以更新预览
    const form = document.getElementById('projectForm');
    form.addEventListener('input', updatePromptPreview);
});

// 加载资产数据
async function loadAssets() {
    try {
        const [charsResponse, scenesResponse] = await Promise.all([
            fetch('/api/assets/characters'),
            fetch('/api/assets/scenes')
        ]);
        
        characters = await charsResponse.json();
        scenes = await scenesResponse.json();
        
        // 填充下拉列表
        const charSelect = document.getElementById('characterSelect');
        const sceneSelect = document.getElementById('sceneSelect');
        
        charSelect.innerHTML = '<option value="">不选择</option>' + 
            characters.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
        
        sceneSelect.innerHTML = '<option value="">不选择</option>' + 
            scenes.map(s => `<option value="${s.id}">${s.name}</option>`).join('');
        
    } catch (error) {
        console.error('Failed to load assets:', error);
    }
}

// AI生成脚本
async function generateScript() {
    const keyword = document.getElementById('topicKeyword').value.trim();
    
    if (!keyword) {
        alert('请先输入主题关键词');
        return;
    }
    
    const btn = event.target;
    btn.disabled = true;
    btn.textContent = '生成中...';
    
    try {
        const response = await fetch('/api/projects/generate-script', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ topic_keyword: keyword })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate script');
        }
        
        const result = await response.json();
        
        // 填充到表单
        document.getElementById('dialogueScript').value = result.dialogue_script;
        document.getElementById('knowledgePoints').value = result.knowledge_points;
        
        updatePromptPreview();
        alert('脚本生成成功！');
        
    } catch (error) {
        console.error('Error generating script:', error);
        alert('生成失败: ' + error.message);
    } finally {
        btn.disabled = false;
        btn.textContent = 'AI生成脚本';
    }
}

// 切换视觉上传区域
function toggleVisualUpload() {
    const mode = document.querySelector('input[name="generation_mode"]:checked').value;
    const uploadGroup = document.getElementById('visualUploadGroup');
    
    if (mode === 'based_on_visual') {
        uploadGroup.style.display = 'block';
    } else {
        uploadGroup.style.display = 'none';
    }
    
    updatePromptPreview();
}

// 更新Prompt预览
function updatePromptPreview() {
    const form = document.getElementById('projectForm');
    const formData = new FormData(form);
    
    const characterId = formData.get('character_id');
    const sceneId = formData.get('scene_id');
    const dialogue = formData.get('dialogue_script');
    const knowledgePoints = formData.get('knowledge_points');
    const mode = formData.get('generation_mode');
    
    let promptParts = [];
    
    // 场景
    if (sceneId) {
        const scene = scenes.find(s => s.id == sceneId);
        if (scene) {
            promptParts.push(`Scene: ${scene.name}`);
            if (scene.default_prompt) {
                promptParts.push(scene.default_prompt);
            } else if (scene.description) {
                promptParts.push(scene.description);
            }
        }
    }
    
    // 角色
    if (characterId) {
        const character = characters.find(c => c.id == characterId);
        if (character) {
            promptParts.push(`\nCharacter: ${character.name}`);
            if (character.default_prompt) {
                promptParts.push(character.default_prompt);
            } else if (character.description) {
                promptParts.push(character.description);
            }
        }
    }
    
    // 对话
    if (dialogue) {
        promptParts.push(`\nDialogue:\n${dialogue}`);
    }
    
    // 知识点
    if (knowledgePoints) {
        promptParts.push(`\nKey Points:\n${knowledgePoints}`);
    }
    
    // 模式提示
    if (mode === 'based_on_visual') {
        promptParts.push('\n[模式: 基于视觉参考生成]');
    } else {
        promptParts.push('\n[模式: 纯文本生成]');
    }
    
    const preview = promptParts.length > 0 ? promptParts.join('\n\n') : '填写表单后将自动生成预览...';
    document.getElementById('promptPreview').textContent = preview;
}

// 提交项目
async function submitProject(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    
    // 构建项目数据
    const projectData = {
        title: formData.get('title'),
        topic_keyword: formData.get('topic_keyword') || null,
        dialogue_script: formData.get('dialogue_script'),
        knowledge_points: formData.get('knowledge_points') || null,
        character_id: formData.get('character_id') ? parseInt(formData.get('character_id')) : null,
        scene_id: formData.get('scene_id') ? parseInt(formData.get('scene_id')) : null,
        generation_mode: formData.get('generation_mode'),
        base_visual_asset_url: null
    };
    
    try {
        // 1. 创建项目
        const projectResponse = await fetch('/api/projects', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(projectData)
        });
        
        if (!projectResponse.ok) {
            const error = await projectResponse.json();
            throw new Error(error.detail || 'Failed to create project');
        }
        
        const project = await projectResponse.json();
        
        // 2. 如果有视觉参考文件，上传
        const visualFile = document.getElementById('visualReference').files[0];
        if (visualFile && projectData.generation_mode === 'based_on_visual') {
            const uploadFormData = new FormData();
            uploadFormData.append('file', visualFile);
            
            await fetch(`/api/projects/${project.id}/upload-visual`, {
                method: 'POST',
                body: uploadFormData
            });
        }
        
        // 3. 提交到生成队列
        const taskResponse = await fetch('/api/tasks/submit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ project_id: project.id })
        });
        
        if (!taskResponse.ok) {
            const error = await taskResponse.json();
            throw new Error(error.detail || 'Failed to submit task');
        }
        
        const taskResult = await taskResponse.json();
        
        alert(`项目创建成功！\n任务ID: ${taskResult.task_id}\n已提交到生成队列，请前往任务队列查看进度。`);
        
        // 重置表单并刷新列表
        resetForm();
        loadProjects();
        
        // 询问是否跳转到任务队列
        if (confirm('是否跳转到任务队列查看？')) {
            window.location.href = '/tasks.html';
        }
        
    } catch (error) {
        console.error('Error submitting project:', error);
        alert('提交失败: ' + error.message);
    }
}

// 加载项目列表
async function loadProjects() {
    const container = document.getElementById('projectsContainer');
    
    try {
        container.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
        
        const response = await fetch('/api/projects');
        if (!response.ok) throw new Error('Failed to load projects');
        
        const projects = await response.json();
        
        if (projects.length === 0) {
            container.innerHTML = `
                <div class="text-center" style="padding: 2rem; color: var(--text-secondary);">
                    暂无项目
                </div>
            `;
            return;
        }
        
        container.innerHTML = `
            <table class="table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>标题</th>
                        <th>主题关键词</th>
                        <th>生成模式</th>
                        <th>创建时间</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${projects.map(project => `
                        <tr>
                            <td>${project.id}</td>
                            <td><strong>${project.title}</strong></td>
                            <td>${project.topic_keyword || '-'}</td>
                            <td>
                                <span class="badge ${project.generation_mode === 'text_only' ? 'badge-pending' : 'badge-processing'}">
                                    ${project.generation_mode === 'text_only' ? '📝 纯文本' : '🖼️ 视觉参考'}
                                </span>
                            </td>
                            <td>${new Date(project.created_at).toLocaleString('zh-CN')}</td>
                            <td>
                                <button class="btn btn-secondary btn-sm" onclick="viewProject(${project.id})">查看</button>
                                <button class="btn btn-danger btn-sm" onclick="deleteProject(${project.id}, '${project.title}')">删除</button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
        
    } catch (error) {
        console.error('Error loading projects:', error);
        container.innerHTML = `
            <div class="alert alert-error">加载项目失败: ${error.message}</div>
        `;
    }
}

// 查看项目详情
async function viewProject(id) {
    try {
        const response = await fetch(`/api/projects/${id}`);
        if (!response.ok) throw new Error('Failed to load project');
        
        const project = await response.json();
        
        let info = `
项目ID: ${project.id}
标题: ${project.title}
主题: ${project.topic_keyword || '-'}
生成模式: ${project.generation_mode === 'text_only' ? '纯文本' : '基于视觉参考'}

对话脚本:
${project.dialogue_script}

知识点:
${project.knowledge_points || '-'}

最终Prompt:
${project.final_prompt || '尚未生成'}
        `;
        
        alert(info);
        
    } catch (error) {
        console.error('Error viewing project:', error);
        alert('加载失败: ' + error.message);
    }
}

// 删除项目
async function deleteProject(id, title) {
    if (!confirm(`确定要删除项目 "${title}" 吗？`)) return;
    
    try {
        const response = await fetch(`/api/projects/${id}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) throw new Error('Failed to delete project');
        
        loadProjects();
        alert('删除成功！');
        
    } catch (error) {
        console.error('Error deleting project:', error);
        alert('删除失败: ' + error.message);
    }
}

// 重置表单
function resetForm() {
    document.getElementById('projectForm').reset();
    document.getElementById('visualUploadGroup').style.display = 'none';
    updatePromptPreview();
}

