// MediCore AI - Floating Gemini Medical Assistant

document.addEventListener("DOMContentLoaded", function () {
    const bubble = document.getElementById("chatbot-trigger");
    const drawer = document.getElementById("chatbot-box");
    const closeBtn = document.getElementById("chatbot-close");
    const chatForm = document.getElementById("chatbot-form");
    const input = document.getElementById("chatbot-input");
    const messagesContainer = document.getElementById("chatbot-msg-container");
    
    if (!bubble || !drawer) return;
    
    // Toggle Chatbox
    bubble.addEventListener("click", function () {
        drawer.classList.toggle("active");
        if (drawer.classList.contains("active")) {
            input.focus();
            // Scroll to bottom
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }
    });
    
    if (closeBtn) {
        closeBtn.addEventListener("click", function () {
            drawer.classList.remove("active");
        });
    }
    
    // Handle message submit
    chatForm.addEventListener("submit", function (e) {
        e.preventDefault();
        const msgText = input.value.trim();
        if (!msgText) return;
        
        // Add User Bubble
        appendBubble(msgText, "user");
        input.value = "";
        
        // Add Typing Indicator
        const typingIndicator = appendTypingIndicator();
        
        // Call API
        fetch("/ai/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message: msgText })
        })
        .then(res => res.json())
        .then(data => {
            typingIndicator.remove();
            if (data.reply) {
                appendBubble(data.reply, "bot");
            } else if (data.error) {
                appendBubble("Sorry, I encountered an error. Please try again.", "bot");
            }
        })
        .catch(err => {
            console.error(err);
            typingIndicator.remove();
            appendBubble("Network error. Please check your connectivity.", "bot");
        });
    });
    
    function appendBubble(text, sender) {
        const bubbleEl = document.createElement("div");
        bubbleEl.className = `chat-bubble chat-bubble-${sender} animate__animated animate__fadeInUp`;
        
        // Replace markdown formatting with basic html markup for responses
        let formattedText = text
            .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
            .replace(/\*(.*?)\*/g, "<em>$1</em>")
            .replace(/\n/g, "<br/>");
            
        bubbleEl.innerHTML = formattedText;
        messagesContainer.appendChild(bubbleEl);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        return bubbleEl;
    }
    
    function appendTypingIndicator() {
        const typingEl = document.createElement("div");
        typingEl.className = `chat-bubble chat-bubble-bot d-flex align-items-center gap-1 py-2 px-3`;
        typingEl.innerHTML = `
            <span class="spinner-grow spinner-grow-sm text-teal" style="width:6px; height:6px; background-color: var(--brand-teal);" role="status"></span>
            <span class="spinner-grow spinner-grow-sm text-teal" style="width:6px; height:6px; background-color: var(--brand-teal); animation-delay: 0.2s;" role="status"></span>
            <span class="spinner-grow spinner-grow-sm text-teal" style="width:6px; height:6px; background-color: var(--brand-teal); animation-delay: 0.4s;" role="status"></span>
        `;
        messagesContainer.appendChild(typingEl);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        return typingEl;
    }
});
