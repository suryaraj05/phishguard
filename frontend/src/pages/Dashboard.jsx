import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Shield, Search, AlertTriangle, CheckCircle, Loader2, ExternalLink, TrendingUp } from 'lucide-react';
import { analyzeUrl, getAnalytics, getHistory } from '../api';
import { useAuth } from '../context/AuthContext';

export default function Dashboard() {
  const { user } = useAuth();
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [recentHistory, setRecentHistory] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [analyticsRes, historyRes] = await Promise.all([
        getAnalytics(),
        getHistory(5)
      ]);
      setAnalytics(analyticsRes.data);
      setRecentHistory(historyRes.data.history || []);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
    }
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!url.trim()) return;

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const res = await analyzeUrl(url.trim());
      setResult(res.data);
      loadDashboardData(); // Refresh stats
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to analyze URL');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-8"
      >
        <h1 className="font-display text-3xl font-bold mb-2">
          Welcome back, <span className="gradient-text">{user?.name || 'User'}</span>
        </h1>
        <p className="text-gray-400">Analyze URLs and monitor your security</p>
      </motion.div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Total Scans', value: analytics?.total_analyzed || 0, icon: Search, color: 'accent' },
          { label: 'Phishing Detected', value: analytics?.phishing_detected || 0, icon: AlertTriangle, color: 'danger' },
          { label: 'Safe URLs', value: analytics?.legitimate_detected || 0, icon: CheckCircle, color: 'safe' },
          { label: 'Detection Rate', value: `${((analytics?.phishing_rate || 0) * 100).toFixed(1)}%`, icon: TrendingUp, color: 'accent' },
        ].map((stat, idx) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.1 }}
            className="card"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-400 text-sm">{stat.label}</p>
                <p className={`text-3xl font-display font-bold text-${stat.color}`}>{stat.value}</p>
              </div>
              <div className={`p-3 rounded-xl bg-${stat.color}/10`}>
                <stat.icon className={`w-6 h-6 text-${stat.color}`} />
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* URL Scanner */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="card mb-8"
      >
        <h2 className="font-display text-xl font-semibold mb-4">Quick Scan</h2>
        <form onSubmit={handleAnalyze} className="flex gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
            <input
              type="text"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="Enter URL to analyze..."
              className="input-field pl-12"
            />
          </div>
          <button
            type="submit"
            disabled={loading || !url.trim()}
            className="btn-primary flex items-center gap-2"
          >
            {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Shield className="w-5 h-5" />}
            <span>Scan</span>
          </button>
        </form>

        {error && (
          <div className="mt-4 p-4 rounded-xl bg-danger/10 border border-danger/20 text-danger">
            {error}
          </div>
        )}

        {result && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className={`mt-6 p-6 rounded-xl ${
              result.is_phishing ? 'bg-danger/10 border border-danger/30' : 'bg-safe/10 border border-safe/30'
            }`}
          >
            <div className="flex items-center gap-4">
              {result.is_phishing ? (
                <AlertTriangle className="w-10 h-10 text-danger" />
              ) : (
                <CheckCircle className="w-10 h-10 text-safe" />
              )}
              <div>
                <h3 className={`text-xl font-semibold ${result.is_phishing ? 'text-danger' : 'text-safe'}`}>
                  {result.is_phishing ? 'Phishing Detected!' : 'Website is Safe'}
                </h3>
                <p className="text-gray-400">Confidence: {(result.confidence * 100).toFixed(1)}%</p>
              </div>
              <div className={`ml-auto text-4xl font-display font-bold ${result.is_phishing ? 'text-danger' : 'text-safe'}`}>
                {(result.confidence * 100).toFixed(0)}%
              </div>
            </div>
          </motion.div>
        )}
      </motion.div>

      {/* Recent History */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="card"
      >
        <h2 className="font-display text-xl font-semibold mb-4">Recent Scans</h2>
        {recentHistory.length > 0 ? (
          <div className="space-y-3">
            {recentHistory.map((item, idx) => (
              <div
                key={idx}
                className="flex items-center gap-4 p-4 rounded-xl bg-midnight/50 hover:bg-midnight/70 transition-colors"
              >
                {item.is_phishing ? (
                  <AlertTriangle className="w-5 h-5 text-danger flex-shrink-0" />
                ) : (
                  <CheckCircle className="w-5 h-5 text-safe flex-shrink-0" />
                )}
                <div className="flex-1 min-w-0">
                  <p className="font-mono text-sm text-white truncate">{item.url}</p>
                  <p className="text-xs text-gray-500">
                    {new Date(item.analyzed_at).toLocaleString()}
                  </p>
                </div>
                <span className={`text-sm font-medium ${item.is_phishing ? 'text-danger' : 'text-safe'}`}>
                  {(item.confidence * 100).toFixed(0)}%
                </span>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-500 text-center py-8">No scans yet. Start by analyzing a URL above.</p>
        )}
      </motion.div>
    </div>
  );
}

