"""
Module de gestion des fichiers CSV
"""

import csv
from typing import List, Dict, Optional, Tuple
try:
    from .config import COLUMN_DETECTION
except ImportError:
    from config import COLUMN_DETECTION


class CSVHandler:
    """Classe pour gérer les fichiers CSV"""
    
    def __init__(self):
        self.data = []
        self.columns = []
        self.filename = None
        
    def load_file(self, filename: str, encoding: str = 'utf-8-sig') -> bool:
        """
        Charge un fichier CSV
        
        Args:
            filename: Chemin vers le fichier CSV
            encoding: Encodage du fichier
            
        Returns:
            True si le chargement a réussi, False sinon
        """
        try:
            with open(filename, 'r', encoding=encoding) as f:
                reader = csv.DictReader(f)
                self.data = list(reader)
                
            if not self.data:
                raise ValueError("Le fichier CSV est vide")
            
            self.columns = list(self.data[0].keys())
            self.filename = filename
            return True
            
        except UnicodeDecodeError:
            # Essayer avec un autre encodage
            try:
                with open(filename, 'r', encoding='latin1') as f:
                    reader = csv.DictReader(f)
                    self.data = list(reader)
                    self.columns = list(self.data[0].keys())
                    self.filename = filename
                    return True
            except Exception:
                return False
        except Exception:
            return False
    
    def get_data(self) -> List[Dict[str, str]]:
        """Retourne les données chargées"""
        return self.data
    
    def get_columns(self) -> List[str]:
        """Retourne la liste des colonnes"""
        return self.columns
    
    def get_filename(self) -> Optional[str]:
        """Retourne le nom du fichier chargé"""
        return self.filename
    
    def get_row_count(self) -> int:
        """Retourne le nombre de lignes"""
        return len(self.data)
    
    def auto_detect_columns(self) -> Dict[str, Optional[str]]:
        """
        Détecte automatiquement les colonnes domain, type et value
        
        Returns:
            Dictionnaire avec les colonnes détectées
        """
        detected = {
            'domain': None,
            'type': None,
            'value': None
        }
        
        for col in self.columns:
            col_lower = col.lower().strip()
            
            # Détection de la colonne domain
            if not detected['domain']:
                for keyword in COLUMN_DETECTION['domain']:
                    if keyword in col_lower:
                        detected['domain'] = col
                        break
            
            # Détection de la colonne type
            if not detected['type']:
                for keyword in COLUMN_DETECTION['type']:
                    if keyword in col_lower:
                        detected['type'] = col
                        break
            
            # Détection de la colonne value
            if not detected['value']:
                for keyword in COLUMN_DETECTION['value']:
                    if keyword in col_lower:
                        detected['value'] = col
                        break
        
        return detected
    
    def get_preview_data(self, domain_col: str, type_col: str, value_col: str = None, limit: int = 50) -> List[Dict[str, str]]:
        """
        Retourne un aperçu des données mappées
        
        Args:
            domain_col: Nom de la colonne domain
            type_col: Nom de la colonne type
            value_col: Nom de la colonne value (optionnel)
            limit: Nombre maximum de lignes à retourner
            
        Returns:
            Liste des enregistrements valides
        """
        preview_data = []
        
        for row in self.data[:limit]:
            domain = row.get(domain_col, '').strip()
            record_type = row.get(type_col, '').strip()
            value = row.get(value_col, '').strip() if value_col else ''
            
            if domain and record_type:
                preview_data.append({
                    'domain': domain,
                    'type': record_type,
                    'value': value
                })
        
        return preview_data
    
    def get_mapped_records(self, domain_col: str, type_col: str, value_col: str = None) -> List[Dict[str, str]]:
        """
        Retourne tous les enregistrements mappés
        
        Args:
            domain_col: Nom de la colonne domain
            type_col: Nom de la colonne type
            value_col: Nom de la colonne value (optionnel)
            
        Returns:
            Liste de tous les enregistrements valides
        """
        records = []
        
        for row in self.data:
            domain = row.get(domain_col, '').strip()
            record_type = row.get(type_col, '').strip()
            value = row.get(value_col, '').strip() if value_col else None
            
            if domain and record_type:
                records.append({
                    'domain': domain,
                    'type': record_type,
                    'value': value
                })
        
        return records
    
    def validate_columns(self, domain_col: str, type_col: str, value_col: str = None) -> Tuple[bool, str]:
        """
        Valide que les colonnes sélectionnées existent
        
        Args:
            domain_col: Nom de la colonne domain
            type_col: Nom de la colonne type
            value_col: Nom de la colonne value (optionnel)
            
        Returns:
            Tuple (valide, message d'erreur)
        """
        if not domain_col:
            return False, "La colonne Domain est requise"
        
        if not type_col:
            return False, "La colonne Type est requise"
        
        if domain_col not in self.columns:
            return False, f"La colonne '{domain_col}' n'existe pas dans le fichier"
        
        if type_col not in self.columns:
            return False, f"La colonne '{type_col}' n'existe pas dans le fichier"
        
        if value_col and value_col not in self.columns:
            return False, f"La colonne '{value_col}' n'existe pas dans le fichier"
        
        return True, "Colonnes valides"
