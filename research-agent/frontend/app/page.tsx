'use client';

import React, { useState, useCallback, useEffect } from 'react';
import QueryInput from '@/components/QueryInput';
import AgentGraph from '@/components/AgentGraph';
import ReportView from '@/components/ReportView';
import { NodeEvent, CompleteEvent, ReportSection, Contradiction } from '@/lib/types';

export default function Home() {
  const [events, setEvents] = useState<NodeEvent[]>([]);
  const [report, setReport] = useState<ReportSection[] | null>(null);
  const [overallConfidence, setOverallConfidence] = useState<number>(0);
  const [contradictions, setContradictions] = useState<Contradiction[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleResearch = useCallback(async (query: string) => {
    setIsLoading(true);
    setError(null);
    setEvents([]);
    setReport(null);
    setContradictions([]);
    setOverallConfidence(0);

    try {
      const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
      const eventSource = new EventSource(`${backendUrl}/research/stream?query=${encodeURIComponent(query)}`);

      eventSource.onmessage = (e) => {
        try {
          const data = JSON.parse(e.data);

          if (data.type === 'complete') {
            const completeData = data as CompleteEvent;
            setReport(completeData.report);
            setOverallConfidence(completeData.confidence);
            setContradictions(completeData.contradictions);
            setIsLoading(false);
            eventSource.close();
          } else if (data.type === 'error') {
            setError(data.message);
            setIsLoading(false);
            eventSource.close();
          } else {
            // Node event
            setEvents((prev) => [...prev, data]);
          }
        } catch (err) {
          console.error('Error parsing SSE data:', err);
        }
      };

      eventSource.onerror = (err) => {
        console.error('SSE error:', err);
        setError('Connection to research server failed. Please ensure the backend is running.');
        setIsLoading(false);
        eventSource.close();
      };

      // Cleanup on unmount
      return () => {
        eventSource.close();
      };
    } catch (err) {
      setError('Failed to connect to research server. Please try again.');
      setIsLoading(false);
    }
  }, []);

  const handleReset = useCallback(() => {
    setEvents([]);
    setReport(null);
    setContradictions([]);
    setOverallConfidence(0);
    setError(null);
  }, []);

  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Research Intelligence Agent</h1>
              <p className="mt-1 text-sm text-gray-500">Autonomous multi-agent research system powered by Claude & LangGraph</p>
            </div>
            {(events.length > 0 || report) && (
              <button
                onClick={handleReset}
                className="px-4 py-2 bg-gray-200 hover:bg-gray-300 text-gray-700 rounded-lg font-medium transition-colors"
              >
                New Research
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Error Display */}
      {error && (
        <div className="max-w-3xl mx-auto mt-6 px-4">
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700">
            <strong>Error:</strong> {error}
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {!report && (
          <>
            {/* Query Input */}
            <div className="mb-8">
              <QueryInput onSubmit={handleResearch} isLoading={isLoading} />
            </div>

            {/* Agent Graph */}
            <div className="bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden">
              <div className="px-6 py-4 border-b border-gray-200 bg-gray-50">
                <h2 className="text-lg font-semibold text-gray-700">Agent Execution Flow</h2>
                <p className="text-sm text-gray-500 mt-1">Watch as agents process your research question in real-time</p>
              </div>
              <div className="h-[500px]">
                <AgentGraph events={events} />
              </div>
            </div>

            {/* Event Log */}
            {events.length > 0 && (
              <div className="mt-6 bg-white rounded-lg shadow p-4">
                <h3 className="font-semibold text-gray-700 mb-3">Execution Log</h3>
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  {events.map((event, idx) => (
                    <div key={idx} className="flex items-start gap-3 text-sm">
                      <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                        event.status === 'running' ? 'bg-blue-100 text-blue-700' :
                        event.status === 'done' ? 'bg-green-100 text-green-700' :
                        'bg-red-100 text-red-700'
                      }`}>
                        {event.status}
                      </span>
                      <span className="font-medium text-gray-700">{event.node}</span>
                      {event.message && (
                        <span className="text-gray-500 truncate">{event.message}</span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </>
        )}

        {/* Report View */}
        {report && (
          <ReportView
            report={report}
            overallConfidence={overallConfidence}
            contradictions={contradictions}
          />
        )}
      </div>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8 text-center text-sm text-gray-500">
          <p>Research Intelligence Agent • Built with LangGraph, FastAPI, and Next.js</p>
        </div>
      </footer>
    </main>
  );
}
