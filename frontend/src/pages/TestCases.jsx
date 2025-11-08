import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Button from '../components/common/Button';
import Modal from '../components/common/Modal';
import TestCaseList from '../components/testcases/TestCaseList';
import TestCaseDetail from '../components/testcases/TestCaseDetail';
import { useTestCases } from '../hooks/useTestCases';
import { useTestExecution } from '../hooks/useTestExecution';
import { Plus, FileText } from 'lucide-react';
import toast from 'react-hot-toast';

/**
 * Test Cases page - Manage saved test cases
 */
const TestCases = () => {
  const navigate = useNavigate();
  const { testCases, loading, remove, duplicate } = useTestCases();
  const { executeTestCase } = useTestExecution();

  const [selectedTestCase, setSelectedTestCase] = useState(null);
  const [showDetailModal, setShowDetailModal] = useState(false);

  const handleView = (id) => {
    const testCase = testCases.find((tc) => tc.id === id);
    setSelectedTestCase(testCase);
    setShowDetailModal(true);
  };

  const handleRun = async (id) => {
    try {
      await executeTestCase(id);
      toast.success('Test started! Redirecting to results...');
      // Navigate to results after a short delay
      setTimeout(() => {
        navigate('/results');
      }, 2000);
    } catch (error) {
      toast.error(`Failed to run test: ${error.message}`);
    }
  };

  const handleEdit = (id) => {
    // Navigate to home with test case data pre-filled
    // This would require additional state management
    toast.info('Edit functionality - navigate to home with pre-filled data');
    navigate('/');
  };

  const handleDuplicate = async (id) => {
    try {
      await duplicate(id);
    } catch (error) {
      console.error('Failed to duplicate test case:', error);
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this test case?')) {
      try {
        await remove(id);
      } catch (error) {
        console.error('Failed to delete test case:', error);
      }
    }
  };

  const handleCreateNew = () => {
    navigate('/');
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Test Cases</h1>
          <p className="text-gray-600">
            Manage and run your saved test configurations
          </p>
        </div>
        <Button onClick={handleCreateNew}>
          <Plus className="w-4 h-4 mr-2" />
          Create New Test
        </Button>
      </div>

      <TestCaseList
        testCases={testCases}
        loading={loading}
        onView={handleView}
        onRun={handleRun}
        onEdit={handleEdit}
        onDuplicate={handleDuplicate}
        onDelete={handleDelete}
      />

      {/* Detail Modal */}
      <Modal
        isOpen={showDetailModal}
        onClose={() => setShowDetailModal(false)}
        title="Test Case Details"
        size="xl"
      >
        {selectedTestCase && (
          <TestCaseDetail
            testCase={selectedTestCase}
            onRun={() => {
              setShowDetailModal(false);
              handleRun(selectedTestCase.id);
            }}
            onEdit={() => {
              setShowDetailModal(false);
              handleEdit(selectedTestCase.id);
            }}
          />
        )}
      </Modal>
    </div>
  );
};

export default TestCases;
