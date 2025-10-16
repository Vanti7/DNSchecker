# Mode Consultation Simple vs Vérification de Propagation

## Vue d'ensemble

DNSchecker propose deux modes de fonctionnement :
1. **Mode Consultation Simple** : Affiche simplement les enregistrements DNS actuels
2. **Mode Vérification de Propagation** : Vérifie si une valeur spécifique est propagée sur tous les serveurs

## Mode Consultation Simple

### Quand l'utiliser ?

- Vous voulez simplement voir les enregistrements DNS actuels
- Vous n'avez pas de valeur attendue à vérifier
- Vous voulez une réponse rapide sans calcul de propagation
- Vous faites une exploration ou un audit DNS

### Comment l'activer ?

1. **Ne cochez PAS** la case "Vérifier la propagation"
2. La colonne "Valeur" devient optionnelle
3. Lancez la vérification

### Exemple de résultat

```
📖 Mode: Consultation simple (sans vérification de propagation)
🔍 [1/3] google.com (A)
  ℹ️  Google: 142.250.185.46
  ℹ️  Cloudflare: 142.250.185.46
  ℹ️  OpenDNS: 142.250.185.46
```

### Avantages

- ✅ **Rapide** : Pas de calcul de propagation
- ✅ **Simple** : Pas besoin de valeur attendue
- ✅ **Clair** : Affiche directement les résultats
- ✅ **Flexible** : Idéal pour l'exploration

## Mode Vérification de Propagation

### Quand l'utiliser ?

- Vous venez de modifier un enregistrement DNS
- Vous voulez vérifier si le changement est propagé partout
- Vous avez une valeur spécifique à vérifier
- Vous voulez un pourcentage de propagation

### Comment l'activer ?

1. **Cochez** la case "Vérifier la propagation"
2. La colonne "Valeur" devient **obligatoire**
3. Remplissez la colonne avec la valeur attendue
4. Lancez la vérification

### Exemple de résultat

```
🔍 Mode: Vérification de propagation DNS
🔍 [1/3] example.com (A)
  ✅ Google: 192.168.1.1
  ✅ Cloudflare: 192.168.1.1
  ⏳ OpenDNS: 192.168.1.2

📊 Propagation: 67% ⏳ EN COURS
```

### Avantages

- ✅ **Précis** : Indique exactement où la propagation est complète
- ✅ **Pourcentage** : Donne un taux de propagation
- ✅ **Visuel** : Icônes ✅ et ⏳ pour voir rapidement l'état
- ✅ **Suivi** : Idéal pour suivre une migration DNS

## Comparaison

| Critère | Consultation Simple | Vérification Propagation |
|---------|---------------------|-------------------------|
| **Colonne Valeur** | Optionnelle | Obligatoire |
| **Vitesse** | Rapide | Normale |
| **Calcul propagation** | Non | Oui |
| **Pourcentage** | Non | Oui |
| **Icônes état** | ℹ️ (info) | ✅ ⏳ (succès/attente) |
| **Cas d'usage** | Exploration | Vérification changement |

## Exemples pratiques

### Exemple 1 : Explorer les DNS d'un domaine

**Objectif** : Voir tous les enregistrements DNS de `example.com`

**Mode** : Consultation Simple

**CSV** :
```csv
domain,type
example.com,A
example.com,TXT
example.com,MX
example.com,NS
```

**Résultat** : Affiche tous les enregistrements sans vérification

### Exemple 2 : Vérifier un changement d'IP

**Objectif** : Vérifier que la nouvelle IP `192.168.1.100` est propagée

**Mode** : Vérification de Propagation

**CSV** :
```csv
domain,type,value
example.com,A,192.168.1.100
```

**Résultat** : Indique sur quels serveurs la nouvelle IP est visible

### Exemple 3 : Audit rapide de plusieurs domaines

**Objectif** : Voir les MX de 50 domaines rapidement

**Mode** : Consultation Simple

**CSV** :
```csv
domain,type
domain1.com,MX
domain2.com,MX
domain3.com,MX
...
```

**Résultat** : Liste rapide de tous les serveurs MX

### Exemple 4 : Vérifier un déploiement SPF

**Objectif** : Vérifier que le nouveau SPF est propagé

**Mode** : Vérification de Propagation

**CSV** :
```csv
domain,type,value
example.com,TXT,v=spf1 include:_spf.google.com ~all
```

**Résultat** : Pourcentage de propagation du nouveau SPF

## Sélection des serveurs DNS

### Pourquoi choisir les serveurs ?

- **Performance** : Interroger moins de serveurs = plus rapide
- **Pertinence** : Tester uniquement les serveurs qui vous intéressent
- **Débogage** : Isoler un serveur DNS problématique
- **Géographie** : Tester des serveurs spécifiques à une région

### Serveurs disponibles

Par défaut, DNSchecker propose 8 serveurs DNS :

