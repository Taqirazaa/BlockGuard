// app/dashboard/page.tsx
"use client";

import { useState } from 'react';

// Simple component to test imports
function TestComponent() {
  return (
    <div className="p-4 bg-green-100 border border-green-400 rounded">
      <p>Test component is working!</p>
    </div>
  );
}

export default function DashboardPage() {
  const [activeTab, setActiveTab] = useState('audit');

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      {/* Simple header */}
      <div className="bg-white dark:bg-slate-800 shadow-sm border-b border-slate-200 dark:border-slate-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
              BlockGuard Dashboard
            </h1>
            <div className="flex space-x-4">
              <button
                className={`px-4 py-2 rounded-lg ${
                  activeTab === 'audit' 
                    ? 'bg-blue-600 text-white' 
                    : 'bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300'
                }`}
                onClick={() => setActiveTab('audit')}
              >
                Audit
              </button>
              <button
                className={`px-4 py-2 rounded-lg ${
                  activeTab === 'reports' 
                    ? 'bg-blue-600 text-white' 
                    : 'bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300'
                }`}
                onClick={() => setActiveTab('reports')}
              >
                Reports
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 lg:px-8">
        {activeTab === 'audit' && (
          <div className="bg-white dark:bg-slate-800 rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4 text-slate-800 dark:text-slate-200">
              Audit Transactions
            </h2>
            <p className="text-slate-600 dark:text-slate-400 mb-4">
              Audit functionality will be added here soon.
            </p>
            <TestComponent />
          </div>
        )}
        
        {activeTab === 'reports' && (
          <div className="bg-white dark:bg-slate-800 rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4 text-slate-800 dark:text-slate-200">
              Audit Reports
            </h2>
            <p className="text-slate-600 dark:text-slate-400">
              Report history will appear here.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}