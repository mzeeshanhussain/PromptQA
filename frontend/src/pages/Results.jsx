import React, { useState, useEffect } from 'react';
import Button from '../components/common/Button';
import ResultsList from '../components/results/ResultsList';
import ResultFilters from '../components/results/ResultFilters';
import { useResults } from '../hooks/useResults';
import { Download } from 'lucide-react';

/**
 * Results page - View and filter test results
 */
const Results = () => {
  const { results, loading, fetchResults, remove, exportToFile } = useResults();
  const [filters, setFilters] = useState({
    search: '',
    provider: '',
    test_type: '',
  });

  // Fetch results when filters change
  useEffect(() => {
    const params = {};
    if (filters.provider) params.provider = filters.provider;
    if (filters.test_type) params.test_type = filters.test_type;
    fetchResults(params);
  }, [filters.provider, filters.test_type]);

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
  };

  const handleResetFilters = () => {
    setFilters({
      search: '',
      provider: '',
      test_type: '',
    });
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this result?')) {
      try {
        await remove(id);
      } catch (error) {
        console.error('Failed to delete result:', error);
      }
    }
  };

  const handleExport = async (id) => {
    try {
      await exportToFile(id, 'json');
    } catch (error) {
      console.error('Failed to export result:', error);
    }
  };

  // Filter results based on search
  const filteredResults = results.filter((result) => {
    if (!filters.search) return true;
    const searchLower = filters.search.toLowerCase();
    return (
      result.test_name?.toLowerCase().includes(searchLower) ||
      result.provider?.toLowerCase().includes(searchLower) ||
      result.model?.toLowerCase().includes(searchLower)
    );
  });

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Test Results</h1>
          <p className="text-gray-600">
            View and analyze your test execution history
          </p>
        </div>
        <div className="flex gap-3">
          <Button variant="outline" onClick={() => fetchResults()}>
            Refresh
          </Button>
        </div>
      </div>

      {/* Filters */}
      <div className="mb-6">
        <ResultFilters
          filters={filters}
          onChange={handleFilterChange}
          onReset={handleResetFilters}
        />
      </div>

      {/* Results Count */}
      {!loading && filteredResults.length > 0 && (
        <div className="mb-4 text-sm text-gray-600">
          Showing {filteredResults.length} result{filteredResults.length !== 1 ? 's' : ''}
        </div>
      )}

      {/* Results List */}
      <ResultsList
        results={filteredResults}
        loading={loading}
        onDelete={handleDelete}
        onExport={handleExport}
      />
    </div>
  );
};

export default Results;