| Serveur | IP | Utilisation |
|---------|-----|-------------|
| **Google** | 8.8.8.8 | Mondial, très utilisé |
| **Google Secondary** | 8.8.4.4 | Backup Google |
| **Cloudflare** | 1.1.1.1 | Rapide, privé |
| **Cloudflare Secondary** | 1.0.0.1 | Backup Cloudflare |
| **OpenDNS** | 208.67.222.222 | Filtrage contenu |
| **OpenDNS Secondary** | 208.67.220.220 | Backup OpenDNS |
| **ns1.cetsi.fr** | 91.151.64.234 | Serveur français |
| **ns2.cetsi.eu** | 91.151.65.234 | Serveur européen |

### Comment sélectionner ?

1. **Tout sélectionner** : Cliquez sur "✅ Tout sélectionner"
2. **Tout désélectionner** : Cliquez sur "❌ Tout désélectionner"
3. **Sélection personnalisée** : Cochez/décochez individuellement

### Cas d'usage

#### Vérification rapide (1 serveur)

Pour un test rapide, sélectionnez uniquement Google :
- ✅ Google
- ❌ Tous les autres

**Avantage** : Résultat quasi instantané

#### Vérification standard (3-4 serveurs)

Pour une vérification normale :
- ✅ Google
- ✅ Cloudflare
- ✅ OpenDNS
- ❌ Les autres

**Avantage** : Bon équilibre vitesse/fiabilité

#### Vérification complète (tous les serveurs)

Pour une vérification exhaustive :
- ✅ Tous les serveurs

**Avantage** : Vue complète de la propagation mondiale

#### Test géographique

Pour tester la propagation en Europe :
- ✅ ns1.cetsi.fr
- ✅ ns2.cetsi.eu
- ❌ Les autres

**Avantage** : Focus sur une région spécifique

## Workflow recommandés

### Workflow 1 : Changement DNS simple

1. **Avant le changement** :
   - Mode : Consultation Simple
   - Serveurs : 1-2 serveurs
   - Action : Noter les valeurs actuelles

2. **Après le changement** :
   - Mode : Vérification de Propagation
   - Serveurs : Tous
   - Action : Vérifier la propagation

3. **Suivi** :
   - Relancer toutes les 5 minutes
   - Observer le pourcentage augmenter

### Workflow 2 : Audit DNS rapide

1. **Configuration** :
   - Mode : Consultation Simple
   - Serveurs : Google uniquement
   - Source : CSV avec tous les domaines

2. **Exécution** :
   - Lancer la vérification
   - Utiliser les filtres pour analyser

3. **Export** :
   - Copier les résultats
   - Analyser dans Excel

### Workflow 3 : Migration DNS complexe

1. **Phase 1 - État initial** :
   - Mode : Consultation Simple
   - Serveurs : Tous
   - Action : Documenter l'état actuel

2. **Phase 2 - Changement** :
   - Effectuer les modifications DNS

3. **Phase 3 - Vérification** :
   - Mode : Vérification de Propagation
   - Serveurs : Tous
   - Action : Suivre la propagation

4. **Phase 4 - Validation** :
   - Attendre 100% de propagation
   - Vérifier avec filtres SPF/DMARC si applicable

## Conseils et astuces

### Pour la vitesse

- ✅ Mode Consultation Simple
- ✅ 1-2 serveurs DNS seulement
- ✅ Désactiver les filtres pendant la vérification

### Pour la fiabilité

- ✅ Mode Vérification de Propagation
- ✅ Tous les serveurs DNS
- ✅ Attendre 100% avant de valider

### Pour le débogage

- ✅ Mode Consultation Simple
- ✅ Tester serveur par serveur
- ✅ Comparer les résultats

### Pour la production

- ✅ Mode Vérification de Propagation
- ✅ Minimum 4-5 serveurs DNS
- ✅ Vérifier plusieurs fois à intervalle régulier

## Questions fréquentes

### Q : Quel mode dois-je utiliser par défaut ?

**R :** Mode Consultation Simple pour l'exploration, Vérification de Propagation pour valider des changements.

### Q : Combien de serveurs DNS dois-je sélectionner ?

**R :** 
- Test rapide : 1-2 serveurs
- Usage normal : 3-4 serveurs
- Production : Tous les serveurs

### Q : Le mode consultation est-il moins précis ?

**R :** Non, il affiche les mêmes données. Il ne calcule simplement pas la propagation.

### Q : Puis-je changer de mode en cours de vérification ?

**R :** Non, vous devez relancer une nouvelle vérification.

### Q : Les serveurs DNS sélectionnés sont-ils sauvegardés ?

**R :** Non, la sélection est réinitialisée à chaque démarrage (tous sélectionnés par défaut).

### Q : Pourquoi certains serveurs montrent des résultats différents ?

**R :** C'est normal ! Cela indique que la propagation DNS n'est pas encore complète.

### Q : Combien de temps prend la propagation DNS ?

**R :** Généralement 5 minutes à 48 heures, selon le TTL et les serveurs.

## Support

Pour toute question sur les modes de consultation ou la sélection des serveurs DNS, consultez la documentation ou ouvrez une issue sur GitHub.

