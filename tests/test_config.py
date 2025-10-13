"""
Tests pour le module config
"""

import unittest
import sys
import os

# Ajouter le répertoire src au path pour les imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from config import DNS_SERVERS, UI_CONFIG, DNS_CONFIG, MESSAGES, COLUMN_DETECTION


class TestConfig(unittest.TestCase):
    """Tests pour la configuration"""
    
    def test_dns_servers_format(self):
        """Teste le format des serveurs DNS"""
        self.assertIsInstance(DNS_SERVERS, list)
        self.assertGreater(len(DNS_SERVERS), 0)
        
        for server in DNS_SERVERS:
            self.assertIsInstance(server, tuple)
            self.assertEqual(len(server), 2)
            ip, name = server
            self.assertIsInstance(ip, str)
            self.assertIsInstance(name, str)
            self.assertGreater(len(ip), 0)
            self.assertGreater(len(name), 0)
    
    def test_ui_config_completeness(self):
        """Teste la complétude de la configuration UI"""
        required_keys = ['window_title', 'window_size', 'theme', 'preview_limit']
        for key in required_keys:
            self.assertIn(key, UI_CONFIG)
            self.assertIsNotNone(UI_CONFIG[key])
    
    def test_dns_config_values(self):
        """Teste les valeurs de configuration DNS"""
        self.assertIn('timeout', DNS_CONFIG)
        self.assertIn('lifetime', DNS_CONFIG)
        self.assertIn('supported_record_types', DNS_CONFIG)
        
        self.assertIsInstance(DNS_CONFIG['timeout'], int)
        self.assertIsInstance(DNS_CONFIG['lifetime'], int)
        self.assertIsInstance(DNS_CONFIG['supported_record_types'], list)
        
        self.assertGreater(DNS_CONFIG['timeout'], 0)
        self.assertGreater(DNS_CONFIG['lifetime'], 0)
        self.assertGreater(len(DNS_CONFIG['supported_record_types']), 0)
    
    def test_messages_format(self):
        """Teste le format des messages"""
        self.assertIsInstance(MESSAGES, dict)
        self.assertGreater(len(MESSAGES), 0)
        
        for key, message in MESSAGES.items():
            self.assertIsInstance(key, str)
            self.assertIsInstance(message, str)
            self.assertGreater(len(message), 0)
    
    def test_column_detection_format(self):
        """Teste le format de la détection de colonnes"""
        required_keys = ['domain', 'type', 'value']
        for key in required_keys:
            self.assertIn(key, COLUMN_DETECTION)
            self.assertIsInstance(COLUMN_DETECTION[key], list)
            self.assertGreater(len(COLUMN_DETECTION[key]), 0)


if __name__ == '__main__':
    unittest.main()
