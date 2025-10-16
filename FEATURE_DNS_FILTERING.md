# Fonctionnalités de DNSchecker

## Vue d'ensemble

Cette mise à jour ajoute deux fonctionnalités majeures à DNSchecker :
1. **Saisie manuelle** : Possibilité d'ajouter des domaines à vérifier sans fichier CSV
2. **Filtrage avancé** : Capacités de filtrage des résultats DNS par type d'enregistrement et par contenu

## Nouvelles fonctionnalités

### 1. Saisie manuelle de domaines

L'application permet maintenant d'ajouter des domaines manuellement sans avoir besoin d'un fichier CSV.

#### Caractéristiques :
- Interface intuitive pour ajouter des domaines un par un
- Sélection du type d'enregistrement (A, AAAA, CNAME, MX, TXT, NS, SOA, PTR)
- Valeur attendue optionnelle pour vérifier la propagation
- Liste éditable avec possibilité de supprimer des entrées
- Combinaison possible avec un fichier CSV
- Raccourcis clavier (Entrée pour ajouter, Delete pour supprimer)

#### Avantages :
- **Rapidité** : Vérifier un ou deux domaines sans créer de CSV
- **Flexibilité** : Ajouter des domaines supplémentaires à une liste CSV
- **Simplicité** : Interface claire et intuitive

### 2. Filtrage avancé des résultats

#### Filtrage par type d'enregistrement

L'application permet de filtrer les résultats par type d'enregistrement DNS :
- **A** : Adresses IPv4
- **AAAA** : Adresses IPv6
- **CNAME** : Alias de domaine
- **MX** : Serveurs de messagerie
- **TXT** : Enregistrements texte
- **NS** : Serveurs de noms
- **SOA** : Start of Authority
- **PTR** : Pointeur inverse

#### Filtres prédéfinis

Des filtres prédéfinis sont disponibles pour les cas d'usage courants :

- **SPF (Sender Policy Framework)** : Filtre automatiquement les enregistrements TXT contenant `v=spf1`
- **DMARC (Domain-based Message Authentication)** : Filtre les enregistrements TXT contenant `v=DMARC1`
- **DKIM (DomainKeys Identified Mail)** : Filtre les enregistrements TXT contenant `v=DKIM1`

#### Recherche de contenu personnalisée

Une barre de recherche permet de filtrer les résultats par contenu :
- Recherche insensible à la casse par défaut
- Recherche dans toutes les valeurs DNS retournées
- Mise à jour en temps réel lors de la saisie

## Utilisation

### Interface graphique

1. **Charger un fichier CSV** contenant les domaines à vérifier
2. **Mapper les colonnes** (Domain, Type, Valeur)
3. **Lancer la vérification** DNS
4. **Utiliser les filtres** qui apparaissent après la vérification :
   - Cocher/décocher les types d'enregistrements souhaités
   - Sélectionner un filtre prédéfini (SPF, DMARC, DKIM)
   - Entrer un terme de recherche personnalisé
5. **Effacer les filtres** pour revenir à l'affichage complet

### Exemple de workflow

#### Filtrer uniquement les enregistrements SPF

1. Charger votre liste de domaines
2. Lancer la vérification DNS
3. Sélectionner le filtre prédéfini "SPF uniquement"
4. Les résultats affichent uniquement les enregistrements TXT contenant des SPF

#### Rechercher des domaines avec un serveur MX spécifique

1. Charger votre liste de domaines
2. Lancer la vérification DNS
3. Cocher uniquement "MX" dans les types d'enregistrements
4. Entrer le nom du serveur dans la barre de recherche (ex: "google.com")

## Architecture technique

### Nouveau module : `dns_filter.py`

Le module `DNSFilter` fournit des méthodes statiques pour filtrer les résultats :

```python
# Filtrer par type
filtered = DNSFilter.filter_by_record_type(results, ["TXT", "MX"])

# Filtrer par contenu
filtered = DNSFilter.filter_by_content(results, "v=spf1")

# Filtrer les SPF
filtered = DNSFilter.filter_spf_records(results)

# Appliquer plusieurs filtres
filtered = DNSFilter.apply_filters(
    results,
    record_types=["TXT"],
    content_filter="spf",
    preset_filter="spf"
)
```

### Modifications de l'interface graphique

- Nouvelle section "🔍 Filtres DNS" dans l'interface
- Checkboxes pour sélectionner les types d'enregistrements
- Boutons radio pour les filtres prédéfinis
- Champ de recherche pour le filtrage personnalisé
- Label de statut affichant le nombre de résultats filtrés

### Tests

Un nouveau fichier de tests `tests/test_dns_filter.py` valide toutes les fonctionnalités de filtrage :
- Filtrage par type d'enregistrement
- Filtrage par contenu
- Filtres prédéfinis (SPF, DMARC, DKIM)
- Application de filtres multiples
- Récupération des types disponibles

## Format CSV

Le fichier CSV doit contenir au minimum les colonnes suivantes :
- **domain** : Le nom de domaine à vérifier
- **type** : Le type d'enregistrement DNS (A, TXT, MX, etc.)
- **value** : (Optionnel) La valeur attendue pour vérifier la propagation

Exemple :
```csv
domain,type,value
google.com,TXT,
google.com,A,
microsoft.com,TXT,
```

## Avantages

1. **Gain de temps** : Filtrage rapide des résultats pertinents
2. **Flexibilité** : Combinaison de plusieurs critères de filtrage
3. **Cas d'usage spécifiques** : Filtres prédéfinis pour SPF, DMARC, DKIM
4. **Interface intuitive** : Mise à jour en temps réel des résultats
5. **Performance** : Filtrage côté client sans nouvelle requête DNS

## Compatibilité

- Compatible avec tous les fichiers CSV existants
- Aucune modification requise des fichiers de configuration
- Rétrocompatible avec les versions précédentes

## Développement futur

Améliorations possibles :
- Export des résultats filtrés en CSV
- Sauvegarde des filtres favoris
- Filtres par serveur DNS spécifique
- Statistiques sur les résultats filtrés
- Filtres par expressions régulières

