import React from 'react';

/**
 * Reusable Card component
 * @param {Object} props
 * @param {React.ReactNode} props.children - Card content
 * @param {string} props.title - Card title
 * @param {React.ReactNode} props.header - Custom header content
 * @param {React.ReactNode} props.footer - Card footer content
 * @param {string} props.className - Additional CSS classes
 * @param {boolean} props.hoverable - Enable hover effect
 * @param {Function} props.onClick - Click handler
 */
const Card = ({
  children,
  title,
  header,
  footer,
  className = '',
  hoverable = false,
  onClick,
}) => {
  const baseClasses =
    'bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden';
  const hoverClasses = hoverable
    ? 'card-hover cursor-pointer'
    : '';
  const clickableClasses = onClick ? 'cursor-pointer' : '';

  return (
    <div
      className={`${baseClasses} ${hoverClasses} ${clickableClasses} ${className}`}
      onClick={onClick}
    >
      {/* Header */}
      {(title || header) && (
        <div className="px-6 py-4 border-b border-gray-200 bg-gray-50">
          {header || (
            <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
          )}
        </div>
      )}

      {/* Content */}
      <div className="px-6 py-4">{children}</div>

      {/* Footer */}
      {footer && (
        <div className="px-6 py-4 border-t border-gray-200 bg-gray-50">
          {footer}
        </div>
      )}
    </div>
  );
};

export default Card;
