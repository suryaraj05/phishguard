import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { Shield, AlertTriangle, CheckCircle, TrendingUp, Loader2 } from 'lucide-react';
import { getAnalytics, getModelInfo } from '../api';

export default function Analytics() {
  const [analytics, setAnalytics] = useState(null);
  const [modelInfo, setModelInfo] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [analyticsRes, modelRes] = await Promise.all([
        getAnalytics(),
        getModelInfo()
      ]);
      setAnalytics(analyticsRes.data);
      setModelInfo(modelRes.data);
    } catch (err) {
      console.error('Failed to load analytics:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center">
        <Loader2 className="w-8 h-8 text-accent animate-spin" />
      </div>
    );
  }

  const pieData = analytics ? [
    { name: 'Phishing', value: analytics.phishing_detected, color: '#ff4757' },
    { name: 'Legitimate', value: analytics.legitimate_detected, color: '#2ed573' },
  ] : [];

  const topFeatures = modelInfo?.feature_importances
    ? Object.entries(modelInfo.feature_importances)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 10)
        .map(([name, value]) => ({ name: name.replace(/_/g, ' '), importance: value }))
    : [];

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="font-display text-3xl font-bold mb-2">Analytics</h1>
        <p className="text-gray-400 mb-8">Insights from your URL analysis</p>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          {[
            { label: 'Total Scans', value: analytics?.total_analyzed || 0, icon: Shield, color: 'accent' },
            { label: 'Phishing', value: analytics?.phishing_detected || 0, icon: AlertTriangle, color: 'danger' },
            { label: 'Legitimate', value: analytics?.legitimate_detected || 0, icon: CheckCircle, color: 'safe' },
            { label: 'Threat Rate', value: `${((analytics?.phishing_rate || 0) * 100).toFixed(1)}%`, icon: TrendingUp, color: 'warning' },
          ].map((stat, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.1 }}
              className="card"
            >
              <div className="flex items-center gap-4">
                <div className={`p-3 rounded-xl bg-${stat.color}/10`}>
                  <stat.icon className={`w-6 h-6 text-${stat.color}`} />
                </div>
                <div>
                  <p className="text-gray-400 text-sm">{stat.label}</p>
                  <p className="text-2xl font-display font-bold">{stat.value}</p>
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          {/* Pie Chart */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="card"
          >
            <h2 className="font-display text-xl font-semibold mb-6">Detection Distribution</h2>
            {pieData.some(d => d.value > 0) ? (
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={100}
                    paddingAngle={5}
                    dataKey="value"
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      background: '#1a1a2e',
                      border: '1px solid rgba(255,255,255,0.1)',
                      borderRadius: '8px',
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[300px] flex items-center justify-center text-gray-500">
                No data available yet
              </div>
            )}
          </motion.div>

          {/* Feature Importance */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="card"
          >
            <h2 className="font-display text-xl font-semibold mb-6">Top Feature Importance</h2>
            {topFeatures.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={topFeatures} layout="vertical" margin={{ left: 100 }}>
                  <XAxis type="number" domain={[0, 'auto']} tick={{ fill: '#9ca3af', fontSize: 12 }} />
                  <YAxis type="category" dataKey="name" tick={{ fill: '#9ca3af', fontSize: 11 }} width={100} />
                  <Tooltip
                    contentStyle={{
                      background: '#1a1a2e',
                      border: '1px solid rgba(255,255,255,0.1)',
                      borderRadius: '8px',
                    }}
                    formatter={(value) => [(value * 100).toFixed(2) + '%', 'Importance']}
                  />
                  <Bar dataKey="importance" fill="#00d4aa" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[300px] flex items-center justify-center text-gray-500">
                Model info not available
              </div>
            )}
          </motion.div>
        </div>

        {/* Model Info */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="card mt-6"
        >
          <h2 className="font-display text-xl font-semibold mb-4">Model Information</h2>
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <p className="text-gray-400 text-sm mb-1">Model Type</p>
              <p className="text-white">{modelInfo?.model_type || 'Ensemble Classifier'}</p>
            </div>
            <div>
              <p className="text-gray-400 text-sm mb-1">Features Used</p>
              <p className="text-white">{modelInfo?.feature_count || 30} URL features</p>
            </div>
          </div>
          {modelInfo?.features && (
            <div className="mt-6">
              <p className="text-gray-400 text-sm mb-3">All Features</p>
              <div className="flex flex-wrap gap-2">
                {modelInfo.features.map((feature, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1 bg-accent/10 text-accent text-xs rounded-full"
                  >
                    {feature.replace(/_/g, ' ')}
                  </span>
                ))}
              </div>
            </div>
          )}
        </motion.div>
      </motion.div>
    </div>
  );
}

