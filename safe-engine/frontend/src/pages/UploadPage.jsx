/**
 * Upload Page
 * Multi-file upload with drag-and-drop support
 */

import { useState, useRef, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Upload, FileText, X, AlertTriangle, CheckCircle, Loader, ExternalLink } from 'lucide-react';
import apiClient from '../api/client';

const allowedTypes = [
  { ext: '.pdf', mime: 'application/pdf', label: 'PDF Documents' },
  { ext: '.txt', mime: 'text/plain', label: 'Text Files' },
  { ext: '.csv', mime: 'text/csv', label: 'CSV Data' },
  { ext: '.json', mime: 'application/json', label: 'JSON Data' },
  { ext: '.docx', mime: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', label: 'Word Documents' },
];

const intelTypes = [
  { value: 'research', label: 'Research/Academic' },
  { value: 'social', label: 'Social Media/News' },
  { value: 'threat', label: 'Threat Intelligence' },
  { value: 'technology', label: 'Technology Abuse' },
];

const docTypes = [
  { value: '', label: 'Auto-detect' },
  { value: 'coronial_report', label: 'Coronial Report' },
  { value: 'court_judgement', label: 'Court Judgement' },
  { value: 'research_paper', label: 'Research Paper' },
  { value: 'policy_document', label: 'Policy Document' },
  { value: 'case_study', label: 'Case Study' },
  { value: 'news_article', label: 'News Article' },
];

export default function UploadPage() {
  const [files, setFiles] = useState([]);
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [intelType, setIntelType] = useState('research');
  const [docType, setDocType] = useState('');
  const [sourceOrg, setSourceOrg] = useState('');
  const fileInputRef = useRef(null);

  const handleDragOver = useCallback((e) => {
    e.preventDefault();
    setDragOver(true);
  }, []);

  const handleDragLeave = useCallback((e) => {
    e.preventDefault();
    setDragOver(false);
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setDragOver(false);
    const droppedFiles = Array.from(e.dataTransfer.files);
    addFiles(droppedFiles);
  }, []);

  const handleFileSelect = (e) => {
    const selectedFiles = Array.from(e.target.files);
    addFiles(selectedFiles);
  };

  const addFiles = (newFiles) => {
    const validFiles = newFiles.map(file => ({
      file,
      id: Math.random().toString(36).substr(2, 9),
      name: file.name,
      size: file.size,
      type: file.type,
      status: 'pending',
      error: null,
      docId: null,  // Will be set after successful upload
    }));
    setFiles(prev => [...prev, ...validFiles]);
  };

  const removeFile = (id) => {
    setFiles(prev => prev.filter(f => f.id !== id));
  };

  const uploadFiles = async () => {
    if (files.length === 0) return;

    setUploading(true);

    for (let i = 0; i < files.length; i++) {
      const fileItem = files[i];
      if (fileItem.status === 'success') continue;

      setFiles(prev => prev.map(f =>
        f.id === fileItem.id ? { ...f, status: 'uploading' } : f
      ));

      try {
        // Upload file directly using the new ingest API
        const result = await apiClient.uploadFile(fileItem.file, intelType, {
          doc_type: docType || undefined,
          source_org: sourceOrg || undefined,
        });

        setFiles(prev => prev.map(f =>
          f.id === fileItem.id ? { ...f, status: 'success', docId: result.doc_id } : f
        ));
      } catch (err) {
        setFiles(prev => prev.map(f =>
          f.id === fileItem.id ? { ...f, status: 'error', error: err.message } : f
        ));
      }
    }

    setUploading(false);
  };

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const pendingCount = files.filter(f => f.status === 'pending').length;
  const successCount = files.filter(f => f.status === 'success').length;
  const errorCount = files.filter(f => f.status === 'error').length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>Upload Files</h1>
        <p style={{ color: 'rgb(156, 163, 175)' }}>
          Upload documents for processing through the SAFE pipeline
        </p>
      </div>

      {/* Upload Options */}
      <div className="grid grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium mb-2" style={{ color: 'rgb(156, 163, 175)' }}>
            Intel Type
          </label>
          <select
            value={intelType}
            onChange={(e) => setIntelType(e.target.value)}
            className="w-full px-4 py-3 rounded-lg text-sm"
            style={{
              backgroundColor: 'rgb(31, 41, 55)',
              border: '1px solid rgb(55, 65, 81)',
              color: 'rgb(243, 244, 246)'
            }}
          >
            {intelTypes.map(type => (
              <option key={type.value} value={type.value}>{type.label}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium mb-2" style={{ color: 'rgb(156, 163, 175)' }}>
            Document Type
          </label>
          <select
            value={docType}
            onChange={(e) => setDocType(e.target.value)}
            className="w-full px-4 py-3 rounded-lg text-sm"
            style={{
              backgroundColor: 'rgb(31, 41, 55)',
              border: '1px solid rgb(55, 65, 81)',
              color: 'rgb(243, 244, 246)'
            }}
          >
            {docTypes.map(type => (
              <option key={type.value} value={type.value}>{type.label}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium mb-2" style={{ color: 'rgb(156, 163, 175)' }}>
            Source Organization
          </label>
          <input
            type="text"
            value={sourceOrg}
            onChange={(e) => setSourceOrg(e.target.value)}
            placeholder="e.g., University of NSW"
            className="w-full px-4 py-3 rounded-lg text-sm"
            style={{
              backgroundColor: 'rgb(31, 41, 55)',
              border: '1px solid rgb(55, 65, 81)',
              color: 'rgb(243, 244, 246)'
            }}
          />
        </div>
      </div>

      {/* Drop Zone */}
      <div
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors cursor-pointer ${
          dragOver ? 'border-purple-500 bg-purple-500/10' : ''
        }`}
        style={{
          backgroundColor: dragOver ? 'rgba(139, 92, 246, 0.1)' : 'rgb(31, 41, 55)',
          borderColor: dragOver ? 'rgb(139, 92, 246)' : 'rgb(55, 65, 81)'
        }}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          onChange={handleFileSelect}
          className="hidden"
          accept=".pdf,.txt,.csv,.json,.docx"
        />
        <Upload size={48} style={{ color: dragOver ? 'rgb(139, 92, 246)' : 'rgb(75, 85, 99)' }} className="mx-auto mb-4" />
        <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
          Drop files here or click to browse
        </p>
        <p className="text-sm mt-2" style={{ color: 'rgb(156, 163, 175)' }}>
          Supported: PDF, TXT, CSV, JSON, DOCX
        </p>
      </div>

      {/* File List */}
      {files.length > 0 && (
        <div
          className="rounded-lg overflow-hidden"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          {/* Summary Bar */}
          <div className="px-4 py-3 flex items-center justify-between" style={{ borderBottom: '1px solid rgb(55, 65, 81)' }}>
            <div className="flex items-center gap-4 text-sm">
              <span style={{ color: 'rgb(243, 244, 246)' }}>{files.length} files</span>
              {successCount > 0 && (
                <span className="flex items-center gap-1" style={{ color: 'rgb(74, 222, 128)' }}>
                  <CheckCircle size={14} />
                  {successCount} uploaded
                </span>
              )}
              {errorCount > 0 && (
                <span className="flex items-center gap-1" style={{ color: 'rgb(248, 113, 113)' }}>
                  <AlertTriangle size={14} />
                  {errorCount} failed
                </span>
              )}
            </div>
            <button
              onClick={uploadFiles}
              disabled={uploading || pendingCount === 0}
              className="px-4 py-2 rounded-lg text-sm font-medium disabled:opacity-50"
              style={{ backgroundColor: 'rgb(139, 92, 246)', color: 'white' }}
            >
              {uploading ? 'Processing...' : `Upload ${pendingCount} files`}
            </button>
          </div>

          {/* File Items */}
          <div className="divide-y" style={{ borderColor: 'rgb(55, 65, 81)' }}>
            {files.map((fileItem) => (
              <div key={fileItem.id} className="px-4 py-3 flex items-center gap-4">
                <FileText size={20} style={{ color: 'rgb(156, 163, 175)' }} />
                <div className="flex-1 min-w-0">
                  <p className="font-medium truncate" style={{ color: 'rgb(243, 244, 246)' }}>
                    {fileItem.name}
                  </p>
                  <p className="text-xs" style={{ color: 'rgb(107, 114, 128)' }}>
                    {formatFileSize(fileItem.size)}
                  </p>
                </div>

                {/* Status */}
                {fileItem.status === 'pending' && (
                  <span className="text-xs" style={{ color: 'rgb(156, 163, 175)' }}>Pending</span>
                )}
                {fileItem.status === 'uploading' && (
                  <Loader size={16} className="animate-spin" style={{ color: 'rgb(139, 92, 246)' }} />
                )}
                {fileItem.status === 'success' && (
                  <div className="flex items-center gap-2">
                    <CheckCircle size={16} style={{ color: 'rgb(74, 222, 128)' }} />
                    {fileItem.docId && (
                      <Link
                        to={`/documents/${fileItem.docId}`}
                        className="text-xs flex items-center gap-1 hover:underline"
                        style={{ color: 'rgb(96, 165, 250)' }}
                      >
                        View <ExternalLink size={12} />
                      </Link>
                    )}
                  </div>
                )}
                {fileItem.status === 'error' && (
                  <div className="flex items-center gap-2">
                    <AlertTriangle size={16} style={{ color: 'rgb(248, 113, 113)' }} />
                    <span className="text-xs" style={{ color: 'rgb(248, 113, 113)' }}>
                      {fileItem.error}
                    </span>
                  </div>
                )}

                {/* Remove Button */}
                {fileItem.status !== 'uploading' && (
                  <button
                    onClick={() => removeFile(fileItem.id)}
                    className="p-1 rounded hover:bg-gray-700"
                    style={{ color: 'rgb(156, 163, 175)' }}
                  >
                    <X size={16} />
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Supported Formats */}
      <div
        className="rounded-lg p-4"
        style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
      >
        <h3 className="font-medium mb-3" style={{ color: 'rgb(243, 244, 246)' }}>
          Supported Formats
        </h3>
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-3">
          {allowedTypes.map((type) => (
            <div
              key={type.ext}
              className="px-3 py-2 rounded text-center text-sm"
              style={{ backgroundColor: 'rgb(17, 24, 39)' }}
            >
              <p className="font-medium" style={{ color: 'rgb(96, 165, 250)' }}>{type.ext}</p>
              <p className="text-xs" style={{ color: 'rgb(107, 114, 128)' }}>{type.label}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
