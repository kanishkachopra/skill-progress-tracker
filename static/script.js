const modal = document.getElementById('skillModal');
const form = document.getElementById('skillForm');
const modalTitle = document.getElementById('modalTitle');

// Initialize UI state
document.addEventListener('DOMContentLoaded', () => {
    // Check for skills practiced today to update buttons visually
    const today = new Date();
    const todayStr = today.toISOString().split('T')[0]; // YYYY-MM-DD format
    
    document.querySelectorAll('.skill-card').forEach(card => {
        const lastPracticed = card.getAttribute('data-last-practiced');
        const practiceBtn = card.querySelector('.btn-practice');
        
        if (lastPracticed === todayStr) {
            practiceBtn.classList.add('practiced');
            practiceBtn.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg> Done for today';
            practiceBtn.disabled = true;
        }
    });
});

function openAddModal() {
    modalTitle.textContent = 'Add New Skill';
    document.getElementById('skillId').value = '';
    form.reset();
    document.getElementById('skillGoal').value = 20;
    modal.style.display = 'flex';
}

function openEditModal(id, name, category, goal_count) {
    modalTitle.textContent = 'Edit Skill';
    document.getElementById('skillId').value = id;
    document.getElementById('skillName').value = name;
    document.getElementById('skillCategory').value = category;
    document.getElementById('skillGoal').value = goal_count;
    modal.style.display = 'flex';
}

function closeModal() {
    modal.style.display = 'none';
}

async function handleFormSubmit(event) {
    event.preventDefault();
    
    const id = document.getElementById('skillId').value;
    const name = document.getElementById('skillName').value;
    const category = document.getElementById('skillCategory').value;
    const goal_count = document.getElementById('skillGoal').value;
    
    const payload = {
        name,
        category,
        goal_count: parseInt(goal_count)
    };
    
    const url = id ? `/api/skills/${id}` : '/api/skills';
    const method = id ? 'PUT' : 'POST';
    
    try {
        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        
        if (response.ok) {
            closeModal();
            window.location.reload();
        } else {
            console.error('Failed to save skill');
            alert('Failed to save skill');
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

async function deleteSkill(id) {
    if (!confirm('Are you sure you want to delete this skill?')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/skills/${id}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            window.location.reload();
        } else {
            console.error('Failed to delete skill');
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

async function logPractice(id) {
    // Find button and add loading state
    const card = document.querySelector(`.skill-card[data-id="${id}"]`);
    const btn = card ? card.querySelector('.btn-practice') : null;
    
    if (btn) {
        const originalHtml = btn.innerHTML;
        btn.innerHTML = 'Logging...';
        btn.disabled = true;
        
        try {
            const response = await fetch(`/api/skills/${id}/practice`, {
                method: 'POST'
            });
            
            if (response.ok) {
                // Instantly visual feedback without full reload if possible, but reload is safer for streaks
                window.location.reload();
            } else {
                const data = await response.json().catch(() => null);
                if (data && data.detail) {
                    alert(data.detail);
                } else {
                    console.error('Failed to log practice');
                }
                btn.innerHTML = originalHtml;
                btn.disabled = false;
            }
        } catch (error) {
            console.error('Error:', error);
            btn.innerHTML = originalHtml;
            btn.disabled = false;
        }
    }
}

// Close modal when clicking outside of it
window.onclick = function(event) {
    if (event.target == modal) {
        closeModal();
    }
}
