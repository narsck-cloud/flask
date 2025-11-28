from flask import Flask, request, jsonify, render_template_string
import requests
import os

# Load .env (if present) to k


# Read API key from environment variable to avoid committing secrets
API_KEY = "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"

API_URL = "https://api.openai.com/v1/chat/completions"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}",
}

app = Flask(__name__)

# Store multiple chat histories
chat_histories = [[]]
current_chat = 0

chat_template = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Apex Ai Bot</title>
    <style>
        body { background: #fff8e1; color: #4e2e0e; font-family: 'Segoe UI', sans-serif; }
        .container { max-width: 600px; margin: 40px auto; background: #d2b48c; border-radius: 10px; padding: 30px; box-shadow: 0 0 20px #bfa76f; }
        h1 { color: #b8860b; text-align: center; }
        .chat-box { margin-bottom: 20px; min-height: 200px; }
        .user { color: #b8860b; font-weight: bold; }
        .bot { color: #8b5c2a; font-weight: bold; }
        .message { margin: 5px 0 15px 0; padding: 8px 12px; border-radius: 6px; background: #fffbe6; box-shadow: 0 1px 4px #bfa76f33; }
        .user-message { background: #fffbe6; display: flex; align-items: flex-start; }
        .bot-message { background: #f5e6c4; display: flex; align-items: flex-start; }
        .avatar {
            width: 36px;
            height: 36px;
            border-radius: 50%;
            margin-right: 12px;
            box-shadow: 0 1px 4px #bfa76f33;
            object-fit: cover;
        }
        form { display: flex; }
        input[type=text] { flex: 1; padding: 10px; border-radius: 5px 0 0 5px; border: none; background: #fff; color: #4e2e0e; }
        input[type=submit] { padding: 10px 20px; border-radius: 0 5px 5px 0; border: none; background: #b8860b; color: #fff8e1; font-weight: bold; cursor: pointer; }
        input[type=submit]:hover { background: #8b5c2a; color: #fff; }
        /* Drawer styles */
        .drawer-btn {
            position: absolute;
            top: 30px;
            left: 30px;
            background: #b8860b;
            color: #fff8e1;
            border: none;
            border-radius: 5px;
            padding: 10px 16px;
            font-weight: bold;
            cursor: pointer;
            z-index: 100;
            box-shadow: 0 2px 8px #bfa76f55;
        }
        .drawer {
            position: fixed;
            top: 0;
            left: -260px;
            width: 250px;
            height: 100%;
            background: #f5e6c4;
            box-shadow: 2px 0 8px #bfa76f55;
            transition: left 0.3s cubic-bezier(.68,-0.55,.27,1.55);
            z-index: 200;
            padding: 30px 20px;
        }
        .drawer.open {
            left: 0;
        }
        .drawer h2 {
            color: #b8860b;
            margin-bottom: 20px;
        }
        .history-list {
            list-style: none;
            padding: 0;
        }
        .history-list li {
            margin-bottom: 10px;
            padding: 8px;
            background: #fffbe6;
            border-radius: 5px;
            cursor: pointer;
            transition: background 0.2s;
        }
        .history-list li:hover {
            background: #d2b48c;
        }
        .new-chat-btn {
            margin-top: 20px;
            padding: 10px 16px;
            background: #b8860b;
            color: #fff8e1;
            border: none;
            border-radius: 5px;
            font-weight: bold;
            cursor: pointer;
            width: 100%;
        }
        .new-chat-btn:hover {
            background: #8b5c2a;
        }
        .loading-dots {
            font-style: italic;
            color: #b8860b;
            margin-left: 6px;
            letter-spacing: 2px;
        }
        @keyframes blink {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
    </style>
</head>
<body>
    <button class="drawer-btn" id="drawer-btn">☰</button>
    <div class="drawer" id="drawer">
        <h2>Chat History</h2>
        <ul class="history-list" id="history-list">
            {% for chat in chat_histories %}
                <li onclick="switchChat({{ loop.index0 }})">Chat #{{ loop.index }}</li>
            {% endfor %}
        </ul>
        <button class="new-chat-btn" onclick="newChat()">New Chat</button>
    </div>
    <div class="container">
        <h1>Apex Ai Bot</h1>
        <div class="chat-box" id="chat-box">
            {% for entry in chat_histories[current_chat] %}
                <div class="message user-message">
                    <img class="avatar" src="https://api.dicebear.com/7.x/identicon/svg?seed=user" alt="User">
                    <div><span class="user">You:</span> {{ entry['user'] }}</div>
                </div>
                <div class="message bot-message">
                    <img class="avatar" src="https://api.dicebear.com/7.x/bottts/svg?seed=apex" alt="Apex">
                    <div><span class="bot">Apex:</span> {{ entry['bot'] }}</div>
                </div>
            {% endfor %}
        </div>
        <form id="chat-form">
            <input type="text" id="message" name="message" placeholder="Type your message..." autocomplete="off" required>
            <input type="submit" value="Send">
        </form>
    </div>
    <script>
        const form = document.getElementById('chat-form');
        const messageInput = document.getElementById('message');
        const chatBox = document.getElementById('chat-box');
        const drawerBtn = document.getElementById('drawer-btn');
        const drawer = document.getElementById('drawer');

        drawerBtn.addEventListener('click', () => {
            drawer.classList.toggle('open');
        });

        function switchChat(idx) {
            window.location.href = '/?chat=' + idx;
        }

        function newChat() {
            window.location.href = '/?new_chat=1';
        }

        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const userMessage = messageInput.value;
            if (!userMessage.trim()) return;

            // Insert user message immediately
            chatBox.innerHTML += `<div class='message user-message'><img class='avatar' src='https://api.dicebear.com/7.x/identicon/svg?seed=user' alt='User'><div><span class='user'>You:</span> ${escapeHtml(userMessage)}</div></div>`;

            // Create a loading bot message and show animated dots
            const loadingId = 'loading-' + Date.now();
            chatBox.innerHTML += `<div class='message bot-message' id='${loadingId}'><img class='avatar' src='https://api.dicebear.com/7.x/bottts/svg?seed=apex' alt='Apex'><div><span class='bot'>Apex:</span> <span class='loading-dots'>.</span></div></div>`;
            chatBox.scrollTop = chatBox.scrollHeight;
            messageInput.value = '';

            // Animate dots inside the loading element
            const loadingElem = document.getElementById(loadingId).querySelector('.loading-dots');
            let dotCount = 1;
            const dotInterval = setInterval(() => {
                dotCount = (dotCount % 3) + 1;
                loadingElem.textContent = '.'.repeat(dotCount);
            }, 400);

            fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: userMessage })
            })
            .then(response => response.json())
            .then(data => {
                clearInterval(dotInterval);
                const botDiv = document.getElementById(loadingId);
                if (botDiv) {
                    botDiv.innerHTML = `<img class='avatar' src='https://api.dicebear.com/7.x/bottts/svg?seed=apex' alt='Apex'><div><span class='bot'>Apex:</span> ${escapeHtml(data.reply)}</div>`;
                }
                chatBox.scrollTop = chatBox.scrollHeight;
            })
            .catch(err => {
                clearInterval(dotInterval);
                const botDiv = document.getElementById(loadingId);
                if (botDiv) {
                    botDiv.innerHTML = `<img class='avatar' src='https://api.dicebear.com/7.x/bottts/svg?seed=apex' alt='Apex'><div><span class='bot'>Apex:</span> Error: could not get response</div>`;
                }
                chatBox.scrollTop = chatBox.scrollHeight;
            });
        });

        // Simple HTML-escape helper to avoid injecting raw input into the page
        function escapeHtml(unsafe) {
            return unsafe
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/\"/g, '&quot;')
                .replace(/'/g, '&#039;');
        }
    </script>
</body>
</html>
'''

@app.route('/', methods=['GET'])
def index():
    global chat_histories, current_chat
    chat_param = request.args.get('chat')
    new_chat_param = request.args.get('new_chat')
    if new_chat_param:
        chat_histories.append([])
        current_chat = len(chat_histories) - 1
    elif chat_param is not None and chat_param.isdigit():
        idx = int(chat_param)
        if 0 <= idx < len(chat_histories):
            current_chat = idx
    return render_template_string(chat_template, chat_histories=chat_histories, current_chat=current_chat)

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '')
    # Prepare OpenAI API request
    payload = {
        "model": "gpt-4.1-mini",
        "messages": [
            {"role": "user", "content": user_message}
        ]
    }
    response = requests.post(API_URL, headers=HEADERS, json=payload)
    if response.status_code == 200:
        data_json = response.json()
        bot_reply = data_json["choices"][0]["message"]["content"]
    else:
        bot_reply = f"Error: {response.status_code} {response.text}"
    # Save to history
    global chat_histories, current_chat
    chat_histories[current_chat].append({'user': user_message, 'bot': bot_reply})
    return jsonify({'reply': bot_reply})

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True)
