// Updated script.js with improved AI response indentation
document.addEventListener('DOMContentLoaded', () => {
    // Weather form submission handler
    const weatherForm = document.getElementById('weatherForm');
    if (weatherForm) {
        weatherForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(weatherForm);
            try {
                const response = await fetch('/weather', {
                    method: 'POST',
                    body: formData
                });
                if (!response.ok) {
                    throw new Error('Network response was not ok ' + response.statusText);
                }
                const data = await response.text();
                document.querySelector('.weather-data').innerHTML = data;
            } catch (error) {
                console.error('Weather fetch error:', error);
                document.querySelector('.weather-data').innerHTML = '<p class="error">Error fetching weather data.</p>';
            }
        });
    }

    // Chatbot form submission handler
    const chatForm = document.getElementById('chatForm');
    if (chatForm) {
        chatForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(chatForm);
            const userMessage = formData.get('message');

            // Add user message to chat container
            const chatContainer = document.getElementById('chatContainer');
            const userDiv = document.createElement('div');
            userDiv.className = 'chat-message user-message';
            userDiv.innerHTML = `<strong>You:</strong> ${userMessage}`;
            chatContainer.appendChild(userDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;

            try {
                const response = await fetch('/chatbot', {
                    method: 'POST',
                    body: formData
                });
                if (!response.ok) {
                    throw new Error('Network response was not ok ' + response.statusText);
                }
                const data = await response.json();

                if (data.response === "Limit expired") {
                    const botDiv = document.createElement('div');
                    botDiv.className = 'limit-expire';
                    botDiv.innerHTML = "Limit expired";
                    chatContainer.appendChild(botDiv);
                } else {
                    // Add bot response to chat container with improved indentation
                    const botDiv = document.createElement('div');
                    botDiv.className = 'chat-message bot-message';
                    let lines = data.response.split('\n');
                    let indentedResponse = lines.map(line => line.trim() ? '    ' + line.trim() : '').join('\n');
                    botDiv.innerHTML = `<span role="img" aria-label="AI">🤖</span><strong>AI:</strong><pre>${indentedResponse}</pre>`;
                    chatContainer.appendChild(botDiv);
                }
                chatContainer.scrollTop = chatContainer.scrollHeight;
            } catch (error) {
                console.error('Chatbot fetch error:', error);
                if (error.message.includes('429')) {
                    const botDiv = document.createElement('div');
                    botDiv.className = 'limit-expire';
                    botDiv.innerHTML = "Limit expired";
                    chatContainer.appendChild(botDiv);
                } else {
                    const botDiv = document.createElement('div');
                    botDiv.className = 'chat-message bot-message';
                    botDiv.innerHTML = `<span role="img" aria-label="AI">🤖</span><strong>AI:</strong> Error: ${error.message}`;
                    chatContainer.appendChild(botDiv);
                }
                chatContainer.scrollTop = chatContainer.scrollHeight;
            }

            // Clear input
            chatForm.reset();
        });
    }
});