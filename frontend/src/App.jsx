import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Home from './pages/Home';
import TestCases from './pages/TestCases';
import Results from './pages/Results';
import ResultDetailPage from './pages/ResultDetailPage';
import Settings from './pages/Settings';

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/test-cases" element={<TestCases />} />
        <Route path="/results" element={<Results />} />
        <Route path="/results/:id" element={<ResultDetailPage />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  );
}

export default App;
