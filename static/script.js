async function analyzeStyle() {
    const fileInput = document.getElementById('imageInput');
    const genderInput = document.getElementById('genderInput');
    const resultDiv = document.getElementById('result');
    const loadingDiv = document.getElementById('loading');
    const aiAdviceDiv = document.getElementById('aiAdvice');
    const skinToneSpan = document.getElementById('skinTone');
    
    if (fileInput.files.length === 0) {
        alert("Please select an image first!");
        return;
    }

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    formData.append('gender', genderInput.value);

    // Show loading, hide results
    loadingDiv.style.display = 'block';
    resultDiv.style.display = 'none';
    aiAdviceDiv.innerHTML = '';

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        
        if (data.success) {
            skinToneSpan.innerText = data.skin_tone;
            
            // 1. Parse the JSON string from the AI
            let recommendations;
            try {
                recommendations = JSON.parse(data.recommendations);
            } catch (e) {
                // Fallback if AI didn't return perfect JSON text
                console.error("JSON Parse error", e);
                aiAdviceDiv.innerHTML = "<p>Error parsing AI response. Please try again.</p>";
                return;
            }

            // 2. Build the HTML Output
            let htmlContent = '';

            // --- Section: Styling Tip ---
            htmlContent += `
                <div class="glass-panel highlight-panel">
                    <h3>💡 Pro Styling Tip</h3>
                    <p>${recommendations.styling_tip}</p>
                </div>
            `;

            // --- Section: Color Palette ---
            htmlContent += `<h3>🎨 Color Palette</h3><div class="palette-grid">`;
            
            // Helper to create lists
            const createList = (items) => items.map(item => `<li>${item}</li>`).join('');

            htmlContent += `
                <div class="palette-card primary">
                    <h4>Primary</h4>
                    <ul>${createList(recommendations.color_palette.Primary)}</ul>
                </div>
                <div class="palette-card secondary">
                    <h4>Secondary</h4>
                    <ul>${createList(recommendations.color_palette.Secondary)}</ul>
                </div>
                <div class="palette-card avoid">
                    <h4>Avoid</h4>
                    <ul>${createList(recommendations.color_palette.Avoid)}</ul>
                </div>
            </div>`;

            // --- Section: Outfit Ideas ---
            htmlContent += `<h3>👗 Outfit Ideas</h3><div class="outfit-grid">`;
            
            recommendations.outfit_ideas.forEach(outfit => {
                htmlContent += `
                    <div class="outfit-card">
                        <div class="card-header">${outfit.name}</div>
                        <div class="card-body">${outfit.description}</div>
                    </div>
                `;
            });
            htmlContent += `</div>`;

            // --- Section: Accessories ---
            htmlContent += `<h3>💎 Accessories</h3><div class="accessories-grid">`;
            htmlContent += `
                <div class="acc-card">
                    <h4>Jewelry</h4>
                    <ul>${createList(recommendations.accessories.Jewelry)}</ul>
                </div>
                <div class="acc-card">
                    <h4>Shoes</h4>
                    <ul>${createList(recommendations.accessories.Shoes)}</ul>
                </div>
            </div>`;

            // 3. Inject HTML
            aiAdviceDiv.innerHTML = htmlContent;
            resultDiv.style.display = 'block';

        } else {
            alert("Error: " + data.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert("An error occurred while analyzing.");
    } finally {
        loadingDiv.style.display = 'none';
    }
}

/* --- Chatbot Logic --- */

function toggleChat() {
    const chatWindow = document.getElementById('chatWindow');
    if (chatWindow.style.display === 'flex') {
        chatWindow.style.display = 'none';
    } else {
        chatWindow.style.display = 'flex';
    }
}

function handleEnter(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

async function sendMessage() {
    const input = document.getElementById('chatInput');
    const messagesDiv = document.getElementById('chatMessages');
    const message = input.value.trim();
    
    if (!message) return;

    // 1. Add User Message to UI
    appendMessage(message, 'user-message');
    input.value = '';

    // 2. Get Context (Skin Tone & Gender from previous analysis)
    const skinTone = document.getElementById('skinTone').innerText; // grabs from the result badge
    const gender = document.getElementById('genderInput').value;

    const context = {
        skinTone: skinTone !== '--' ? skinTone : 'unknown',
        gender: gender
    };

    // 3. Send to Backend
    // Show a temporary "typing..." indicator could go here
    
    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message, context: context })
        });

        const data = await response.json();
        
        if (data.reply) {
            appendMessage(data.reply, 'bot-message');
        } else {
            appendMessage("Sorry, I'm having trouble connecting to the fashion server.", 'bot-message');
        }
    } catch (error) {
        console.error('Chat Error:', error);
        appendMessage("Error: Could not reach AI.", 'bot-message');
    }
    
    // Scroll to bottom
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function appendMessage(text, className) {
    const messagesDiv = document.getElementById('chatMessages');
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${className}`;
    msgDiv.innerText = text;
    messagesDiv.appendChild(msgDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}