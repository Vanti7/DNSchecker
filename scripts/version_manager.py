#!/usr/bin/env python3
"""
Gestionnaire de versions sémantiques automatique pour DNSchecker
"""

import re
import subprocess
import json
import os
from datetime import datetime
from typing import Tuple, List, Optional


class SemanticVersionManager:
    """Gestionnaire de versions sémantiques"""
    
    def __init__(self, project_root: str = "."):
        self.project_root = project_root
        self.version_file = os.path.join(project_root, "VERSION.json")
        
    def get_current_version(self) -> Tuple[int, int, int]:
        """Récupère la version actuelle"""
        if os.path.exists(self.version_file):
            try:
                with open(self.version_file, 'r') as f:
                    data = json.load(f)
                    return (data['major'], data['minor'], data['patch'])
            except (json.JSONDecodeError, KeyError):
                pass
        
        # Version par défaut si pas de fichier
        return (1, 0, 0)
    
    def get_git_commits_since_last_tag(self) -> List[str]:
        """Récupère les commits depuis le dernier tag"""
        try:
            # Essayer de récupérer le dernier tag
            result = subprocess.run(
                ['git', 'describe', '--tags', '--abbrev=0'],
                capture_output=True, text=True, cwd=self.project_root
            )
            
            if result.returncode == 0:
                last_tag = result.stdout.strip()
                # Commits depuis le dernier tag
                result = subprocess.run(
                    ['git', 'log', f'{last_tag}..HEAD', '--oneline'],
                    capture_output=True, text=True, cwd=self.project_root
                )
            else:
                # Pas de tag, prendre tous les commits
                result = subprocess.run(
                    ['git', 'log', '--oneline'],
                    capture_output=True, text=True, cwd=self.project_root
                )
            
            if result.returncode == 0:
                commits = [line.strip() for line in result.stdout.split('\n') if line.strip()]
                return commits
            
        except subprocess.SubprocessError:
            pass
        
        return []
    
    def analyze_commits(self, commits: List[str]) -> Tuple[bool, bool, bool]:
        """
        Analyse les commits pour déterminer le type de bump de version
        
        Returns:
            Tuple (has_breaking, has_feature, has_fix)
        """
        has_breaking = False
        has_feature = False
        has_fix = False
        
        # Patterns pour les commits conventionnels
        breaking_patterns = [
            r'BREAKING CHANGE',
            r'!:',  # feat!: ou fix!:
            r'major:',
        ]
        
        feature_patterns = [
            r'^feat(\(.+\))?:',
            r'^feature(\(.+\))?:',
            r'minor:',
        ]
        
        fix_patterns = [
            r'^fix(\(.+\))?:',
            r'^bugfix(\(.+\))?:',
            r'^patch:',
            r'^hotfix(\(.+\))?:',
        ]
        
        for commit in commits:
            commit_lower = commit.lower()
            
            # Vérifier les breaking changes
            for pattern in breaking_patterns:
                if re.search(pattern, commit_lower):
                    has_breaking = True
                    break
            
            # Vérifier les nouvelles fonctionnalités
            for pattern in feature_patterns:
                if re.search(pattern, commit_lower):
                    has_feature = True
                    break
            
            # Vérifier les corrections
            for pattern in fix_patterns:
                if re.search(pattern, commit_lower):
                    has_fix = True
                    break
        
        return has_breaking, has_feature, has_fix
    
    def calculate_new_version(self) -> Tuple[int, int, int]:
        """Calcule la nouvelle version basée sur les commits"""
        current_major, current_minor, current_patch = self.get_current_version()
        commits = self.get_git_commits_since_last_tag()
        
        if not commits:
            # Pas de nouveaux commits, garder la version actuelle
            return current_major, current_minor, current_patch
        
        has_breaking, has_feature, has_fix = self.analyze_commits(commits)
        
        # Logique de versioning sémantique
        if has_breaking:
            # MAJOR: changements incompatibles
            return current_major + 1, 0, 0
        elif has_feature:
            # MINOR: nouvelles fonctionnalités compatibles
            return current_major, current_minor + 1, 0
        elif has_fix:
            # PATCH: corrections de bugs
            return current_major, current_minor, current_patch + 1
        else:
            # Pas de changements significatifs, incrémenter patch
            return current_major, current_minor, current_patch + 1
    
    def save_version(self, major: int, minor: int, patch: int, 
                    branch: str = None, build_number: str = None) -> str:
        """Sauvegarde la version dans le fichier VERSION.json"""
        
        if branch is None:
            try:
                result = subprocess.run(
                    ['git', 'branch', '--show-current'],
                    capture_output=True, text=True, cwd=self.project_root
                )
                branch = result.stdout.strip() if result.returncode == 0 else "unknown"
            except:
                branch = "unknown"
        
        if build_number is None:
            try:
                result = subprocess.run(
                    ['git', 'rev-parse', '--short', 'HEAD'],
                    capture_output=True, text=True, cwd=self.project_root
                )
                build_number = result.stdout.strip() if result.returncode == 0 else "unknown"
            except:
                build_number = "unknown"
        
        version_data = {
            "major": major,
            "minor": minor,
            "patch": patch,
            "version": f"{major}.{minor}.{patch}",
            "full_version": f"{major}.{minor}.{patch}+{build_number}",
            "branch": branch,
            "build_number": build_number,
            "build_date": datetime.now().isoformat(),
            "commits_analyzed": len(self.get_git_commits_since_last_tag())
        }
        
        with open(self.version_file, 'w') as f:
            json.dump(version_data, f, indent=2)
        
        # Mettre à jour aussi src/__init__.py
        self.update_package_version(version_data["version"])
        
        return version_data["version"]
    
    def update_package_version(self, version: str):
        """Met à jour la version dans src/__init__.py"""
        init_file = os.path.join(self.project_root, "src", "__init__.py")
        
        if os.path.exists(init_file):
            with open(init_file, 'r') as f:
                content = f.read()
            
            # Remplacer la ligne __version__
            new_content = re.sub(
                r'__version__ = ["\'][^"\']*["\']',
                f'__version__ = "{version}"',
                content
            )
            
            with open(init_file, 'w') as f:
                f.write(new_content)
    
    def create_git_tag(self, version: str, message: str = None) -> bool:
        """Crée un tag Git pour la version"""
        try:
            tag_name = f"v{version}"
            
            if message is None:
                message = f"Release version {version}"
            
            # Créer le tag
            result = subprocess.run(
                ['git', 'tag', '-a', tag_name, '-m', message],
                cwd=self.project_root
            )
            
            return result.returncode == 0
            
        except subprocess.SubprocessError:
            return False
    
    def bump_version(self, create_tag: bool = True) -> str:
        """
        Bump automatique de la version
        
        Returns:
            La nouvelle version
        """
        major, minor, patch = self.calculate_new_version()
        version = self.save_version(major, minor, patch)
        
        if create_tag:
            commits = self.get_git_commits_since_last_tag()
            commit_summary = f"Based on {len(commits)} commits"
            self.create_git_tag(version, f"Auto-release {version}\n\n{commit_summary}")
        
        return version
    
    def get_version_info(self) -> dict:
        """Récupère les informations complètes de version"""
        if os.path.exists(self.version_file):
            with open(self.version_file, 'r') as f:
                return json.load(f)
        
        # Créer une version par défaut
        major, minor, patch = self.get_current_version()
        return {
            "major": major,
            "minor": minor,
            "patch": patch,
            "version": f"{major}.{minor}.{patch}",
            "full_version": f"{major}.{minor}.{patch}+dev",
            "branch": "unknown",
            "build_number": "dev",
            "build_date": datetime.now().isoformat(),
            "commits_analyzed": 0
        }


def main():
    """Fonction principale pour utilisation en ligne de commande"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Gestionnaire de versions sémantiques")
    parser.add_argument('--bump', action='store_true', help="Bump automatique de la version")
    parser.add_argument('--info', action='store_true', help="Afficher les informations de version")
    parser.add_argument('--no-tag', action='store_true', help="Ne pas créer de tag Git")
    
    args = parser.parse_args()
    
    vm = SemanticVersionManager()
    
    if args.info:
        info = vm.get_version_info()
        print(f"Version actuelle: {info['version']}")
        print(f"Version complète: {info['full_version']}")
        print(f"Branche: {info['branch']}")
        print(f"Build: {info['build_number']}")
        print(f"Date: {info['build_date']}")
        
    elif args.bump:
        new_version = vm.bump_version(create_tag=not args.no_tag)
        print(f"Nouvelle version: {new_version}")
        
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
