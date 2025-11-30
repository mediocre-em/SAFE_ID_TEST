/**
 * Document Detail Page
 * Shows document details, processing status, signals, and event units
 */

import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  FileText, Clock, CheckCircle, XCircle, AlertTriangle,
  ChevronRight, Activity, Layers, Signal, RefreshCw, Camera, Download
} from 'lucide-react';
import apiClient from '../api/client';

const statusColors = {
  pending: 'rgb(234, 179, 8)',
  processing: 'rgb(59, 130, 246)',
  completed: 'rgb(34, 197, 94)',
  failed: 'rgb(239, 68, 68)',
};

const phaseLabels = {
  EXTRACT: 'Text Extraction',
  UNITISE: 'Unitisation',
  SIGNALS: 'Signal Extraction',
  SILOS: 'Silo Classification',
  TTP_MAP: 'TTP Mapping',
  PATTERNS: 'Pattern Detection',
};

export default function DocumentDetailPage() {
  const { docId } = useParams();
  const [document, setDocument] = useState(null);
  const [status, setStatus] = useState(null);
  const [signals, setSignals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [snapshots, setSnapshots] = useState([]);
  const [creatingSnapshot, setCreatingSnapshot] = useState(false);
  const [snapshotResult, setSnapshotResult] = useState(null);

  const fetchData = async () => {
    try {
      setError(null);

      // Fetch document details
      const docData = await apiClient.getDocument(docId);
      setDocument(docData);

      // Fetch processing status
      const statusData = await apiClient.getDocumentStatus(docId);
      setStatus(statusData);

      // Fetch signals for this document
      const signalData = await apiClient.searchSignals({ doc_id: docId, page_size: 50 });
      setSignals(signalData.results || []);

      // Fetch snapshots for this document
      try {
        const snapshotData = await apiClient.getSnapshots(docId);
        setSnapshots(snapshotData || []);
      } catch (e) {
        // Snapshots may not exist yet
        console.log('No snapshots available');
      }

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [docId]);

  const handleRefresh = () => {
    setRefreshing(true);
    fetchData();
  };

  const handleCreateSnapshot = async () => {
    setCreatingSnapshot(true);
    setSnapshotResult(null);
    try {
      const result = await apiClient.createSnapshot(docId);
      setSnapshotResult({ success: true, data: result });
      // Refresh snapshots list
      const snapshotData = await apiClient.getSnapshots(docId);
      setSnapshots(snapshotData || []);
    } catch (err) {
      setSnapshotResult({ success: false, error: err.message });
    } finally {
      setCreatingSnapshot(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2" style={{ borderColor: 'rgb(139, 92, 246)' }} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 rounded-lg text-center" style={{ backgroundColor: 'rgb(31, 41, 55)' }}>
        <AlertTriangle size={48} className="mx-auto mb-4" style={{ color: 'rgb(239, 68, 68)' }} />
        <p style={{ color: 'rgb(243, 244, 246)' }}>Failed to load document: {error}</p>
        <button
          onClick={fetchData}
          className="mt-4 px-4 py-2 rounded-lg"
          style={{ backgroundColor: 'rgb(139, 92, 246)', color: 'white' }}
        >
          Retry
        </button>
      </div>
    );
  }

  const currentPhase = status?.current_phase || 'UNKNOWN';
  const isComplete = status?.is_complete;
  const overallStatus = isComplete ? 'completed' : (status?.processing_runs?.some(r => !r.success && r.finished_at) ? 'failed' : 'processing');

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <FileText size={32} style={{ color: 'rgb(139, 92, 246)' }} />
          <div>
            <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
              Document #{docId}
            </h1>
            <p style={{ color: 'rgb(156, 163, 175)' }}>
              {document?.external_ref || document?.intel_type || 'Uploaded Document'}
            </p>
          </div>
        </div>
        <button
          onClick={handleRefresh}
          disabled={refreshing}
          className="flex items-center gap-2 px-4 py-2 rounded-lg"
          style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(243, 244, 246)' }}
        >
          <RefreshCw size={16} className={refreshing ? 'animate-spin' : ''} />
          Refresh
        </button>
      </div>

      {/* Document Info */}
      <div
        className="rounded-lg p-6"
        style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
      >
        <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
          Document Information
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Intel Type</p>
            <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
              {document?.intel_type || 'N/A'}
            </p>
          </div>
          <div>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Document Type</p>
            <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
              {document?.doc_type || 'N/A'}
            </p>
          </div>
          <div>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Jurisdiction</p>
            <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
              {document?.jurisdiction || 'N/A'}
            </p>
          </div>
          <div>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Quality</p>
            <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
              {document?.quality || 'N/A'}
            </p>
          </div>
          <div>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Source</p>
            <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
              {document?.source_org || 'N/A'}
            </p>
          </div>
          <div>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Received</p>
            <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
              {document?.received_at ? new Date(document.received_at).toLocaleString() : 'N/A'}
            </p>
          </div>
          <div>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Content Hash</p>
            <p className="font-mono text-xs truncate" style={{ color: 'rgb(156, 163, 175)' }}>
              {document?.hash?.substring(0, 16) || 'N/A'}...
            </p>
          </div>
          <div>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Status</p>
            <span
              className="inline-flex items-center gap-1 px-2 py-1 rounded text-xs font-medium"
              style={{ backgroundColor: statusColors[overallStatus] + '20', color: statusColors[overallStatus] }}
            >
              {overallStatus === 'completed' && <CheckCircle size={12} />}
              {overallStatus === 'failed' && <XCircle size={12} />}
              {overallStatus === 'processing' && <Clock size={12} />}
              {overallStatus.charAt(0).toUpperCase() + overallStatus.slice(1)}
            </span>
          </div>
        </div>
      </div>

      {/* Processing Pipeline */}
      <div
        className="rounded-lg p-6"
        style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
      >
        <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
          Processing Pipeline
        </h2>
        <div className="space-y-3">
          {status?.processing_runs?.map((run, idx) => (
            <div
              key={idx}
              className="flex items-center gap-4 p-3 rounded-lg"
              style={{ backgroundColor: 'rgb(17, 24, 39)' }}
            >
              <div className="w-24 shrink-0">
                <span className="text-sm font-medium" style={{ color: 'rgb(156, 163, 175)' }}>
                  {phaseLabels[run.phase] || run.phase}
                </span>
              </div>
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  {run.success === true && <CheckCircle size={16} style={{ color: 'rgb(34, 197, 94)' }} />}
                  {run.success === false && <XCircle size={16} style={{ color: 'rgb(239, 68, 68)' }} />}
                  {run.success === null && !run.finished_at && <Clock size={16} style={{ color: 'rgb(234, 179, 8)' }} />}
                  <span className="text-sm" style={{ color: 'rgb(243, 244, 246)' }}>
                    {run.tool_name || 'pending'}
                  </span>
                </div>
                {run.error_message && (
                  <p className="text-xs mt-1" style={{ color: 'rgb(239, 68, 68)' }}>
                    {run.error_message}
                  </p>
                )}
              </div>
              <div className="text-right">
                {run.finished_at && (
                  <span className="text-xs" style={{ color: 'rgb(107, 114, 128)' }}>
                    {new Date(run.finished_at).toLocaleTimeString()}
                  </span>
                )}
              </div>
            </div>
          ))}
          {(!status?.processing_runs || status.processing_runs.length === 0) && (
            <p style={{ color: 'rgb(156, 163, 175)' }}>No processing runs yet</p>
          )}
        </div>
      </div>

      {/* Counts */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div
          className="rounded-lg p-4 text-center"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <Layers size={24} className="mx-auto mb-2" style={{ color: 'rgb(59, 130, 246)' }} />
          <p className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            {status?.counts?.chunks || 0}
          </p>
          <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Chunks</p>
        </div>
        <div
          className="rounded-lg p-4 text-center"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <Activity size={24} className="mx-auto mb-2" style={{ color: 'rgb(139, 92, 246)' }} />
          <p className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            {status?.counts?.event_units || 0}
          </p>
          <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Event Units</p>
        </div>
        <div
          className="rounded-lg p-4 text-center"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <Signal size={24} className="mx-auto mb-2" style={{ color: 'rgb(34, 197, 94)' }} />
          <p className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            {signals.length}
          </p>
          <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Signals</p>
        </div>
        <div
          className="rounded-lg p-4 text-center"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <FileText size={24} className="mx-auto mb-2" style={{ color: 'rgb(249, 115, 22)' }} />
          <p className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            {status?.counts?.patterns || 0}
          </p>
          <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Patterns</p>
        </div>
      </div>

      {/* Signals List */}
      {signals.length > 0 && (
        <div
          className="rounded-lg overflow-hidden"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <div className="px-6 py-4" style={{ borderBottom: '1px solid rgb(55, 65, 81)' }}>
            <h2 className="text-lg font-semibold" style={{ color: 'rgb(243, 244, 246)' }}>
              Signals ({signals.length})
            </h2>
          </div>
          <div className="divide-y" style={{ borderColor: 'rgb(55, 65, 81)' }}>
            {signals.map((signal, idx) => (
              <Link
                key={signal.external_id}
                to={`/signals/${signal.external_id}`}
                className="block px-6 py-4 hover:bg-gray-800/50 transition-colors"
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1 min-w-0">
                    <p className="font-medium truncate" style={{ color: 'rgb(243, 244, 246)' }}>
                      {signal.content_snippet}
                    </p>
                    <div className="flex items-center gap-2 mt-1">
                      {signal.harm_domains?.map(domain => (
                        <span
                          key={domain}
                          className="text-xs px-2 py-0.5 rounded"
                          style={{ backgroundColor: 'rgb(239, 68, 68)', color: 'white' }}
                        >
                          {domain}
                        </span>
                      ))}
                      {signal.silo_codes?.map(silo => (
                        <span
                          key={silo}
                          className="text-xs px-2 py-0.5 rounded"
                          style={{ backgroundColor: 'rgb(59, 130, 246)', color: 'white' }}
                        >
                          {silo}
                        </span>
                      ))}
                    </div>
                  </div>
                  <ChevronRight size={20} style={{ color: 'rgb(107, 114, 128)' }} />
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}

      {/* Forensic Snapshots */}
      <div
        className="rounded-lg overflow-hidden"
        style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
      >
        <div className="px-6 py-4 flex items-center justify-between" style={{ borderBottom: '1px solid rgb(55, 65, 81)' }}>
          <div className="flex items-center gap-2">
            <Camera size={20} style={{ color: 'rgb(139, 92, 246)' }} />
            <h2 className="text-lg font-semibold" style={{ color: 'rgb(243, 244, 246)' }}>
              Forensic Snapshots
            </h2>
          </div>
          <button
            onClick={handleCreateSnapshot}
            disabled={creatingSnapshot || signals.length === 0}
            className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium disabled:opacity-50"
            style={{ backgroundColor: 'rgb(139, 92, 246)', color: 'white' }}
          >
            {creatingSnapshot ? (
              <>
                <RefreshCw size={14} className="animate-spin" />
                Creating...
              </>
            ) : (
              <>
                <Camera size={14} />
                Create Snapshot
              </>
            )}
          </button>
        </div>

        {/* Snapshot result message */}
        {snapshotResult && (
          <div
            className="mx-6 mt-4 p-3 rounded-lg text-sm"
            style={{
              backgroundColor: snapshotResult.success ? 'rgba(34, 197, 94, 0.1)' : 'rgba(239, 68, 68, 0.1)',
              border: `1px solid ${snapshotResult.success ? 'rgb(34, 197, 94)' : 'rgb(239, 68, 68)'}`,
              color: snapshotResult.success ? 'rgb(34, 197, 94)' : 'rgb(239, 68, 68)'
            }}
          >
            {snapshotResult.success
              ? `Snapshot created successfully! ID: ${snapshotResult.data?.output_id} (${snapshotResult.data?.signal_count} signals)`
              : `Failed: ${snapshotResult.error}`
            }
          </div>
        )}

        {/* Existing snapshots */}
        <div className="p-4">
          {snapshots.length > 0 ? (
            <div className="space-y-2">
              {snapshots.map((snap) => (
                <div
                  key={snap.output_id}
                  className="flex items-center justify-between p-3 rounded-lg"
                  style={{ backgroundColor: 'rgb(17, 24, 39)' }}
                >
                  <div>
                    <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                      Snapshot #{snap.output_id}
                    </p>
                    <p className="text-xs" style={{ color: 'rgb(107, 114, 128)' }}>
                      {snap.audience_type} • {snap.signal_count} signals • {snap.snapshot_time ? new Date(snap.snapshot_time).toLocaleString() : 'N/A'}
                    </p>
                  </div>
                  <Download size={16} style={{ color: 'rgb(156, 163, 175)' }} />
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-center py-4" style={{ color: 'rgb(107, 114, 128)' }}>
              No snapshots yet. Create one to capture the current state of all signals.
            </p>
          )}
        </div>
      </div>

      {/* Custody Chain */}
      {status?.custody_chain?.length > 0 && (
        <div
          className="rounded-lg overflow-hidden"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <div className="px-6 py-4" style={{ borderBottom: '1px solid rgb(55, 65, 81)' }}>
            <h2 className="text-lg font-semibold" style={{ color: 'rgb(243, 244, 246)' }}>
              Chain of Custody
            </h2>
          </div>
          <div className="p-4 space-y-2">
            {status.custody_chain.map((event, idx) => (
              <div key={idx} className="flex items-start gap-3 text-sm">
                <div className="w-20 shrink-0 text-right" style={{ color: 'rgb(107, 114, 128)' }}>
                  {new Date(event.created_at).toLocaleTimeString()}
                </div>
                <div
                  className="w-2 h-2 mt-1.5 rounded-full shrink-0"
                  style={{ backgroundColor: 'rgb(139, 92, 246)' }}
                />
                <div>
                  <span className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                    {event.event_type}
                  </span>
                  {event.event_details && (
                    <p style={{ color: 'rgb(156, 163, 175)' }}>{event.event_details}</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
