"""
Tests pour le module csv_handler
"""

import unittest
import tempfile
import os
import sys

# Ajouter le répertoire src au path pour les imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from csv_handler import CSVHandler


class TestCSVHandler(unittest.TestCase):
    """Tests pour CSVHandler"""
    
    def setUp(self):
        """Prépare les tests"""
        self.handler = CSVHandler()
        
        # Créer un fichier CSV de test
        self.test_csv_content = """Domain,Type,Value
example.com,A,192.168.1.1
test.org,CNAME,example.com
mail.test.com,MX,10 mail.example.com
"""
        
        # Créer un fichier temporaire
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        self.temp_file.write(self.test_csv_content)
        self.temp_file.close()
    
    def tearDown(self):
        """Nettoie après les tests"""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_load_file_success(self):
        """Teste le chargement réussi d'un fichier"""
        result = self.handler.load_file(self.temp_file.name)
        self.assertTrue(result)
        self.assertEqual(len(self.handler.get_data()), 3)
        self.assertEqual(len(self.handler.get_columns()), 3)
        self.assertIn('Domain', self.handler.get_columns())
        self.assertIn('Type', self.handler.get_columns())
        self.assertIn('Value', self.handler.get_columns())
    
    def test_load_nonexistent_file(self):
        """Teste le chargement d'un fichier inexistant"""
        result = self.handler.load_file('nonexistent_file.csv')
        self.assertFalse(result)
    
    def test_auto_detect_columns(self):
        """Teste la détection automatique des colonnes"""
        self.handler.load_file(self.temp_file.name)
        detected = self.handler.auto_detect_columns()
        
        self.assertEqual(detected['domain'], 'Domain')
        self.assertEqual(detected['type'], 'Type')
        self.assertEqual(detected['value'], 'Value')
    
    def test_validate_columns_valid(self):
        """Teste la validation avec des colonnes valides"""
        self.handler.load_file(self.temp_file.name)
        is_valid, message = self.handler.validate_columns('Domain', 'Type', 'Value')
        self.assertTrue(is_valid)
        self.assertEqual(message, "Colonnes valides")
    
    def test_validate_columns_invalid(self):
        """Teste la validation avec des colonnes invalides"""
        self.handler.load_file(self.temp_file.name)
        is_valid, message = self.handler.validate_columns('', 'Type', 'Value')
        self.assertFalse(is_valid)
        self.assertIn("Domain est requise", message)
    
    def test_get_preview_data(self):
        """Teste la génération des données de prévisualisation"""
        self.handler.load_file(self.temp_file.name)
        preview = self.handler.get_preview_data('Domain', 'Type', 'Value', limit=2)
        
        self.assertEqual(len(preview), 2)
        self.assertEqual(preview[0]['domain'], 'example.com')
        self.assertEqual(preview[0]['type'], 'A')
        self.assertEqual(preview[0]['value'], '192.168.1.1')
    
    def test_get_mapped_records(self):
        """Teste la récupération des enregistrements mappés"""
        self.handler.load_file(self.temp_file.name)
        records = self.handler.get_mapped_records('Domain', 'Type', 'Value')
        
        self.assertEqual(len(records), 3)
        self.assertEqual(records[0]['domain'], 'example.com')
        self.assertEqual(records[1]['type'], 'CNAME')
        self.assertEqual(records[2]['value'], '10 mail.example.com')


if __name__ == '__main__':
    unittest.main()
