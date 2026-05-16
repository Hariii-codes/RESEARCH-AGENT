'use client';

import React from 'react';
import { ReportSection, Contradiction } from '@/lib/types';
import { AlertTriangle, FileText, ExternalLink } from 'lucide-react';

interface ReportViewProps {
  report: ReportSection[];
  overallConfidence: number;
  contradictions: Contradiction[];
}

export default function ReportView({ report, overallConfidence, contradictions }: ReportViewProps) {
  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'bg-green-500';
    if (confidence >= 0.6) return 'bg-amber-500';
    return 'bg-red-500';
  };

  const getConfidenceLabel = (confidence: number) => {
    if (confidence >= 0.8) return 'High Confidence';
    if (confidence >= 0.6) return 'Medium Confidence';
    return 'Low Confidence';
  };

  return (
    <div className="w-full max-w-4xl mx-auto p-6 space-y-6">
      {/* Overall Confidence Badge */}
      <div className="flex items-center justify-center">
        <div className={`px-6 py-3 rounded-full ${getConfidenceColor(overallConfidence)} text-white font-semibold text-lg flex items-center gap-2`}>
          <FileText size={24} />
          {getConfidenceLabel(overallConfidence)}: {(overallConfidence * 100).toFixed(0)}%
        </div>
      </div>

      {/* Report Sections */}
      <div className="space-y-6">
        {report.map((section, index) => (
          <div key={index} className="bg-white rounded-lg shadow-lg p-6 border border-gray-200">
            <div className="flex items-start justify-between mb-4">
              <h2 className="text-2xl font-bold text-gray-800">{section.heading}</h2>
              <div className="flex items-center gap-2 ml-4">
                <div className="text-right">
                  <div className="text-sm text-gray-500">Confidence</div>
                  <div className="text-lg font-semibold" style={{ color: section.confidence >= 0.8 ? '#16a34a' : section.confidence >= 0.6 ? '#f59e0b' : '#dc2626' }}>
                    {(section.confidence * 100).toFixed(0)}%
                  </div>
                </div>
                <div className={`w-3 h-12 rounded-full ${getConfidenceColor(section.confidence)}`} />
              </div>
            </div>

            <div className="prose max-w-none mb-4">
              <p className="text-gray-700 leading-relaxed whitespace-pre-line">{section.content}</p>
            </div>

            {section.citations.length > 0 && (
              <div className="border-t border-gray-200 pt-4">
                <h3 className="text-sm font-semibold text-gray-600 mb-2">Sources:</h3>
                <div className="flex flex-wrap gap-2">
                  {section.citations.map((citation, idx) => (
                    <a
                      key={idx}
                      href={citation}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 px-3 py-1 bg-blue-50 hover:bg-blue-100 text-blue-700 rounded-full text-sm transition-colors"
                    >
                      [{idx + 1}]
                      <ExternalLink size={14} />
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Contradictions Section */}
      {contradictions.length > 0 && (
        <div className="bg-amber-50 rounded-lg shadow-lg p-6 border border-amber-200">
          <div className="flex items-center gap-2 mb-4">
            <AlertTriangle className="text-amber-600" size={24} />
            <h2 className="text-xl font-bold text-amber-800">Conflicting Information Found</h2>
          </div>

          <div className="space-y-4">
            {contradictions.map((contradiction, index) => (
              <div key={index} className="bg-white rounded-lg p-4 border border-amber-300">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <div className="flex items-center gap-2 mb-2">
                      <span className="px-2 py-1 bg-red-100 text-red-700 rounded text-xs font-semibold">Source A</span>
                      <a
                        href={contradiction.source_a}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-xs text-blue-600 hover:underline truncate"
                      >
                        {contradiction.source_a}
                      </a>
                    </div>
                    <p className="text-gray-700 text-sm">{contradiction.claim_a}</p>
                  </div>

                  <div>
                    <div className="flex items-center gap-2 mb-2">
                      <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-xs font-semibold">Source B</span>
                      <a
                        href={contradiction.source_b}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-xs text-blue-600 hover:underline truncate"
                      >
                        {contradiction.source_b}
                      </a>
                    </div>
                    <p className="text-gray-700 text-sm">{contradiction.claim_b}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
