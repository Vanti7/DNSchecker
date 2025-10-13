"""
Tests pour le module dns_checker
"""

import unittest
import sys
import os
from unittest.mock import Mock, patch

# Ajouter le répertoire src au path pour les imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from dns_checker import DNSChecker


class TestDNSChecker(unittest.TestCase):
    """Tests pour DNSChecker"""
    
    def setUp(self):
        """Prépare les tests"""
        # Utiliser des serveurs DNS de test
        test_servers = [
            ('8.8.8.8', 'Google Test'),
            ('1.1.1.1', 'Cloudflare Test')
        ]
        self.checker = DNSChecker(test_servers)
    
    def test_initialization(self):
        """Teste l'initialisation du DNSChecker"""
        self.assertIsNotNone(self.checker.dns_servers)
        self.assertEqual(len(self.checker.dns_servers), 2)
        self.assertFalse(self.checker.is_checking)
    
    @patch('dns.resolver.Resolver')
    def test_query_dns_success(self, mock_resolver_class):
        """Teste une requête DNS réussie"""
        # Mock du resolver
        mock_resolver = Mock()
        mock_resolver_class.return_value = mock_resolver
        
        # Mock de la réponse
        mock_answer = Mock()
        mock_answer.__str__ = Mock(return_value='192.168.1.1')
        mock_resolver.resolve.return_value = [mock_answer]
        
        result = self.checker.query_dns('example.com', 'A', '8.8.8.8')
        
        self.assertEqual(result, ['192.168.1.1'])
        mock_resolver.resolve.assert_called_once_with('example.com', 'A')
    
    @patch('dns.resolver.Resolver')
    def test_query_dns_nxdomain(self, mock_resolver_class):
        """Teste une requête DNS avec NXDOMAIN"""
        import dns.resolver
        
        mock_resolver = Mock()
        mock_resolver_class.return_value = mock_resolver
        mock_resolver.resolve.side_effect = dns.resolver.NXDOMAIN()
        
        result = self.checker.query_dns('nonexistent.com', 'A', '8.8.8.8')
        
        self.assertEqual(result, ['NXDOMAIN'])
    
    @patch('dns.resolver.Resolver')
    def test_query_dns_timeout(self, mock_resolver_class):
        """Teste une requête DNS avec timeout"""
        import dns.resolver
        
        mock_resolver = Mock()
        mock_resolver_class.return_value = mock_resolver
        mock_resolver.resolve.side_effect = dns.resolver.Timeout()
        
        result = self.checker.query_dns('example.com', 'A', '8.8.8.8')
        
        self.assertEqual(result, ['TIMEOUT'])
    
    def test_start_stop_check(self):
        """Teste le démarrage et l'arrêt de vérification"""
        self.assertFalse(self.checker.is_checking)
        
        self.checker.start_check()
        self.assertTrue(self.checker.is_checking)
        
        self.checker.stop_check()
        self.assertFalse(self.checker.is_checking)
    
    @patch.object(DNSChecker, 'query_dns')
    def test_check_single_record(self, mock_query):
        """Teste la vérification d'un seul enregistrement"""
        # Mock des réponses DNS
        mock_query.side_effect = [
            ['192.168.1.1'],  # Google
            ['192.168.1.1']   # Cloudflare
        ]
        
        self.checker.start_check()
        result = self.checker.check_single_record('example.com', 'A', '192.168.1.1')
        
        self.assertEqual(result['domain'], 'example.com')
        self.assertEqual(result['record_type'], 'A')
        self.assertEqual(result['expected_value'], '192.168.1.1')
        self.assertEqual(result['propagation_percent'], 100.0)
        self.assertTrue(result['fully_propagated'])
    
    @patch.object(DNSChecker, 'query_dns')
    def test_check_records_batch(self, mock_query):
        """Teste la vérification par lots"""
        # Mock des réponses DNS
        mock_query.return_value = ['192.168.1.1']
        
        records = [
            {'domain': 'example.com', 'type': 'A', 'value': '192.168.1.1'},
            {'domain': 'test.com', 'type': 'A', 'value': '192.168.1.2'}
        ]
        
        self.checker.start_check()
        results = self.checker.check_records_batch(records)
        
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]['domain'], 'example.com')
        self.assertEqual(results[1]['domain'], 'test.com')


if __name__ == '__main__':
    unittest.main()
