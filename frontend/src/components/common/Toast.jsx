import React from 'react';
import toast from 'react-hot-toast';
import { CheckCircle, XCircle, Info, AlertTriangle } from 'lucide-react';

/**
 * Custom toast wrapper functions with icons
 */

export const showSuccessToast = (message, options = {}) => {
  return toast.success(message, {
    icon: <CheckCircle className="w-5 h-5 text-green-600" />,
    ...options,
  });
};

export const showErrorToast = (message, options = {}) => {
  return toast.error(message, {
    icon: <XCircle className="w-5 h-5 text-red-600" />,
    ...options,
  });
};

export const showInfoToast = (message, options = {}) => {
  return toast(message, {
    icon: <Info className="w-5 h-5 text-blue-600" />,
    ...options,
  });
};

export const showWarningToast = (message, options = {}) => {
  return toast(message, {
    icon: <AlertTriangle className="w-5 h-5 text-yellow-600" />,
    ...options,
  });
};

/**
 * Custom toast component for more complex content
 */
export const CustomToast = ({ title, message, type = 'info' }) => {
  const icons = {
    success: <CheckCircle className="w-5 h-5 text-green-600" />,
    error: <XCircle className="w-5 h-5 text-red-600" />,
    info: <Info className="w-5 h-5 text-blue-600" />,
    warning: <AlertTriangle className="w-5 h-5 text-yellow-600" />,
  };

  return (
    <div className="flex items-start gap-3">
      {icons[type]}
      <div>
        {title && <p className="font-semibold">{title}</p>}
        {message && <p className="text-sm text-gray-600">{message}</p>}
      </div>
    </div>
  );
};

export const showCustomToast = (content, options = {}) => {
  return toast.custom(content, options);
};

// Re-export toast for direct usage
export { toast };
