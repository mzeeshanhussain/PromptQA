import React from 'react';
import Card from '../common/Card';
import Badge from '../common/Badge';
import { getScoreLabel, getScoreRange } from '../../utils/helpers';
import { Award, TrendingUp, BarChart } from 'lucide-react';

/**
 * Evaluation results display component
 * @param {Object} props
 * @param {Object} props.evaluation - Evaluation data
 * @param {string} props.className - Additional CSS classes
 */
const EvaluationResults = ({ evaluation, className = '' }) => {
  if (!evaluation || !evaluation.scores) {
    return null;
  }

  const { scores, feedback, overall_score } = evaluation;
  const scoreRange = getScoreRange(overall_score);

  return (
    <Card className={className}>
      <div className="space-y-6">
        {/* Overall Score */}
        <div className="text-center">
          <div className="flex items-center justify-center mb-2">
            <Award className="w-6 h-6 text-yellow-500 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">
              Overall Score
            </h3>
          </div>
          <div
            className={`text-5xl font-bold ${scoreRange.color} mb-2`}
          >
            {overall_score ? overall_score.toFixed(1) : 'N/A'}
          </div>
          <Badge variant={overall_score >= 70 ? 'success' : overall_score >= 50 ? 'warning' : 'danger'}>
            {getScoreLabel(overall_score)}
          </Badge>
        </div>

        {/* Individual Scores */}
        {scores && Object.keys(scores).length > 0 && (
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
              <BarChart className="w-4 h-4 mr-2" />
              Detailed Scores
            </h4>
            <div className="space-y-3">
              {Object.entries(scores).map(([criterion, score]) => (
                <div key={criterion}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium text-gray-700 capitalize">
                      {criterion.replace(/_/g, ' ')}
                    </span>
                    <span className="text-sm font-semibold text-gray-900">
                      {score ? score.toFixed(1) : 'N/A'}
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className={`h-full rounded-full transition-all ${
                        score >= 70
                          ? 'bg-green-600'
                          : score >= 50
                          ? 'bg-yellow-600'
                          : 'bg-red-600'
                      }`}
                      style={{ width: `${score || 0}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Feedback */}
        {feedback && (
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2 flex items-center">
              <TrendingUp className="w-4 h-4 mr-2" />
              Feedback
            </h4>
            <p className="text-sm text-gray-600 whitespace-pre-wrap">
              {feedback}
            </p>
          </div>
        )}
      </div>
    </Card>
  );
};

export default EvaluationResults;
