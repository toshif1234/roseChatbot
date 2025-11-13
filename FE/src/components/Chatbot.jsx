import React, { useState, useRef, useEffect } from 'react';
import { dashboardAPI } from '../services/api';

const Chatbot = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hello! I\'m your employee analytics assistant. Ask me anything about the dashboard data, employee metrics, or analytics insights.'
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Convert messages to backend format
  const formatMessagesForBackend = (messages) => {
    return messages.map(msg => ({
      role: msg.role,
      content: msg.content,
      sources: msg.sources || [],
      isError: msg.isError || false
    }));
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = { 
      role: 'user', 
      content: inputMessage 
    };
    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const formattedHistory = formatMessagesForBackend(messages);
      const response = await dashboardAPI.chat(inputMessage, formattedHistory);
      const botMessage = {
        role: 'assistant',
        content: response.data.response,
        sources: response.data.sources
      };
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        isError: true
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <>
      {/* Chat Button */}
      <button
        className="btn btn-primary rounded-circle position-fixed"
        style={{
          bottom: '20px',
          right: '20px',
          width: '60px',
          height: '60px',
          zIndex: 1000,
          boxShadow: '0 4px 8px rgba(0,0,0,0.2)'
        }}
        onClick={() => setIsOpen(!isOpen)}
      >
        <i className="fas fa-robot"></i>
      </button>

      {/* Chat Window */}
      {isOpen && (
        <div
          className="card position-fixed"
          style={{
            bottom: '90px',
            right: '20px',
            width: '400px',
            height: '600px',
            zIndex: 1000,
            boxShadow: '0 4px 20px rgba(0,0,0,0.15)'
          }}
        >
          <div className="card-header d-flex justify-content-between align-items-center bg-primary text-white">
            <h6 className="mb-0">
              <i className="fas fa-robot me-2"></i>
              Analytics Assistant
            </h6>
            <button
              className="btn btn-sm btn-light"
              onClick={() => setIsOpen(false)}
            >
              <i className="fas fa-times"></i>
            </button>
          </div>

          <div
            className="card-body p-3"
            style={{
              height: '450px',
              overflowY: 'auto',
              backgroundColor: '#f8f9fa'
            }}
          >
            {messages.map((message, index) => (
              <div
                key={index}
                className={`d-flex mb-3 ${message.role === 'user' ? 'justify-content-end' : 'justify-content-start'}`}
              >
                <div
                  className={`rounded p-3 ${message.role === 'user' 
                    ? 'bg-primary text-white' 
                    : message.isError 
                      ? 'bg-danger text-white'
                      : 'bg-light border'
                  }`}
                  style={{ maxWidth: '80%' }}
                >
                  <div className="message-content">
                    {message.content}
                  </div>
                  {message.sources && message.sources.length > 0 && (
                    <div className="mt-2">
                      <small className="text-muted">
                        Sources: {message.sources.join(', ')}
                      </small>
                    </div>
                  )}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="d-flex justify-content-start mb-3">
                <div className="bg-light border rounded p-3">
                  <div className="spinner-border spinner-border-sm text-primary me-2"></div>
                  Thinking...
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="card-footer">
            <div className="input-group">
              <input
                type="text"
                className="form-control"
                placeholder="Ask about employee analytics..."
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                disabled={isLoading}
              />
              <button
                className="btn btn-primary"
                onClick={handleSendMessage}
                disabled={isLoading || !inputMessage.trim()}
              >
                <i className="fas fa-paper-plane"></i>
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default Chatbot;