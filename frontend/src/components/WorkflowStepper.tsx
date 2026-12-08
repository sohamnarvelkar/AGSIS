import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { User, Brain, Search, FileText, MessageSquare, CheckCircle } from 'lucide-react';
import { useLang } from '../context/LangContext';

interface WorkflowStepperProps {
  profileComplete?: boolean;
}

export default function WorkflowStepper({ profileComplete = false }: WorkflowStepperProps) {
  const location = useLocation();
  const { t } = useLang();

  const STEPS = [
    { num: 1, to: '/profile', label: t('stepper.profile'), icon: User },
    { num: 2, to: '/workflow', label: t('stepper.workflow'), icon: Brain },
    { num: 3, to: '/schemes', label: t('stepper.schemes'), icon: Search },
    { num: 4, to: '/documents', label: t('stepper.documents'), icon: FileText },
    { num: 5, to: '/assistant', label: t('stepper.assistant'), icon: MessageSquare },
  ];

  return (
    <div className="bg-white border border-gray-200 rounded-2xl p-3 sm:p-4 mb-6 shadow-sm overflow-x-auto">
      <div className="flex items-center justify-between min-w-[600px] gap-2">
        {STEPS.map((step, idx) => {
          const isActive = location.pathname === step.to;
          const isDone = step.num === 1 && profileComplete;
          const Icon = step.icon;

          return (
            <React.Fragment key={step.to}>
              <Link
                to={step.to}
                className={`flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs sm:text-sm font-semibold transition-all ${
                  isActive
                    ? 'bg-navy-800 text-white shadow-sm'
                    : isDone
                    ? 'bg-teal-50 text-teal-800 hover:bg-teal-100'
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                <span
                  className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold flex-shrink-0 ${
                    isActive
                      ? 'bg-saffron-500 text-white'
                      : isDone
                      ? 'bg-teal-600 text-white'
                      : 'bg-gray-200 text-gray-700'
                  }`}
                >
                  {isDone && !isActive ? <CheckCircle className="w-3.5 h-3.5" /> : step.num}
                </span>
                <Icon className="w-4 h-4 flex-shrink-0" />
                <span>{step.label}</span>
              </Link>
              {idx < STEPS.length - 1 && (
                <div className={`flex-1 h-0.5 min-w-[16px] ${isDone ? 'bg-teal-400' : 'bg-gray-200'}`} />
              )}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
}
