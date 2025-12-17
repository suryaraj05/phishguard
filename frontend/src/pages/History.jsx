import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, CheckCircle, Download, Search, Loader2 } from 'lucide-react';
import { getHistory, exportCSV } from '../api';

export default function History() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      const res = await getHistory(100);
      setHistory(res.data.history || []);
    } catch (err) {
      console.error('Failed to load history:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async () => {
    try {
      const res = await exportCSV();
      const blob = new Blob([res.data], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'phishing_analysis_history.csv';
      a.click();
    } catch (err) {
      console.error('Export failed:', err);
    }
  };

  const filteredHistory = history.filter((item) => {
    const matchesFilter =
      filter === 'all' ||
      (filter === 'phishing' && item.is_phishing) ||
      (filter === 'safe' && !item.is_phishing);
    const matchesSearch = item.url.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesFilter && matchesSearch;
  });

  if (loading) {
    return (
      <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center">
        <Loader2 className="w-8 h-8 text-accent animate-spin" />
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
          <div>
            <h1 className="font-display text-3xl font-bold">Scan History</h1>
            <p className="text-gray-400">{history.length} URLs analyzed</p>
          </div>
          <button onClick={handleExport} className="btn-secondary flex items-center gap-2 w-fit">
            <Download className="w-5 h-5" />
            <span>Export CSV</span>
          </button>
        </div>

        {/* Filters */}
        <div className="flex flex-col md:flex-row gap-4 mb-6">
          <div className="relative flex-1">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search URLs..."
              className="input-field pl-12"
            />
          </div>
          <div className="flex gap-2">
            {['all', 'phishing', 'safe'].map((f) => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={`px-4 py-2 rounded-lg capitalize transition-colors ${
                  filter === f
                    ? 'bg-accent text-midnight'
                    : 'bg-deep/50 text-gray-400 hover:text-white'
                }`}
              >
                {f}
              </button>
            ))}
          </div>
        </div>

        {/* History List */}
        <div className="card">
          {filteredHistory.length > 0 ? (
            <div className="space-y-3">
              {filteredHistory.map((item, idx) => (
                <motion.div
                  key={idx}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: idx * 0.02 }}
                  className={`p-4 rounded-xl border ${
                    item.is_phishing
                      ? 'bg-danger/5 border-danger/20'
                      : 'bg-safe/5 border-safe/20'
                  }`}
                >
                  <div className="flex items-center gap-4">
                    {item.is_phishing ? (
                      <AlertTriangle className="w-6 h-6 text-danger flex-shrink-0" />
                    ) : (
                      <CheckCircle className="w-6 h-6 text-safe flex-shrink-0" />
                    )}
                    <div className="flex-1 min-w-0">
                      <p className="font-mono text-sm text-white break-all">{item.url}</p>
                      <div className="flex items-center gap-4 mt-1 text-xs text-gray-500">
                        <span>{new Date(item.analyzed_at).toLocaleString()}</span>
                        <span className={item.is_phishing ? 'text-danger' : 'text-safe'}>
                          {item.prediction}
                        </span>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className={`text-2xl font-display font-bold ${
                        item.is_phishing ? 'text-danger' : 'text-safe'
                      }`}>
                        {(item.confidence * 100).toFixed(0)}%
                      </p>
                      <p className="text-xs text-gray-500">confidence</p>
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12">
              <p className="text-gray-500">No results found</p>
            </div>
          )}
        </div>
      </motion.div>
    </div>
  );
}

