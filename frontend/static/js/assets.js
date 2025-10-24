// 资产库管理脚本

// 页面加载时初始化
document.addEventListener('DOMContentLoaded', () => {
    loadCharacters();
    loadScenes();
});

// ===== 角色管理 =====

async function loadCharacters() {
    const container = document.getElementById('charactersContainer');
    
    try {
        container.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
        
        const response = await fetch('/api/assets/characters');
        if (!response.ok) throw new Error('Failed to load characters');
        
        const characters = await response.json();
        
        if (characters.length === 0) {
            container.innerHTML = `
                <div class="text-center" style="padding: 2rem; color: var(--text-secondary);">
                    暂无角色，点击上方按钮添加
                </div>
            `;
            return;
        }
        
        container.innerHTML = `
            <table class="table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>名称</th>
                        <th>描述</th>
                        <th>参考图</th>
                        <th>创建时间</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${characters.map(char => `
                        <tr>
                            <td>${char.id}</td>
                            <td><strong>${char.name}</strong></td>
                            <td>${char.description || '-'}</td>
                            <td>
                                ${char.reference_image_url 
                                    ? `<img src="${char.reference_image_url}" alt="${char.name}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 4px;">` 
                                    : '-'}
                            </td>
                            <td>${new Date(char.created_at).toLocaleString('zh-CN')}</td>
                            <td>
                                <button class="btn btn-danger btn-sm" onclick="deleteCharacter(${char.id}, '${char.name}')">删除</button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
        
    } catch (error) {
        console.error('Error loading characters:', error);
        container.innerHTML = `
            <div class="alert alert-error">加载角色失败: ${error.message}</div>
        `;
    }
}

async function createCharacter(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    
    // 构建JSON数据
    const characterData = {
        name: formData.get('name'),
        description: formData.get('description') || null,
        default_prompt: formData.get('default_prompt') || null,
        reference_image_url: null
    };
    
    try {
        // 创建角色
        const response = await fetch('/api/assets/characters', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(characterData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to create character');
        }
        
        const character = await response.json();
        
        // 如果有图片，上传
        const imageFile = document.getElementById('characterImage').files[0];
        if (imageFile) {
            const uploadFormData = new FormData();
            uploadFormData.append('file', imageFile);
            
            await fetch(`/api/assets/characters/${character.id}/upload-image`, {
                method: 'POST',
                body: uploadFormData
            });
        }
        
        // 关闭模态框并刷新列表
        closeModal('createCharacterModal');
        form.reset();
        loadCharacters();
        
        alert('角色创建成功！');
        
    } catch (error) {
        console.error('Error creating character:', error);
        alert('创建失败: ' + error.message);
    }
}

async function deleteCharacter(id, name) {
    if (!confirm(`确定要删除角色 "${name}" 吗？`)) return;
    
    try {
        const response = await fetch(`/api/assets/characters/${id}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) throw new Error('Failed to delete character');
        
        loadCharacters();
        alert('删除成功！');
        
    } catch (error) {
        console.error('Error deleting character:', error);
        alert('删除失败: ' + error.message);
    }
}

// ===== 场景管理 =====

async function loadScenes() {
    const container = document.getElementById('scenesContainer');
    
    try {
        container.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
        
        const response = await fetch('/api/assets/scenes');
        if (!response.ok) throw new Error('Failed to load scenes');
        
        const scenes = await response.json();
        
        if (scenes.length === 0) {
            container.innerHTML = `
                <div class="text-center" style="padding: 2rem; color: var(--text-secondary);">
                    暂无场景，点击上方按钮添加
                </div>
            `;
            return;
        }
        
        container.innerHTML = `
            <table class="table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>名称</th>
                        <th>描述</th>
                        <th>参考图</th>
                        <th>创建时间</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${scenes.map(scene => `
                        <tr>
                            <td>${scene.id}</td>
                            <td><strong>${scene.name}</strong></td>
                            <td>${scene.description || '-'}</td>
                            <td>
                                ${scene.reference_image_url 
                                    ? `<img src="${scene.reference_image_url}" alt="${scene.name}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 4px;">` 
                                    : '-'}
                            </td>
                            <td>${new Date(scene.created_at).toLocaleString('zh-CN')}</td>
                            <td>
                                <button class="btn btn-danger btn-sm" onclick="deleteScene(${scene.id}, '${scene.name}')">删除</button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
        
    } catch (error) {
        console.error('Error loading scenes:', error);
        container.innerHTML = `
            <div class="alert alert-error">加载场景失败: ${error.message}</div>
        `;
    }
}

async function createScene(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    
    const sceneData = {
        name: formData.get('name'),
        description: formData.get('description') || null,
        default_prompt: formData.get('default_prompt') || null,
        reference_image_url: null
    };
    
    try {
        const response = await fetch('/api/assets/scenes', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(sceneData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to create scene');
        }
        
        const scene = await response.json();
        
        // 如果有图片，上传
        const imageFile = document.getElementById('sceneImage').files[0];
        if (imageFile) {
            const uploadFormData = new FormData();
            uploadFormData.append('file', imageFile);
            
            await fetch(`/api/assets/scenes/${scene.id}/upload-image`, {
                method: 'POST',
                body: uploadFormData
            });
        }
        
        closeModal('createSceneModal');
        form.reset();
        loadScenes();
        
        alert('场景创建成功！');
        
    } catch (error) {
        console.error('Error creating scene:', error);
        alert('创建失败: ' + error.message);
    }
}

async function deleteScene(id, name) {
    if (!confirm(`确定要删除场景 "${name}" 吗？`)) return;
    
    try {
        const response = await fetch(`/api/assets/scenes/${id}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) throw new Error('Failed to delete scene');
        
        loadScenes();
        alert('删除成功！');
        
    } catch (error) {
        console.error('Error deleting scene:', error);
        alert('删除失败: ' + error.message);
    }
}

// ===== 模态框控制 =====

function showCreateCharacterModal() {
    document.getElementById('createCharacterModal').classList.add('active');
}

function showCreateSceneModal() {
    document.getElementById('createSceneModal').classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

// 点击模态框外部关闭
window.addEventListener('click', (event) => {
    if (event.target.classList.contains('modal')) {
        event.target.classList.remove('active');
    }
});

