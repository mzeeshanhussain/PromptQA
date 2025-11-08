import React from 'react';
import Header from './Header';

/**
 * Main layout wrapper component
 * @param {Object} props
 * @param {React.ReactNode} props.children - Page content
 */
const Layout = ({ children }) => {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>
      <footer className="border-t border-gray-200 bg-white mt-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-500">
            <p>
              PromptQA - LLM Testing Framework
            </p>
            <p className="mt-1">
              Built with React and FastAPI
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default Layout;
