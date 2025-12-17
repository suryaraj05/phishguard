"""
URL Feature Extraction Module for Phishing Detection
Extracts 30+ features from URLs for ML classification
"""

import re
import socket
import ssl
from urllib.parse import urlparse, parse_qs
from datetime import datetime
import tldextract
import requests
from typing import Dict, Any, List
import numpy as np


class URLFeatureExtractor:
    """Extract features from URLs for phishing detection"""
    
    # Suspicious keywords commonly found in phishing URLs
    SUSPICIOUS_KEYWORDS = [
        'login', 'signin', 'verify', 'secure', 'account', 'update', 
        'confirm', 'banking', 'password', 'credential', 'suspend',
        'authenticate', 'wallet', 'paypal', 'amazon', 'apple', 'microsoft',
        'google', 'facebook', 'netflix', 'ebay', 'bank'
    ]
    
    # Common legitimate TLDs
    COMMON_TLDS = ['com', 'org', 'net', 'edu', 'gov', 'co', 'io', 'ai']
    
    # Suspicious TLDs often used in phishing
    SUSPICIOUS_TLDS = ['tk', 'ml', 'ga', 'cf', 'gq', 'xyz', 'top', 'club', 'online', 'site', 'website']
    
    def __init__(self):
        self.feature_names = self._get_feature_names()
    
    def _get_feature_names(self) -> List[str]:
        """Return list of all feature names"""
        return [
            'url_length', 'domain_length', 'path_length', 'query_length',
            'num_dots', 'num_hyphens', 'num_underscores', 'num_slashes',
            'num_digits', 'num_special_chars', 'num_subdomains',
            'has_ip_address', 'has_at_symbol', 'has_double_slash',
            'has_https', 'has_port', 'has_suspicious_tld',
            'num_suspicious_keywords', 'domain_has_digits',
            'path_has_extension', 'has_query_params', 'num_query_params',
            'url_entropy', 'domain_entropy', 'longest_word_length',
            'avg_word_length', 'digit_ratio', 'letter_ratio',
            'special_char_ratio', 'vowel_consonant_ratio'
        ]
    
    def extract_features(self, url: str) -> Dict[str, Any]:
        """Extract all features from a URL"""
        try:
            # Ensure URL has scheme
            if not url.startswith(('http://', 'https://')):
                url = 'http://' + url
            
            parsed = urlparse(url)
            extracted = tldextract.extract(url)
            
            features = {}
            
            # Length-based features
            features['url_length'] = len(url)
            features['domain_length'] = len(parsed.netloc)
            features['path_length'] = len(parsed.path)
            features['query_length'] = len(parsed.query)
            
            # Count-based features
            features['num_dots'] = url.count('.')
            features['num_hyphens'] = url.count('-')
            features['num_underscores'] = url.count('_')
            features['num_slashes'] = url.count('/')
            features['num_digits'] = sum(c.isdigit() for c in url)
            features['num_special_chars'] = len(re.findall(r'[^a-zA-Z0-9]', url))
            
            # Subdomain analysis
            subdomains = extracted.subdomain.split('.') if extracted.subdomain else []
            features['num_subdomains'] = len([s for s in subdomains if s])
            
            # Security indicators
            features['has_ip_address'] = 1 if self._has_ip_address(parsed.netloc) else 0
            features['has_at_symbol'] = 1 if '@' in url else 0
            features['has_double_slash'] = 1 if '//' in parsed.path else 0
            features['has_https'] = 1 if parsed.scheme == 'https' else 0
            features['has_port'] = 1 if ':' in parsed.netloc and not self._has_ip_address(parsed.netloc) else 0
            
            # TLD analysis
            features['has_suspicious_tld'] = 1 if extracted.suffix.lower() in self.SUSPICIOUS_TLDS else 0
            
            # Keyword analysis
            url_lower = url.lower()
            features['num_suspicious_keywords'] = sum(1 for kw in self.SUSPICIOUS_KEYWORDS if kw in url_lower)
            
            # Domain characteristics
            features['domain_has_digits'] = 1 if any(c.isdigit() for c in extracted.domain) else 0
            
            # Path analysis
            features['path_has_extension'] = 1 if re.search(r'\.\w{2,4}$', parsed.path) else 0
            
            # Query parameters
            query_params = parse_qs(parsed.query)
            features['has_query_params'] = 1 if query_params else 0
            features['num_query_params'] = len(query_params)
            
            # Entropy calculations
            features['url_entropy'] = self._calculate_entropy(url)
            features['domain_entropy'] = self._calculate_entropy(parsed.netloc)
            
            # Word analysis
            words = re.findall(r'[a-zA-Z]+', url)
            features['longest_word_length'] = max(len(w) for w in words) if words else 0
            features['avg_word_length'] = np.mean([len(w) for w in words]) if words else 0
            
            # Character ratios
            total_chars = len(url)
            features['digit_ratio'] = features['num_digits'] / total_chars if total_chars > 0 else 0
            letters = sum(c.isalpha() for c in url)
            features['letter_ratio'] = letters / total_chars if total_chars > 0 else 0
            features['special_char_ratio'] = features['num_special_chars'] / total_chars if total_chars > 0 else 0
            
            # Vowel/consonant ratio
            vowels = sum(1 for c in url.lower() if c in 'aeiou')
            consonants = sum(1 for c in url.lower() if c.isalpha() and c not in 'aeiou')
            features['vowel_consonant_ratio'] = vowels / consonants if consonants > 0 else 0
            
            return features
            
        except Exception as e:
            # Return default features on error
            return {name: 0 for name in self.feature_names}
    
    def _has_ip_address(self, netloc: str) -> bool:
        """Check if netloc contains an IP address"""
        # Remove port if present
        host = netloc.split(':')[0]
        
        # Check for IPv4
        ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if re.match(ipv4_pattern, host):
            return True
        
        # Check for IPv6
        try:
            socket.inet_pton(socket.AF_INET6, host)
            return True
        except socket.error:
            pass
        
        return False
    
    def _calculate_entropy(self, text: str) -> float:
        """Calculate Shannon entropy of text"""
        if not text:
            return 0.0
        
        prob = [float(text.count(c)) / len(text) for c in set(text)]
        entropy = -sum(p * np.log2(p) for p in prob if p > 0)
        return entropy
    
    def get_feature_vector(self, url: str) -> np.ndarray:
        """Get feature vector as numpy array"""
        features = self.extract_features(url)
        return np.array([features[name] for name in self.feature_names])
    
    def get_feature_importance_explanation(self, features: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate human-readable explanations for key features"""
        explanations = []
        
        if features.get('has_ip_address'):
            explanations.append({
                'feature': 'IP Address in URL',
                'risk': 'high',
                'description': 'URL uses IP address instead of domain name'
            })
        
        if not features.get('has_https'):
            explanations.append({
                'feature': 'No HTTPS',
                'risk': 'medium',
                'description': 'Website does not use secure HTTPS connection'
            })
        
        if features.get('url_length', 0) > 75:
            explanations.append({
                'feature': 'Long URL',
                'risk': 'medium',
                'description': f"URL is unusually long ({features['url_length']} characters)"
            })
        
        if features.get('num_suspicious_keywords', 0) > 0:
            explanations.append({
                'feature': 'Suspicious Keywords',
                'risk': 'medium',
                'description': f"Contains {features['num_suspicious_keywords']} suspicious keyword(s)"
            })
        
        if features.get('has_suspicious_tld'):
            explanations.append({
                'feature': 'Suspicious TLD',
                'risk': 'high',
                'description': 'Uses a top-level domain commonly associated with phishing'
            })
        
        if features.get('num_subdomains', 0) > 3:
            explanations.append({
                'feature': 'Many Subdomains',
                'risk': 'medium',
                'description': f"Has {features['num_subdomains']} subdomains which is unusual"
            })
        
        if features.get('has_at_symbol'):
            explanations.append({
                'feature': '@ Symbol in URL',
                'risk': 'high',
                'description': 'Contains @ symbol which can be used to deceive users'
            })
        
        return explanations

