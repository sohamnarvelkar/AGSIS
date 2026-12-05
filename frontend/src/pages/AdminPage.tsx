import React, { useEffect, useState } from 'react';
import {
  Database, RefreshCw, Plus, CheckCircle, AlertTriangle,
  Trash2, FileUp, Globe, Search, Shield, ExternalLink
} from 'lucide-react';
import Navbar from '../components/Navbar';
import { adminAPI } from '../services/api';

export default function AdminPage() {
  const [schemes, setSchemes] = useState<any[]>([]);
  const [kbStatus, setKbStatus] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [actionMsg, setActionMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  // Add Scheme Form
  const [showAdd, setShowAdd] = useState(false);
  const [newScheme, setNewScheme] = useState({
    scheme_name: '',
    department: '',
    category: 'education',
    jurisdiction: 'state',
    applicable_state: 'maharashtra',
    description: '',
    benefits: '',
    eligibility_summary: '',
    official_portal_url: '',
    official_source_url: '',
  });

  // PDF / URL Ingestion
  const [ingestSchemeId, setIngestSchemeId] = useState('');
  const [pdfFile, setPdfFile] = useState<File | null>(null);
  const [ingestUrl, setIngestUrl] = useState('');

  // RAG Query Tester
  const [ragQuery, setRagQuery] = useState('scholarship for undergraduate student in Maharashtra');
  const [ragCategory, setRagCategory] = useState('');
  const [ragResult, setRagResult] = useState<any>(null);
  const [ragLoading, setRagLoading] = useState(false);

  const loadData = async () => {
    setLoading(true);
    try {
      const [sRes, kRes] = await Promise.all([
        adminAPI.listSchemes(),
        adminAPI.kbStatus(),
      ]);
      const items = sRes.data.items || [];
      setSchemes(items);
      if (items.length > 0 && !ingestSchemeId) {
        setIngestSchemeId(items[0].id);
      }
      setKbStatus(kRes.data);
    } catch (e: any) {
      setErrorMsg(e.response?.data?.detail || 'Failed to load admin data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleRebuildIndex = async () => {
    setActionMsg('');
    setErrorMsg('');
    try {
      const res = await adminAPI.rebuildIndex(true);
      setActionMsg(`Rebuilt ChromaDB index: ${res.data.indexed_schemes}/${res.data.total_schemes} schemes (${res.data.total_chunks} chunks).`);
      await loadData();
    } catch (e: any) {
      setErrorMsg(e.response?.data?.detail || 'Rebuild failed');
    }
  };

  const handleVerify = async (id: string) => {
    try {
      await adminAPI.verifyScheme(id);
      setActionMsg(`Marked ${id} as VERIFIED and refreshed timestamp.`);
      await loadData();
    } catch (e: any) {
      setErrorMsg(e.response?.data?.detail || 'Verification failed');
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await adminAPI.deleteScheme(id);
      setActionMsg(`Deleted scheme ${id} from DB and ChromaDB.`);
      await loadData();
    } catch (e: any) {
      setErrorMsg(e.response?.data?.detail || 'Delete failed');
    }
  };

  const handleCreateScheme = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg('');
    try {
      await adminAPI.createScheme(newScheme);
      setShowAdd(false);
      setNewScheme({
        scheme_name: '', department: '', category: 'education', jurisdiction: 'state',
        applicable_state: 'maharashtra', description: '', benefits: '',
        eligibility_summary: '', official_portal_url: '', official_source_url: '',
      });
      setActionMsg('Added new scheme to DB and indexed into ChromaDB.');
      await loadData();
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || 'Failed to add scheme');
    }
  };

  const handleUploadPdf = async () => {
    if (!pdfFile || !ingestSchemeId) return;
    setErrorMsg('');
    try {
      const res = await adminAPI.uploadPdf(ingestSchemeId, pdfFile);
      setActionMsg(`PDF ingested: ${res.data.page_count} pages, ${res.data.chunks_indexed} chunks indexed.`);
      setPdfFile(null);
      await loadData();
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || 'PDF ingestion failed');
    }
  };

  const handleIngestUrl = async () => {
    if (!ingestUrl || !ingestSchemeId) return;
    setErrorMsg('');
    try {
      const res = await adminAPI.ingestUrl(ingestSchemeId, ingestUrl);
      setActionMsg(`URL ingested: ${res.data.chunks_indexed} chunks indexed.`);
      setIngestUrl('');
      await loadData();
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || 'URL ingestion failed');
    }
  };

  const handleRagQuery = async (e: React.FormEvent) => {
    e.preventDefault();
    setRagLoading(true);
    setErrorMsg('');
    try {
      const res = await adminAPI.queryRag({
        query: ragQuery,
        category: ragCategory || undefined,
        state: 'maharashtra',
        top_k: 4,
      });
      setRagResult(res.data);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || 'RAG query failed');
    } finally {
      setRagLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      <Navbar />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
          <div>
            <h1 className="text-3xl font-bold text-navy-900 flex items-center gap-3">
              <Database className="w-8 h-8 text-teal-600" />
              Scheme Knowledge Base & RAG Admin
            </h1>
            <p className="text-gray-500 text-sm mt-1">
              Manage verified Maharashtra & Central schemes, ingest official PDFs/URLs, track source freshness, and rebuild ChromaDB indexes.
            </p>
          </div>
          <div className="flex gap-2">
            <button onClick={() => setShowAdd(!showAdd)} className="btn-teal text-sm py-2.5">
              <Plus className="w-4 h-4" /> Add Scheme
            </button>
            <button onClick={handleRebuildIndex} className="btn-primary text-sm py-2.5">
              <RefreshCw className="w-4 h-4" /> Rebuild Vector Index
            </button>
          </div>
        </div>

        {actionMsg && (
          <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-xl text-green-800 text-sm flex items-center gap-2">
            <CheckCircle className="w-4 h-4 flex-shrink-0" /> {actionMsg}
          </div>
        )}
        {errorMsg && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-xl text-red-800 text-sm flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 flex-shrink-0" /> {errorMsg}
          </div>
        )}

        {/* Status Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <div className="card p-4">
            <div className="text-xs text-gray-500">DB Schemes</div>
            <div className="text-2xl font-bold text-navy-900">{kbStatus?.database_schemes ?? schemes.length}</div>
          </div>
          <div className="card p-4">
            <div className="text-xs text-gray-500">ChromaDB Vector Chunks</div>
            <div className="text-2xl font-bold text-teal-700">{kbStatus?.document_count ?? 0}</div>
          </div>
          <div className="card p-4">
            <div className="text-xs text-gray-500">Collection Status</div>
            <div className="text-lg font-bold text-green-700 capitalize">{kbStatus?.status || 'loading'}</div>
          </div>
          <div className="card p-4">
            <div className="text-xs text-gray-500">Stale (&gt;180d / Unchecked)</div>
            <div className="text-2xl font-bold text-saffron-600">{kbStatus?.stale_scheme_count ?? 0}</div>
          </div>
        </div>

        {/* Add Scheme Modal/Panel */}
        {showAdd && (
          <form onSubmit={handleCreateScheme} className="card mb-6 space-y-4 border-2 border-teal-200">
            <h2 className="text-lg font-bold text-navy-900">Add New Verified Scheme</h2>
            <div className="grid md:grid-cols-2 gap-4">
              <input required placeholder="Scheme Name *" value={newScheme.scheme_name} onChange={e => setNewScheme({ ...newScheme, scheme_name: e.target.value })} className="input" />
              <input placeholder="Department" value={newScheme.department} onChange={e => setNewScheme({ ...newScheme, department: e.target.value })} className="input" />
              <select value={newScheme.category} onChange={e => setNewScheme({ ...newScheme, category: e.target.value })} className="input">
                <option value="education">Education</option>
                <option value="agriculture">Agriculture</option>
                <option value="healthcare">Healthcare</option>
                <option value="women_empowerment">Women Empowerment</option>
                <option value="housing">Housing</option>
                <option value="skill_development">Skill Development</option>
                <option value="social_security">Social Security</option>
              </select>
              <select value={newScheme.jurisdiction} onChange={e => setNewScheme({ ...newScheme, jurisdiction: e.target.value })} className="input">
                <option value="state">State (Maharashtra)</option>
                <option value="central">Central</option>
              </select>
              <input placeholder="Official Portal URL (e.g. https://mahadbt.maharashtra.gov.in)" value={newScheme.official_portal_url} onChange={e => setNewScheme({ ...newScheme, official_portal_url: e.target.value })} className="input" />
              <input placeholder="Official Source URL" value={newScheme.official_source_url} onChange={e => setNewScheme({ ...newScheme, official_source_url: e.target.value })} className="input" />
            </div>
            <textarea placeholder="Description" value={newScheme.description} onChange={e => setNewScheme({ ...newScheme, description: e.target.value })} className="input" rows={2} />
            <textarea placeholder="Eligibility Summary" value={newScheme.eligibility_summary} onChange={e => setNewScheme({ ...newScheme, eligibility_summary: e.target.value })} className="input" rows={2} />
            <div className="flex gap-2">
              <button type="submit" className="btn-primary text-sm py-2">Save & Index</button>
              <button type="button" onClick={() => setShowAdd(false)} className="btn-secondary text-sm py-2">Cancel</button>
            </div>
          </form>
        )}

        {/* Official PDF & URL Ingestion */}
        <div className="grid md:grid-cols-2 gap-6 mb-6">
          <div className="card">
            <h3 className="font-bold text-navy-900 mb-3 flex items-center gap-2">
              <FileUp className="w-5 h-5 text-navy-700" /> Ingest Official PDF Guideline
            </h3>
            <div className="space-y-3">
              <select value={ingestSchemeId} onChange={e => setIngestSchemeId(e.target.value)} className="input text-sm">
                {schemes.map(s => <option key={s.id} value={s.id}>{s.scheme_name}</option>)}
              </select>
              <input type="file" accept=".pdf" onChange={e => setPdfFile(e.target.files?.[0] || null)} className="text-sm text-gray-600" />
              <button onClick={handleUploadPdf} disabled={!pdfFile} className="btn-primary text-sm py-2">
                Extract, Chunk & Index PDF
              </button>
            </div>
          </div>

          <div className="card">
            <h3 className="font-bold text-navy-900 mb-3 flex items-center gap-2">
              <Globe className="w-5 h-5 text-teal-600" /> Ingest Official Government URL
            </h3>
            <div className="space-y-3">
              <select value={ingestSchemeId} onChange={e => setIngestSchemeId(e.target.value)} className="input text-sm">
                {schemes.map(s => <option key={s.id} value={s.id}>{s.scheme_name}</option>)}
              </select>
              <input placeholder="https://mahadbt.maharashtra.gov.in/..." value={ingestUrl} onChange={e => setIngestUrl(e.target.value)} className="input text-sm" />
              <button onClick={handleIngestUrl} disabled={!ingestUrl} className="btn-teal text-sm py-2">
                Fetch, Clean & Index Official URL
              </button>
            </div>
          </div>
        </div>

        {/* RAG Retrieval Tester */}
        <div className="card mb-6">
          <h3 className="font-bold text-navy-900 mb-3 flex items-center gap-2">
            <Search className="w-5 h-5 text-navy-700" /> Semantic RAG Retrieval & Evidence Verification Tester
          </h3>
          <form onSubmit={handleRagQuery} className="flex flex-wrap gap-2 mb-4">
            <input value={ragQuery} onChange={e => setRagQuery(e.target.value)} className="input flex-1 text-sm" placeholder="Ask a question..." />
            <select value={ragCategory} onChange={e => setRagCategory(e.target.value)} className="input w-auto text-sm">
              <option value="">All Categories</option>
              <option value="education">Education</option>
              <option value="agriculture">Agriculture</option>
              <option value="healthcare">Healthcare</option>
              <option value="women_empowerment">Women Empowerment</option>
            </select>
            <button type="submit" disabled={ragLoading} className="btn-primary text-sm py-2">
              {ragLoading ? 'Retrieving...' : 'Run RAG Query'}
            </button>
          </form>

          {ragResult && (
            <div className="space-y-3">
              <div className="p-4 bg-blue-50 border border-blue-200 rounded-xl text-sm text-navy-900 whitespace-pre-wrap">
                {ragResult.answer}
              </div>
              <div className="grid md:grid-cols-2 gap-3">
                {ragResult.retrieved_chunks?.map((c: any, idx: number) => (
                  <div key={idx} className="p-3 bg-gray-50 border border-gray-200 rounded-xl text-xs">
                    <div className="flex justify-between items-center mb-1">
                      <span className="font-bold text-navy-900">{c.scheme_id} ({c.section})</span>
                      <span className="badge-teal">Score: {c.relevance_score}</span>
                    </div>
                    <p className="text-gray-600 line-clamp-3 mb-2">{c.excerpt}</p>
                    <div className="flex items-center justify-between text-gray-500">
                      <span>{c.is_official_source ? '✓ Official Domain' : '⚠ Unverified Domain'}</span>
                      <span>{c.is_fresh ? 'Fresh' : '⚠ Stale'}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Schemes Management Table */}
        <div className="card overflow-x-auto">
          <h3 className="font-bold text-navy-900 mb-4">Stored Scheme Records ({schemes.length})</h3>
          {loading ? (
            <p className="text-sm text-gray-500">Loading schemes...</p>
          ) : (
            <table className="w-full text-sm text-left">
              <thead>
                <tr className="border-b border-gray-200 text-xs text-gray-500 uppercase">
                  <th className="py-2 pr-3">Scheme</th>
                  <th className="py-2 pr-3">Category</th>
                  <th className="py-2 pr-3">Source</th>
                  <th className="py-2 pr-3">Freshness</th>
                  <th className="py-2 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {schemes.map(s => (
                  <tr key={s.id}>
                    <td className="py-3 pr-3">
                      <div className="font-semibold text-navy-900">{s.scheme_name}</div>
                      <div className="text-xs text-gray-400">{s.id}</div>
                    </td>
                    <td className="py-3 pr-3 capitalize">{s.category?.replace(/_/g, ' ')}</td>
                    <td className="py-3 pr-3">
                      {s.official_source_url ? (
                        <a href={s.official_source_url} target="_blank" rel="noreferrer" className="text-teal-600 hover:underline inline-flex items-center gap-1 text-xs">
                          Official <ExternalLink className="w-3 h-3" />
                        </a>
                      ) : <span className="text-xs text-gray-400">None</span>}
                    </td>
                    <td className="py-3 pr-3">
                      {s.is_fresh ? (
                        <span className="badge-green">Fresh ({s.days_since_verified}d)</span>
                      ) : (
                        <span className="badge-yellow">Stale / Unchecked</span>
                      )}
                    </td>
                    <td className="py-3 text-right space-x-2">
                      <button onClick={() => handleVerify(s.id)} className="text-xs text-teal-700 hover:underline font-medium inline-flex items-center gap-1">
                        <Shield className="w-3.5 h-3.5" /> Verify
                      </button>
                      <button onClick={() => handleDelete(s.id)} className="text-xs text-red-600 hover:underline font-medium inline-flex items-center gap-1">
                        <Trash2 className="w-3.5 h-3.5" /> Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}
