// NLP Handler - Communicates with Flask Backend
class NLPHandler {
    constructor() {
        this.apiUrl = 'http://localhost:5000/api';
    }

    async convertToPseudocode(text) {
        try {
            const response = await fetch(`${this.apiUrl}/convert`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            return data;
        } catch (error) {
            console.error('NLP Handler Error:', error);
            return {
                success: false,
                error: error.message
            };
        }
    }

    async checkHealth() {
        try {
            const response = await fetch(`${this.apiUrl}/health`);
            const data = await response.json();
            return data.status === 'healthy';
        } catch (error) {
            console.error('Health check failed:', error);
            return false;
        }
    }
}