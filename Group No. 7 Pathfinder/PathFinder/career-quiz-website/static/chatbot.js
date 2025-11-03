// Career Chatbot JavaScript
class CareerChatbot {
    constructor() {
        this.isOpen = false;
        this.messages = [];
        this.isTyping = false;
        this.init();
    }

    init() {
        this.createChatbotHTML();
        this.bindEvents();
        this.addWelcomeMessage();
    }

    createChatbotHTML() {
        const chatbotHTML = `
            <div class="chatbot-container">
                <button class="chatbot-toggle" id="chatbot-toggle" title="Open PathFinder AI Assistant">
                    <div class="chatbot-toggle-icon">🤖</div>
                    <div class="chatbot-toggle-pulse"></div>
                </button>
                <div class="chatbot-window" id="chatbot-window">
                    <div class="chatbot-header">
                        <div class="chatbot-header-info">
                            <h3>🎯 PathFinder AI Assistant</h3>
                            <span class="chatbot-status">🟢 Online - Ready to help!</span>
                        </div>
                        <div class="chatbot-header-actions">
                            <button class="chatbot-minimize" id="chatbot-minimize" title="Minimize">−</button>
                            <button class="chatbot-close" id="chatbot-close" title="Close">×</button>
                        </div>
                    </div>
                    <div class="chatbot-messages" id="chatbot-messages">
                        <!-- Messages will be added here -->
                    </div>
                    <div class="chatbot-suggestions" id="chatbot-suggestions">
                        <!-- Quick suggestions will be added here -->
                    </div>
                    <div class="chatbot-input-container">
                        <form class="chatbot-input-form" id="chatbot-form">
                            <input 
                                type="text" 
                                class="chatbot-input" 
                                id="chatbot-input" 
                                placeholder="Ask about careers, quizzes, skills, salaries..."
                                autocomplete="off"
                                maxlength="500"
                            >
                            <button type="submit" class="chatbot-send" id="chatbot-send" title="Send message">
                                <span class="send-icon">➤</span>
                            </button>
                        </form>
                        <div class="chatbot-typing" id="chatbot-typing" style="display: none;">
                            <span>PathFinder AI is thinking</span>
                            <div class="typing-dots">
                                <span></span><span></span><span></span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', chatbotHTML);
    }

    bindEvents() {
        const toggle = document.getElementById('chatbot-toggle');
        const close = document.getElementById('chatbot-close');
        const form = document.getElementById('chatbot-form');
        const input = document.getElementById('chatbot-input');

        toggle.addEventListener('click', () => this.toggleChat());
        close.addEventListener('click', () => this.closeChat());
        form.addEventListener('submit', (e) => this.handleSubmit(e));
        
        // Close chatbot when clicking outside
        document.addEventListener('click', (e) => {
            const chatbotContainer = document.querySelector('.chatbot-container');
            if (this.isOpen && !chatbotContainer.contains(e.target)) {
                this.closeChat();
            }
        });

        // Enter key to send message
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.handleSubmit(e);
            }
        });
    }

    toggleChat() {
        const window = document.getElementById('chatbot-window');
        const toggle = document.getElementById('chatbot-toggle');
        
        if (this.isOpen) {
            this.closeChat();
        } else {
            this.openChat();
        }
    }

    openChat() {
        const window = document.getElementById('chatbot-window');
        const toggle = document.getElementById('chatbot-toggle');
        
        window.classList.add('active');
        toggle.innerHTML = '×';
        this.isOpen = true;
        
        // Focus on input
        setTimeout(() => {
            document.getElementById('chatbot-input').focus();
        }, 100);
    }

    closeChat() {
        const window = document.getElementById('chatbot-window');
        const toggle = document.getElementById('chatbot-toggle');
        
        window.classList.remove('active');
        toggle.innerHTML = '💬';
        this.isOpen = false;
    }

    addWelcomeMessage() {
        const welcomeMessage = `🎯 **Welcome to PathFinder AI Assistant!**

I'm your intelligent career guide trained on our comprehensive database. I can help you with:

• 🤖 **AI Career Recommendations** (Random Forest ML)
• 📊 **Career Quizzes** (10th & 12th grade)
• 💰 **Salary Insights** & Market Trends
• 🎓 **Educational Pathways** & Skills
• 🔍 **Stream Guidance** (PCM, PCB, Commerce, Arts)

**Try asking:**
• "What careers are available after 12th PCM?"
• "Tell me about the career quiz"
• "What's the salary of a software engineer?"
• "How does PathFinder's AI work?"

Ready to discover your perfect career path? 🚀`;

        setTimeout(() => {
            this.addMessage(welcomeMessage, 'bot');
            this.addQuickResponses();
        }, 500);
    }

    async handleSubmit(e) {
        e.preventDefault();
        
        const input = document.getElementById('chatbot-input');
        const message = input.value.trim();
        
        if (!message || this.isTyping) return;
        
        // Add user message
        this.addMessage(message, 'user');
        input.value = '';
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            const response = await this.sendMessage(message);
            this.hideTypingIndicator();
            this.addMessage(response.response, 'bot');
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessage('Sorry, I encountered an error. Please try again later.', 'bot');
            console.error('Chatbot error:', error);
        }
    }

    async sendMessage(message) {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message })
        });

        if (!response.ok) {
            throw new Error('Network response was not ok');
        }

        return await response.json();
    }

    addMessage(text, sender) {
        const messagesContainer = document.getElementById('chatbot-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        // Process message for better formatting
        let processedText = text;
        if (sender === 'bot') {
            // Convert markdown-style formatting to HTML
            processedText = processedText
                .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                .replace(/\*(.*?)\*/g, '<em>$1</em>')
                .replace(/\n/g, '<br>')
                .replace(/• /g, '&bull; ');
            
            processedText = this.enhanceMessage(processedText);
        }
        
        // Add timestamp and avatar
        const timestamp = new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        const avatar = sender === 'bot' ? '🤖' : '👤';
        
        messageDiv.innerHTML = `
            <div class="message-avatar">${avatar}</div>
            <div class="message-content">
                <div class="message-text">${processedText}</div>
                <div class="message-time">${timestamp}</div>
            </div>
        `;
        
        messagesContainer.appendChild(messageDiv);
        
        // Scroll to bottom with smooth animation
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        
        // Add to messages array
        this.messages.push({ text, sender, timestamp: new Date() });
        
        // Add entrance animation
        messageDiv.style.opacity = '0';
        messageDiv.style.transform = 'translateY(20px)';
        setTimeout(() => {
            messageDiv.style.transition = 'all 0.3s ease';
            messageDiv.style.opacity = '1';
            messageDiv.style.transform = 'translateY(0)';
        }, 10);
    }

    enhanceMessage(text) {
        // Add quick action buttons for common queries
        const quickActions = {
            'quiz': '<br><button class="quick-action" onclick="window.location.href=\'/quiz/after_10th\'">Take Quiz 📝</button>',
            'profile': '<br><button class="quick-action" onclick="window.location.href=\'/profile\'">Complete Profile 👤</button>',
            'home': '<br><button class="quick-action" onclick="window.location.href=\'/\'">Go Home 🏠</button>'
        };

        let enhancedText = text;
        
        // Add quick actions based on message content
        if (text.toLowerCase().includes('quiz')) {
            enhancedText += quickActions.quiz;
        }
        if (text.toLowerCase().includes('profile')) {
            enhancedText += quickActions.profile;
        }
        
        return enhancedText;
    }

    showTypingIndicator() {
        if (this.isTyping) return;
        
        this.isTyping = true;
        const messagesContainer = document.getElementById('chatbot-messages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'typing-indicator';
        typingDiv.id = 'typing-indicator';
        typingDiv.innerHTML = `
            <span>🤖 Thinking</span>
            <div class="typing-dots">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        `;
        
        messagesContainer.appendChild(typingDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    hideTypingIndicator() {
        this.isTyping = false;
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    // Predefined quick responses
    addQuickResponses() {
        const quickResponses = [
            "🎯 Tell me about the career quiz",
            "🤖 How does PathFinder's AI work?",
            "💰 What's the salary of a software engineer?",
            "📚 What careers are available after 12th PCM?",
            "🔍 Compare PCM vs PCB career options"
        ];

        const messagesContainer = document.getElementById('chatbot-messages');
        const quickDiv = document.createElement('div');
        quickDiv.className = 'quick-responses';
        quickDiv.innerHTML = `
            <div style="margin: 1rem 0; text-align: center;">
                <small style="color: var(--text-light);">Quick questions:</small>
                <div style="display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.5rem;">
                    ${quickResponses.map(response => 
                        `<button class="quick-response-btn" onclick="chatbot.handleQuickResponse('${response}')">${response}</button>`
                    ).join('')}
                </div>
            </div>
        `;
        
        messagesContainer.appendChild(quickDiv);
    }

    handleQuickResponse(response) {
        const input = document.getElementById('chatbot-input');
        input.value = response;
        this.handleSubmit(new Event('submit'));
    }
}

// Add quick response button styles
const quickResponseStyles = `
    .quick-action, .quick-response-btn {
        background: linear-gradient(135deg, var(--accent-color), #fbbf24);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: var(--radius-lg);
        font-size: 0.8rem;
        cursor: pointer;
        margin: 0.25rem;
        transition: all 0.3s ease;
        display: inline-block;
    }
    
    .quick-action:hover, .quick-response-btn:hover {
        transform: translateY(-1px);
        box-shadow: var(--shadow-md);
    }
    
    .quick-responses {
        align-self: center;
        max-width: 100%;
    }
`;

// Add styles to document
const styleSheet = document.createElement('style');
styleSheet.textContent = quickResponseStyles;
document.head.appendChild(styleSheet);

// Initialize chatbot when DOM is loaded
let chatbot;
document.addEventListener('DOMContentLoaded', function() {
    chatbot = new CareerChatbot();
});

// Export for global access
window.chatbot = chatbot;
