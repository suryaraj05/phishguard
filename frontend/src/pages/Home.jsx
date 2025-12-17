import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Shield, Search, AlertTriangle, CheckCircle, Info, ExternalLink, Loader2 } from 'lucide-react';
import { analyzeUrl } from '../api';
import { useAuth } from '../context/AuthContext';
import { Link } from 'react-router-dom';

export default function Home() {
  const { user } = useAuth();
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!url.trim()) return;

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const res = await analyzeUrl(url.trim());
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to analyze URL. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-4rem)]">
      {/* Hero Section */}
      <section className="py-20 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8"
          >
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-accent/10 text-accent text-sm mb-6">
              <Shield className="w-4 h-4" />
              <span>AI-Powered Protection</span>
            </div>
            <h1 className="font-display text-5xl md:text-6xl font-bold mb-6 leading-tight">
              Detect <span className="gradient-text">Phishing</span> Websites
              <br />Before They Strike
            </h1>
            <p className="text-xl text-gray-400 max-w-2xl mx-auto">
              Our advanced machine learning model analyzes URLs in real-time to protect you from malicious websites and phishing attacks.
            </p>
          </motion.div>

          {/* URL Input Form */}
          <motion.form
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            onSubmit={handleAnalyze}
            className="relative max-w-2xl mx-auto"
          >
            <div className="relative">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
              <input
                type="text"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="Enter URL to analyze (e.g., https://example.com)"
                className="w-full pl-12 pr-32 py-5 bg-deep/80 border border-white/10 rounded-2xl
                         text-white placeholder-gray-500 focus:outline-none focus:border-accent/50
                         focus:ring-2 focus:ring-accent/20 transition-all duration-300 text-lg"
              />
              <button
                type="submit"
                disabled={loading || !url.trim()}
                className="absolute right-2 top-1/2 -translate-y-1/2 px-6 py-3 bg-accent text-midnight
                         font-semibold rounded-xl hover:bg-opacity-90 transition-all duration-300
                         disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              >
                {loading ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  <>
                    <Shield className="w-5 h-5" />
                    <span>Scan</span>
                  </>
                )}
              </button>
            </div>
          </motion.form>

          {/* Error message */}
          <AnimatePresence>
            {error && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="mt-6 p-4 rounded-xl bg-danger/10 border border-danger/20 text-danger flex items-center gap-3 max-w-2xl mx-auto"
              >
                <AlertTriangle className="w-5 h-5 flex-shrink-0" />
                <span>{error}</span>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Result */}
          <AnimatePresence>
            {result && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                className="mt-8 max-w-2xl mx-auto"
              >
                <div className={`card ${result.is_phishing ? 'border-danger/30 glow-danger' : 'border-safe/30 glow-safe'}`}>
                  {/* Result header */}
                  <div className="flex items-center justify-between mb-6">
                    <div className="flex items-center gap-4">
                      <div className={`p-3 rounded-xl ${result.is_phishing ? 'bg-danger/10' : 'bg-safe/10'}`}>
                        {result.is_phishing ? (
                          <AlertTriangle className="w-8 h-8 text-danger" />
                        ) : (
                          <CheckCircle className="w-8 h-8 text-safe" />
                        )}
                      </div>
                      <div className="text-left">
                        <h3 className={`text-2xl font-display font-bold ${result.is_phishing ? 'text-danger' : 'text-safe'}`}>
                          {result.is_phishing ? 'Phishing Detected!' : 'Safe Website'}
                        </h3>
                        <p className="text-gray-400 text-sm">
                          Confidence: {(result.confidence * 100).toFixed(1)}%
                        </p>
                      </div>
                    </div>
                    <div className={`text-5xl font-display font-bold ${result.is_phishing ? 'text-danger' : 'text-safe'}`}>
                      {(result.confidence * 100).toFixed(0)}%
                    </div>
                  </div>

                  {/* URL display */}
                  <div className="p-4 rounded-xl bg-midnight/50 mb-6">
                    <div className="flex items-center gap-2 text-gray-400 text-sm mb-1">
                      <ExternalLink className="w-4 h-4" />
                      <span>Analyzed URL</span>
                    </div>
                    <p className="font-mono text-sm text-white break-all">{result.url}</p>
                  </div>

                  {/* Probability bars */}
                  <div className="space-y-4 mb-6">
                    <div>
                      <div className="flex justify-between text-sm mb-2">
                        <span className="text-gray-400">Phishing Probability</span>
                        <span className="text-danger font-medium">{(result.phishing_probability * 100).toFixed(1)}%</span>
                      </div>
                      <div className="h-2 bg-midnight rounded-full overflow-hidden">
                        <motion.div
                          initial={{ width: 0 }}
                          animate={{ width: `${result.phishing_probability * 100}%` }}
                          transition={{ duration: 0.8, ease: 'easeOut' }}
                          className="h-full bg-danger rounded-full"
                        />
                      </div>
                    </div>
                    <div>
                      <div className="flex justify-between text-sm mb-2">
                        <span className="text-gray-400">Legitimate Probability</span>
                        <span className="text-safe font-medium">{(result.legitimate_probability * 100).toFixed(1)}%</span>
                      </div>
                      <div className="h-2 bg-midnight rounded-full overflow-hidden">
                        <motion.div
                          initial={{ width: 0 }}
                          animate={{ width: `${result.legitimate_probability * 100}%` }}
                          transition={{ duration: 0.8, ease: 'easeOut' }}
                          className="h-full bg-safe rounded-full"
                        />
                      </div>
                    </div>
                  </div>

                  {/* Risk factors */}
                  {result.risk_factors && result.risk_factors.length > 0 && (
                    <div>
                      <h4 className="text-lg font-semibold mb-3 flex items-center gap-2">
                        <Info className="w-5 h-5 text-accent" />
                        Risk Factors Detected
                      </h4>
                      <div className="space-y-2">
                        {result.risk_factors.map((factor, idx) => (
                          <div
                            key={idx}
                            className={`p-3 rounded-lg border ${
                              factor.risk === 'high'
                                ? 'bg-danger/5 border-danger/20'
                                : 'bg-warning/5 border-warning/20'
                            }`}
                          >
                            <div className="flex items-center gap-2 mb-1">
                              <span className={`text-xs px-2 py-0.5 rounded-full ${
                                factor.risk === 'high'
                                  ? 'bg-danger/20 text-danger'
                                  : 'bg-warning/20 text-warning'
                              }`}>
                                {factor.risk.toUpperCase()}
                              </span>
                              <span className="font-medium text-white">{factor.feature}</span>
                            </div>
                            <p className="text-sm text-gray-400">{factor.description}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* CTA for non-authenticated users */}
                  {!user && (
                    <div className="mt-6 p-4 rounded-xl bg-accent/5 border border-accent/20">
                      <p className="text-gray-300 mb-3">
                        Sign up to save your analysis history and get detailed analytics.
                      </p>
                      <Link to="/register" className="btn-primary inline-block">
                        Create Free Account
                      </Link>
                    </div>
                  )}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4 border-t border-white/5">
        <div className="max-w-6xl mx-auto">
          <h2 className="font-display text-3xl font-bold text-center mb-12">
            How <span className="gradient-text">PhishGuard</span> Protects You
          </h2>
          <div className="grid md:grid-cols-3 gap-6">
            {[
              {
                icon: Shield,
                title: 'ML-Powered Detection',
                description: 'Advanced ensemble model combining Random Forest, XGBoost, and Gradient Boosting for accurate detection.'
              },
              {
                icon: Search,
                title: '30+ URL Features',
                description: 'Analyzes URL length, domain patterns, security indicators, and suspicious keywords.'
              },
              {
                icon: AlertTriangle,
                title: 'Real-time Analysis',
                description: 'Get instant results with confidence scores and detailed risk factor explanations.'
              }
            ].map((feature, idx) => (
              <motion.div
                key={idx}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ delay: idx * 0.1 }}
                viewport={{ once: true }}
                className="card hover:border-accent/30 transition-colors"
              >
                <div className="p-3 rounded-xl bg-accent/10 w-fit mb-4">
                  <feature.icon className="w-6 h-6 text-accent" />
                </div>
                <h3 className="font-display text-xl font-semibold mb-2">{feature.title}</h3>
                <p className="text-gray-400">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}

