import React from 'react';
import { Loader2 } from 'lucide-react';

/**
 * Loading spinner component
 * @param {Object} props
 * @param {string} props.size - Size (sm, md, lg)
 * @param {string} props.text - Loading text
 * @param {boolean} props.fullScreen - Full screen overlay
 */
export const Loading = ({ size = 'md', text, fullScreen = false }) => {
  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12',
  };

  const spinner = (
    <div className="flex flex-col items-center justify-center gap-2">
      <Loader2 className={`${sizeClasses[size]} animate-spin text-blue-600`} />
      {text && <p className="text-sm text-gray-600">{text}</p>}
    </div>
  );

  if (fullScreen) {
    return (
      <div className="fixed inset-0 bg-white bg-opacity-90 flex items-center justify-center z-50">
        {spinner}
      </div>
    );
  }

  return spinner;
};

/**
 * Skeleton loading component
 * @param {Object} props
 * @param {string} props.variant - Variant (text, circle, rect)
 * @param {string} props.width - Width
 * @param {string} props.height - Height
 * @param {string} props.className - Additional classes
 */
export const Skeleton = ({
  variant = 'rect',
  width,
  height,
  className = '',
}) => {
  const baseClasses = 'animate-pulse bg-gray-200';

  const variantClasses = {
    text: 'h-4 rounded',
    circle: 'rounded-full',
    rect: 'rounded',
  };

  const style = {
    width: width || (variant === 'circle' ? height : '100%'),
    height: height || (variant === 'text' ? '1rem' : '100%'),
  };

  return (
    <div
      className={`${baseClasses} ${variantClasses[variant]} ${className}`}
      style={style}
    />
  );
};

/**
 * Card skeleton for loading states
 */
export const CardSkeleton = () => {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 space-y-4">
      <div className="flex items-center justify-between">
        <Skeleton variant="text" width="40%" />
        <Skeleton variant="circle" width="40px" height="40px" />
      </div>
      <Skeleton variant="text" width="60%" />
      <Skeleton variant="rect" height="100px" />
      <div className="flex gap-2">
        <Skeleton variant="text" width="80px" />
        <Skeleton variant="text" width="80px" />
      </div>
    </div>
  );
};

/**
 * Table skeleton for loading states
 */
export const TableSkeleton = ({ rows = 5, columns = 4 }) => {
  return (
    <div className="space-y-4">
      {Array.from({ length: rows }).map((_, rowIndex) => (
        <div key={rowIndex} className="flex gap-4">
          {Array.from({ length: columns }).map((_, colIndex) => (
            <Skeleton key={colIndex} variant="text" />
          ))}
        </div>
      ))}
    </div>
  );
};

export default Loading;
