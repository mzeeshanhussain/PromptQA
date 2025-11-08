import React from 'react';

/**
 * Simple diff viewer for comparing text responses
 * @param {Object} props
 * @param {Array<string>} props.texts - Array of texts to compare
 */
const DiffViewer = ({ texts = [] }) => {
  if (texts.length < 2) {
    return null;
  }

  // Simple word-level comparison
  const compareTexts = (text1, text2) => {
    const words1 = text1.split(/\s+/);
    const words2 = text2.split(/\s+/);

    const maxLength = Math.max(words1.length, words2.length);
    const result = [];

    for (let i = 0; i < maxLength; i++) {
      const word1 = words1[i] || '';
      const word2 = words2[i] || '';

      if (word1 === word2) {
        result.push({ text: word1, type: 'same' });
      } else {
        if (word1) result.push({ text: word1, type: 'removed', side: 'left' });
        if (word2) result.push({ text: word2, type: 'added', side: 'right' });
      }
    }

    return result;
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {texts.slice(0, 2).map((text, index) => (
        <div key={index} className="bg-white border-2 border-gray-200 rounded-lg">
          <div className="bg-gray-50 px-4 py-2 border-b border-gray-200">
            <h5 className="text-sm font-semibold text-gray-900">
              Run {index + 1}
            </h5>
          </div>
          <div className="p-4">
            <pre className="text-sm text-gray-700 whitespace-pre-wrap font-sans">
              {text}
            </pre>
          </div>
        </div>
      ))}
    </div>
  );
};

export default DiffViewer;
