import React, { useState } from 'react';
import Textarea from '../common/Textarea';
import Input from '../common/Input';
import Button from '../common/Button';
import { Plus, Trash2, User, Bot } from 'lucide-react';
import { DEFAULT_NUM_RUNS } from '../../utils/constants';

/**
 * Conversation test form
 * @param {Object} props
 * @param {Object} props.value - Form values {conversationHistory, globalSystemPrompt, nextMessage, numRuns}
 * @param {Function} props.onChange - Change handler
 */
const ConversationForm = ({ value = {}, onChange }) => {
  const {
    conversationHistory = [],
    globalSystemPrompt = '',
    nextMessage = '',
    numRuns = DEFAULT_NUM_RUNS,
    temperature = 0.7,
    maxTokens = 1000,
  } = value;

  const handleChange = (field, newValue) => {
    onChange({
      ...value,
      [field]: newValue,
    });
  };

  const addMessage = (role) => {
    const newHistory = [
      ...conversationHistory,
      { role, content: '' },
    ];
    handleChange('conversationHistory', newHistory);
  };

  const updateMessage = (index, content) => {
    const newHistory = [...conversationHistory];
    newHistory[index] = { ...newHistory[index], content };
    handleChange('conversationHistory', newHistory);
  };

  const removeMessage = (index) => {
    const newHistory = conversationHistory.filter((_, i) => i !== index);
    handleChange('conversationHistory', newHistory);
  };

  const moveMessage = (index, direction) => {
    const newHistory = [...conversationHistory];
    const newIndex = direction === 'up' ? index - 1 : index + 1;

    if (newIndex >= 0 && newIndex < newHistory.length) {
      [newHistory[index], newHistory[newIndex]] = [newHistory[newIndex], newHistory[index]];
      handleChange('conversationHistory', newHistory);
    }
  };

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-medium text-gray-900">Conversation Configuration</h3>

      {/* Global System Prompt */}
      <Textarea
        label="Global System Prompt"
        value={globalSystemPrompt}
        onChange={(e) => handleChange('globalSystemPrompt', e.target.value)}
        rows={3}
        placeholder="Enter global system instructions (optional)"
        helper="System-level instructions applied to the entire conversation"
      />

      {/* Conversation History */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <label className="block text-sm font-medium text-gray-700">
            Conversation History
          </label>
          <div className="flex gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => addMessage('user')}
            >
              <User className="w-4 h-4 mr-1" />
              Add User
            </Button>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => addMessage('assistant')}
            >
              <Bot className="w-4 h-4 mr-1" />
              Add Assistant
            </Button>
          </div>
        </div>

        {conversationHistory.length === 0 ? (
          <div className="text-center py-8 border-2 border-dashed border-gray-300 rounded-lg">
            <p className="text-gray-500">
              No conversation history yet. Add messages to simulate a conversation.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {conversationHistory.map((message, index) => (
              <div
                key={index}
                className={`relative p-4 rounded-lg border-2 ${
                  message.role === 'user'
                    ? 'border-blue-200 bg-blue-50'
                    : 'border-green-200 bg-green-50'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    {message.role === 'user' ? (
                      <User className="w-4 h-4 text-blue-600" />
                    ) : (
                      <Bot className="w-4 h-4 text-green-600" />
                    )}
                    <span className="text-sm font-medium capitalize">
                      {message.role}
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={() => removeMessage(index)}
                    className="text-red-600 hover:text-red-800"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
                <textarea
                  value={message.content}
                  onChange={(e) => updateMessage(index, e.target.value)}
                  rows={3}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-y custom-scrollbar"
                  placeholder={`Enter ${message.role} message...`}
                />
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Next Message */}
      <Textarea
        label="Next Message"
        value={nextMessage}
        onChange={(e) => handleChange('nextMessage', e.target.value)}
        rows={4}
        placeholder="Enter the next message in the conversation..."
        required
        helper="The message that will be sent to continue the conversation"
      />

      {/* Test Parameters */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Input
          label="Number of Runs"
          type="number"
          value={numRuns}
          onChange={(e) => handleChange('numRuns', parseInt(e.target.value) || 1)}
          min={1}
          max={20}
          required
        />

        <Input
          label="Temperature"
          type="number"
          value={temperature}
          onChange={(e) => handleChange('temperature', parseFloat(e.target.value) || 0)}
          min={0}
          max={2}
          step={0.1}
        />

        <Input
          label="Max Tokens"
          type="number"
          value={maxTokens}
          onChange={(e) => handleChange('maxTokens', parseInt(e.target.value) || 0)}
          min={1}
        />
      </div>
    </div>
  );
};

export default ConversationForm;
