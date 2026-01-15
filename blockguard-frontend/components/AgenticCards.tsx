// blockguard-frontend/components/AgenticCards.tsx
'use client';

import { useState } from 'react';
import { auditTransaction, uploadContract, submitManualAudit } from '../services/api'; // Fixed path

interface AuditResult {
  source: string;
  details: any;
  compliance: any;
  risk_score: number;
  audit_id?: string;
}

export default function AgenticCards() {
  const [activeCard, setActiveCard] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AuditResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Form states
  const [txHash, setTxHash] = useState('');
  const [manualJson, setManualJson] = useState('');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleTxHashAudit = async () => {
    if (!txHash.trim()) {
      setError('Please enter a transaction hash');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const response = await auditTransaction(txHash);
      setResult(response);
    } catch (err: any) {
      setError(err.message || 'Failed to audit transaction');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async () => {
    if (!selectedFile) {
      setError('Please select a file');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const response = await uploadContract(selectedFile);
      setResult(response);
    } catch (err: any) {
      setError(err.message || 'Failed to upload contract');
    } finally {
      setLoading(false);
    }
  };

  const handleManualAudit = async () => {
    if (!manualJson.trim()) {
      setError('Please enter transaction JSON');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const response = await submitManualAudit(manualJson);
      setResult(response);
    } catch (err: any) {
      setError(err.message || 'Failed to process manual audit');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setActiveCard(null);
    setTxHash('');
    setManualJson('');
    setSelectedFile(null);
    setResult(null);
    setError(null);
  };

  return (
    <div className="w-full max-w-6xl space-y-6">
      {/* Error Display */}
      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          {error}
        </div>
      )}

      {/* Result Display */}
      {result && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <h3 className="font-semibold text-green-800 mb-2">Audit Result</h3>
          <div className="space-y-2">
            <p><strong>Source:</strong> {result.source}</p>
            <p><strong>Risk Score:</strong> {result.risk_score}</p>
            <p><strong>Compliant:</strong> {result.compliance?.is_compliant ? 'Yes' : 'No'}</p>
            {result.audit_id && <p><strong>Audit ID:</strong> {result.audit_id}</p>}
          </div>
          <button
            onClick={resetForm}
            className="mt-3 bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
          >
            New Audit
          </button>
        </div>
      )}

      {/* Audit Cards */}
      {!result && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* On-chain Transaction Audit */}
          <div className="bg-white dark:bg-slate-800 rounded-xl shadow-md p-6 border border-slate-200 dark:border-slate-700">
            <h3 className="text-xl font-semibold mb-3 text-slate-800 dark:text-slate-200">
              On-chain Audit
            </h3>
            <p className="text-slate-600 dark:text-slate-400 mb-4">
              Audit any Ethereum transaction by hash
            </p>
            
            {activeCard === 'onchain' ? (
              <div className="space-y-3">
                <input
                  type="text"
                  placeholder="Enter transaction hash (0x...)"
                  value={txHash}
                  onChange={(e) => setTxHash(e.target.value)}
                  className="w-full p-2 border border-slate-300 dark:border-slate-600 rounded bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100"
                />
                <div className="flex space-x-2">
                  <button
                    onClick={handleTxHashAudit}
                    disabled={loading}
                    className="flex-1 bg-blue-600 text-white py-2 px-4 rounded hover:bg-blue-700 disabled:opacity-50"
                  >
                    {loading ? 'Auditing...' : 'Audit'}
                  </button>
                  <button
                    onClick={() => setActiveCard(null)}
                    className="bg-slate-500 text-white py-2 px-4 rounded hover:bg-slate-600"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <button
                onClick={() => setActiveCard('onchain')}
                className="w-full bg-blue-600 text-white py-2 px-4 rounded hover:bg-blue-700"
              >
                Start Audit
              </button>
            )}
          </div>

          {/* Contract File Upload */}
          <div className="bg-white dark:bg-slate-800 rounded-xl shadow-md p-6 border border-slate-200 dark:border-slate-700">
            <h3 className="text-xl font-semibold mb-3 text-slate-800 dark:text-slate-200">
              Contract Audit
            </h3>
            <p className="text-slate-600 dark:text-slate-400 mb-4">
              Upload and audit Solidity smart contracts
            </p>
            
            {activeCard === 'contract' ? (
              <div className="space-y-3">
                <input
                  type="file"
                  accept=".sol"
                  onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                  className="w-full p-2 border border-slate-300 dark:border-slate-600 rounded bg-white dark:bg-slate-700"
                />
                <div className="flex space-x-2">
                  <button
                    onClick={handleFileUpload}
                    disabled={loading || !selectedFile}
                    className="flex-1 bg-green-600 text-white py-2 px-4 rounded hover:bg-green-700 disabled:opacity-50"
                  >
                    {loading ? 'Uploading...' : 'Upload & Audit'}
                  </button>
                  <button
                    onClick={() => setActiveCard(null)}
                    className="bg-slate-500 text-white py-2 px-4 rounded hover:bg-slate-600"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <button
                onClick={() => setActiveCard('contract')}
                className="w-full bg-green-600 text-white py-2 px-4 rounded hover:bg-green-700"
              >
                Upload Contract
              </button>
            )}
          </div>

          {/* Manual JSON Audit */}
          <div className="bg-white dark:bg-slate-800 rounded-xl shadow-md p-6 border border-slate-200 dark:border-slate-700">
            <h3 className="text-xl font-semibold mb-3 text-slate-800 dark:text-slate-200">
              Manual Audit
            </h3>
            <p className="text-slate-600 dark:text-slate-400 mb-4">
              Paste transaction data as JSON for analysis
            </p>
            
            {activeCard === 'manual' ? (
              <div className="space-y-3">
                <textarea
                  placeholder='{"from": "0x...", "to": "0x...", "value": 100}'
                  value={manualJson}
                  onChange={(e) => setManualJson(e.target.value)}
                  rows={4}
                  className="w-full p-2 border border-slate-300 dark:border-slate-600 rounded bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100"
                />
                <div className="flex space-x-2">
                  <button
                    onClick={handleManualAudit}
                    disabled={loading}
                    className="flex-1 bg-purple-600 text-white py-2 px-4 rounded hover:bg-purple-700 disabled:opacity-50"
                  >
                    {loading ? 'Analyzing...' : 'Analyze'}
                  </button>
                  <button
                    onClick={() => setActiveCard(null)}
                    className="bg-slate-500 text-white py-2 px-4 rounded hover:bg-slate-600"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <button
                onClick={() => setActiveCard('manual')}
                className="w-full bg-purple-600 text-white py-2 px-4 rounded hover:bg-purple-700"
              >
                Enter Data
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}