import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { documentAPI } from '../services/api';

export default function ResultPage() {
  const { documentId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [results, setResults] = useState(null);

  useEffect(() => {
    fetchResults();
  }, [documentId]);

  const fetchResults = async () => {
    try {
      const [ocrData, forgeryData, fraudData] = await Promise.all([
        documentAPI.getOCRResult(documentId),
        documentAPI.getForgeryResult(documentId),
        documentAPI.getFraudResult(documentId),
      ]);

      setResults({
        ocr: ocrData,
        forgery: forgeryData.forgery_analysis,
        fraud: fraudData.fraud_prediction,
      });
    } catch (error) {
      console.error('Error fetching results:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading results...</p>
        </div>
      </div>
    );
  }

  const isFraud = results?.fraud?.is_fraud;
  const riskLevel = results?.fraud?.risk_level || 'low';

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-800">Verification Results</h1>
          <button
            onClick={() => navigate('/upload')}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
          >
            New Verification
          </button>
        </div>
      </nav>

      <div className="max-w-6xl mx-auto p-8">
        {/* Overall Status */}
        <div className={`rounded-lg shadow-lg p-8 mb-6 ${
          isFraud ? 'bg-red-50 border-2 border-red-500' : 'bg-green-50 border-2 border-green-500'
        }`}>
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-3xl font-bold mb-2">
                {isFraud ? '⚠️ Document Rejected' : '✅ Document Verified'}
              </h2>
              <p className="text-lg text-gray-700">
                Risk Level: <span className="font-semibold uppercase">{riskLevel}</span>
              </p>
            </div>
            <div className="text-right">
              <p className="text-sm text-gray-600">Fraud Probability</p>
              <p className="text-4xl font-bold">
                {(results?.fraud?.fraud_probability * 100).toFixed(1)}%
              </p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* OCR Results */}
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">📄 Extracted Information</h3>
            <div className="space-y-3">
              {results?.ocr?.extracted_info?.parsed_data && (
                <>
                  <div>
                    <p className="text-sm text-gray-600">Document Type</p>
                    <p className="font-semibold">{results.ocr.extracted_info.parsed_data.document_type}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Name</p>
                    <p className="font-semibold">{results.ocr.extracted_info.parsed_data.name || 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Date of Birth</p>
                    <p className="font-semibold">{results.ocr.extracted_info.parsed_data.dob || 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Document Number</p>
                    <p className="font-semibold">{results.ocr.extracted_info.parsed_data.uid_number || results.ocr.extracted_info.parsed_data.document_number || 'N/A'}</p>
                  </div>
                </>
              )}
            </div>
          </div>

          {/* Forgery Detection */}
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">🔍 Tampering Analysis</h3>
            <div className="space-y-3">
              <div>
                <p className="text-sm text-gray-600">Tampered</p>
                <p className={`font-semibold ${results?.forgery?.tampered ? 'text-red-600' : 'text-green-600'}`}>
                  {results?.forgery?.tampered ? 'Yes' : 'No'}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Confidence Score</p>
                <p className="font-semibold">{(results?.forgery?.confidence_score * 100).toFixed(1)}%</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">ELA Score</p>
                <p className="font-semibold">{results?.forgery?.analysis?.ela_score?.toFixed(3)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Copy-Paste Detected</p>
                <p className={`font-semibold ${results?.forgery?.analysis?.copy_paste_detected ? 'text-red-600' : 'text-green-600'}`}>
                  {results?.forgery?.analysis?.copy_paste_detected ? 'Yes' : 'No'}
                </p>
              </div>
            </div>
          </div>

          {/* Fraud Prediction */}
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">🤖 AI Fraud Detection</h3>
            <div className="space-y-3">
              <div>
                <p className="text-sm text-gray-600">Fraud Detected</p>
                <p className={`font-semibold ${isFraud ? 'text-red-600' : 'text-green-600'}`}>
                  {isFraud ? 'Yes' : 'No'}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Fraud Probability</p>
                <div className="flex items-center space-x-2">
                  <div className="flex-1 bg-gray-200 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full ${
                        results?.fraud?.fraud_probability > 0.7 ? 'bg-red-600' :
                        results?.fraud?.fraud_probability > 0.4 ? 'bg-yellow-600' : 'bg-green-600'
                      }`}
                      style={{ width: `${results?.fraud?.fraud_probability * 100}%` }}
                    ></div>
                  </div>
                  <span className="font-semibold">{(results?.fraud?.fraud_probability * 100).toFixed(1)}%</span>
                </div>
              </div>
              <div>
                <p className="text-sm text-gray-600">Risk Level</p>
                <span className={`inline-block px-3 py-1 rounded-full text-sm font-semibold ${
                  riskLevel === 'high' ? 'bg-red-100 text-red-800' :
                  riskLevel === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-green-100 text-green-800'
                }`}>
                  {riskLevel.toUpperCase()}
                </span>
              </div>
            </div>
          </div>

          {/* Summary */}
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">📊 Summary</h3>
            <div className="space-y-3">
              <div>
                <p className="text-sm text-gray-600">Document ID</p>
                <p className="font-mono text-xs">{documentId}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Verification Status</p>
                <p className="font-semibold">{isFraud ? 'REJECTED' : 'APPROVED'}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Recommendation</p>
                <p className="text-sm">
                  {isFraud
                    ? 'This document shows signs of fraud. Manual review recommended.'
                    : 'Document appears authentic. Safe to proceed.'}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
