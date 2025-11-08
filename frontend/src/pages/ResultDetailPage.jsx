import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Button from '../components/common/Button';
import ResultDetail from '../components/results/ResultDetail';
import { Loading } from '../components/common/Loading';
import { useResults } from '../hooks/useResults';
import { ArrowLeft, Download, Trash2 } from 'lucide-react';
import toast from 'react-hot-toast';

/**
 * Result Detail Page - View a single test result
 */
const ResultDetailPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { fetchResult, remove, exportToFile } = useResults();
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadResult();
  }, [id]);

  const loadResult = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await fetchResult(id);
      setResult(data);
    } catch (err) {
      setError(err.message);
      toast.error(`Failed to load result: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleBack = () => {
    navigate('/results');
  };

  const handleExport = async (format = 'json') => {
    try {
      await exportToFile(id, format);
    } catch (error) {
      console.error('Failed to export result:', error);
    }
  };

  const handleDelete = async () => {
    if (window.confirm('Are you sure you want to delete this result?')) {
      try {
        await remove(id);
        toast.success('Result deleted successfully');
        navigate('/results');
      } catch (error) {
        console.error('Failed to delete result:', error);
      }
    }
  };

  if (loading) {
    return <Loading size="lg" text="Loading result..." fullScreen />;
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <p className="text-red-600 mb-4">Error: {error}</p>
        <Button onClick={handleBack}>Back to Results</Button>
      </div>
    );
  }

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <Button variant="ghost" onClick={handleBack}>
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Results
        </Button>
        <div className="flex gap-3">
          <Button variant="outline" onClick={() => handleExport('json')}>
            <Download className="w-4 h-4 mr-2" />
            Export JSON
          </Button>
          <Button variant="outline" onClick={() => handleExport('csv')}>
            <Download className="w-4 h-4 mr-2" />
            Export CSV
          </Button>
          <Button variant="danger" onClick={handleDelete}>
            <Trash2 className="w-4 h-4 mr-2" />
            Delete
          </Button>
        </div>
      </div>

      {/* Result Detail */}
      <ResultDetail result={result} />
    </div>
  );
};

export default ResultDetailPage;
