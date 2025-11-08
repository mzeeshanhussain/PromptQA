import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  LineChart,
  Line,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from 'recharts';
import Card from '../common/Card';
import { CHART_COLORS } from '../../utils/constants';

/**
 * Score visualization with charts
 * @param {Object} props
 * @param {Array} props.runs - Array of run data with scores
 * @param {string} props.type - Chart type (bar, line, radar)
 * @param {string} props.className - Additional CSS classes
 */
const ScoreVisualization = ({ runs = [], type = 'bar', className = '' }) => {
  if (!runs || runs.length === 0) {
    return null;
  }

  // Prepare data for charts
  const chartData = runs.map((run, index) => ({
    name: `Run ${index + 1}`,
    score: run.evaluation?.overall_score || 0,
    ...run.evaluation?.scores,
  }));

  // Get all score criteria
  const criteria = runs[0]?.evaluation?.scores
    ? Object.keys(runs[0].evaluation.scores)
    : [];

  const renderBarChart = () => (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="name" />
        <YAxis domain={[0, 100]} />
        <Tooltip />
        <Legend />
        <Bar dataKey="score" fill={CHART_COLORS.primary} name="Overall Score" />
        {criteria.map((criterion, index) => (
          <Bar
            key={criterion}
            dataKey={criterion}
            fill={Object.values(CHART_COLORS)[index % 6]}
            name={criterion.replace(/_/g, ' ')}
          />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );

  const renderLineChart = () => (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="name" />
        <YAxis domain={[0, 100]} />
        <Tooltip />
        <Legend />
        <Line
          type="monotone"
          dataKey="score"
          stroke={CHART_COLORS.primary}
          strokeWidth={2}
          name="Overall Score"
        />
        {criteria.map((criterion, index) => (
          <Line
            key={criterion}
            type="monotone"
            dataKey={criterion}
            stroke={Object.values(CHART_COLORS)[index % 6]}
            strokeWidth={2}
            name={criterion.replace(/_/g, ' ')}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );

  const renderRadarChart = () => {
    // Average scores across all runs for radar chart
    const avgScores = criteria.map((criterion) => {
      const scores = runs
        .map((run) => run.evaluation?.scores?.[criterion] || 0)
        .filter((score) => score > 0);
      const avg = scores.length > 0 ? scores.reduce((a, b) => a + b, 0) / scores.length : 0;
      return {
        criterion: criterion.replace(/_/g, ' '),
        score: avg,
      };
    });

    return (
      <ResponsiveContainer width="100%" height={300}>
        <RadarChart data={avgScores}>
          <PolarGrid />
          <PolarAngleAxis dataKey="criterion" />
          <PolarRadiusAxis domain={[0, 100]} />
          <Tooltip />
          <Radar
            name="Average Score"
            dataKey="score"
            stroke={CHART_COLORS.primary}
            fill={CHART_COLORS.primary}
            fillOpacity={0.6}
          />
        </RadarChart>
      </ResponsiveContainer>
    );
  };

  return (
    <Card title="Score Visualization" className={className}>
      {type === 'bar' && renderBarChart()}
      {type === 'line' && renderLineChart()}
      {type === 'radar' && renderRadarChart()}
    </Card>
  );
};

export default ScoreVisualization;
