// Chatbot widget integration

document.addEventListener("DOMContentLoaded", function() {
    // Inject the chatbot UI
    const chatWidgetHTML = `
        <div id="ai-chatbot-widget">
            <div id="chatbot-button" title="Chat with Vanshi Care AI">
                <i class="fas fa-comment-medical" style="font-size: 28px;"></i>
            </div>
            <div id="chatbot-window">
                <div id="chatbot-header">
                    <span><i class="fas fa-robot"></i> Vanshi Care AI</span>
                    <span id="chatbot-close">&times;</span>
                </div>
                <div id="chatbot-messages">
                    <div class="chat-msg bot">Hello! I am the Vanshi Care AI assistant. How can I help you today?</div>
                </div>
                <div id="chatbot-input-area">
                    <input type="text" id="chatbot-input" placeholder="Type your message..." autocomplete="off">
                    <button id="chatbot-send">
                        <i class="fas fa-paper-plane"></i>
                    </button>
                </div>
            </div>
        </div>
    `;

    document.body.insertAdjacentHTML("beforeend", chatWidgetHTML);

    const chatbotBtn = document.getElementById("chatbot-button");
    const chatbotWindow = document.getElementById("chatbot-window");
    const chatbotClose = document.getElementById("chatbot-close");
    const chatbotSend = document.getElementById("chatbot-send");
    const chatbotInput = document.getElementById("chatbot-input");
    const chatbotMessages = document.getElementById("chatbot-messages");

    let isChatOpen = false;

    // Make sure we have font awesome since we're using icons
    // If it's not present, it will just show empty, but standard Vanshi Care usually has it according to their templates.
    if (!document.querySelector('link[href*="font-awesome"]')) {
        const fa = document.createElement("link");
        fa.rel = "stylesheet";
        fa.href = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css";
        document.head.appendChild(fa);
    }

    chatbotBtn.addEventListener("click", () => {
        isChatOpen = !isChatOpen;
        if (isChatOpen) {
            chatbotWindow.style.display = "flex";
            chatbotBtn.innerHTML = '<i class="fas fa-times" style="font-size: 28px;"></i>';
            setTimeout(() => chatbotInput.focus(), 100);
        } else {
            chatbotWindow.style.display = "none";
            chatbotBtn.innerHTML = '<i class="fas fa-comment-medical" style="font-size: 28px;"></i>';
        }
    });

    chatbotClose.addEventListener("click", () => {
        isChatOpen = false;
        chatbotWindow.style.display = "none";
        chatbotBtn.innerHTML = '<i class="fas fa-comment-medical" style="font-size: 28px;"></i>';
    });

    chatbotSend.addEventListener("click", sendMessage);
    chatbotInput.addEventListener("keypress", function(e) {
        if (e.key === "Enter") {
            sendMessage();
        }
    });

    function appendMessage(text, sender) {
        const msgDiv = document.createElement("div");
        msgDiv.className = `chat-msg ${sender}`;
        msgDiv.textContent = text;
        chatbotMessages.appendChild(msgDiv);
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
    }

    async function sendMessage() {
        const text = chatbotInput.value.trim();
        if (!text) return;

        appendMessage(text, "user");
        chatbotInput.value = "";

        // Add typing indicator
        const typingDiv = document.createElement("div");
        typingDiv.className = "chat-msg bot chat-typing";
        typingDiv.id = "chat-typing-indicator";
        typingDiv.textContent = "AI is typing...";
        chatbotMessages.appendChild(typingDiv);
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;

        try {
            const response = await fetch("http://localhost:5000/api/chatbot/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ message: text })
            });
            const data = await response.json();
            
            // Remove typing indicator
            const ty = document.getElementById("chat-typing-indicator");
            if(ty) ty.remove();

            if (response.ok) {
                appendMessage(data.reply, "bot");
            } else {
                appendMessage("Sorry, I encountered an error: " + (data.error || "Unknown error"), "bot");
            }
        } catch (err) {
            // Remove typing indicator
            const ty = document.getElementById("chat-typing-indicator");
            if(ty) ty.remove();
            
            appendMessage("Unable to reach the server. Please check your connection.", "bot");
        }
    }
});
