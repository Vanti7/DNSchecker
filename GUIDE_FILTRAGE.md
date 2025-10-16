# Guide d'utilisation de DNSchecker

## Introduction

DNSchecker vous permet de vérifier la propagation DNS de vos domaines et de filtrer les résultats de manière avancée. Vous pouvez charger des domaines depuis un fichier CSV ou les saisir manuellement. Ce guide vous explique comment utiliser toutes ces fonctionnalités.

## Méthodes de saisie

### Méthode 1 : Saisie manuelle

La saisie manuelle est idéale pour vérifier rapidement quelques domaines sans créer de fichier CSV.

#### Comment ajouter un domaine manuellement :

1. Dans la section "✍️ Saisie manuelle"
2. Entrez le nom de domaine (ex: `google.com`)
3. Sélectionnez le type d'enregistrement (A, TXT, MX, etc.)
4. (Optionnel) Entrez une valeur attendue
5. Cliquez sur "➕ Ajouter" ou appuyez sur Entrée

**Astuces :**
- Vous pouvez ajouter autant de domaines que vous voulez
- Utilisez "🗑️ Supprimer sélection" pour retirer un domaine
- Utilisez "🧹 Tout effacer" pour recommencer à zéro
- Appuyez sur la touche `Delete` pour supprimer rapidement

### Méthode 2 : Fichier CSV

Le fichier CSV est pratique pour vérifier de nombreux domaines en une fois.

#### Format du CSV :

```csv
domain,type,value
example.com,TXT,
example.org,A,
```

### Méthode 3 : Combinaison CSV + Saisie manuelle

Vous pouvez combiner les deux méthodes ! Par exemple :
- Charger une liste de 50 domaines depuis un CSV
- Ajouter manuellement 3 domaines supplémentaires
- Lancer la vérification : les 53 domaines seront vérifiés

## Cas d'usage pratique

### Scénario : Vérifier rapidement un domaine (Saisie manuelle)

Vous voulez vérifier rapidement les enregistrements DNS de `example.com`.

#### Étape 1 : Saisie manuelle

1. Lancez DNSchecker
2. Dans "✍️ Saisie manuelle" :
   - Domaine: `example.com`
   - Type: `A`
   - Cliquez "➕ Ajouter"
3. Ajoutez d'autres types si besoin (TXT, MX, etc.)
4. Cliquez sur "🚀 Vérifier la Propagation"

### Scénario : Vérifier les SPF de plusieurs domaines (CSV)

Vous avez une liste de 100 domaines et vous voulez vérifier uniquement leurs enregistrements SPF.

#### Étape 1 : Préparer votre fichier CSV

Créez un fichier CSV avec vos domaines :

```csv
domain,type,value
example.com,TXT,
example.org,TXT,
example.net,TXT,
```

**Note** : Mettez "TXT" comme type car les SPF sont des enregistrements TXT.

#### Étape 2 : Charger et vérifier

1. Lancez DNSchecker
2. Cliquez sur "Charger CSV"
3. Sélectionnez votre fichier
4. Vérifiez le mapping des colonnes (normalement détecté automatiquement)
5. Cliquez sur "Prévisualiser"
6. Cliquez sur "🚀 Vérifier la Propagation"

#### Étape 3 : Filtrer les résultats

Une fois la vérification terminée, la section "🔍 Filtres DNS" apparaît.

Pour voir uniquement les SPF :
1. Sélectionnez le filtre prédéfini "SPF uniquement"
2. Les résultats affichent maintenant uniquement les enregistrements contenant `v=spf1`

### Scénario : Trouver tous les domaines utilisant Google comme serveur mail

#### Étape 1 : Préparer votre CSV

```csv
domain,type,value
example.com,MX,
example.org,MX,
example.net,MX,
```

#### Étape 2 : Vérifier et filtrer

1. Chargez le fichier et lancez la vérification
2. Dans la section filtres :
   - Décochez tous les types sauf "MX"
   - Dans "Recherche dans le contenu", tapez "google.com"
3. Vous voyez maintenant uniquement les domaines dont les MX pointent vers Google

### Scénario : Vérifier la configuration email complète (SPF + DMARC + DKIM)

#### Étape 1 : Préparer votre CSV avec tous les types

```csv
domain,type,value
example.com,TXT,
example.com,MX,
_dmarc.example.com,TXT,
default._domainkey.example.com,TXT,
```

#### Étape 2 : Vérifier tout

1. Lancez la vérification complète
2. Vous obtenez tous les résultats

#### Étape 3 : Analyser par type

**Pour voir les SPF :**
- Sélectionnez "SPF uniquement"

**Pour voir les DMARC :**
- Sélectionnez "DMARC uniquement"

**Pour voir les DKIM :**
- Sélectionnez "DKIM uniquement"

**Pour voir uniquement les TXT :**
- Décochez tous les types sauf "TXT"
- Sélectionnez "Aucun" dans les filtres prédéfinis

## Combinaison de filtres

Vous pouvez combiner plusieurs filtres :

### Exemple : TXT contenant "include"

1. Cochez uniquement "TXT" dans les types
2. Tapez "include" dans la recherche de contenu
3. Résultat : tous les enregistrements TXT contenant le mot "include"

### Exemple : Tous les enregistrements sauf les A et AAAA

1. Décochez "A" et "AAAA"
2. Laissez les autres types cochés
3. Résultat : MX, TXT, NS, SOA, PTR, CNAME

## Astuces

### 💡 Astuce 1 : Recherche rapide

La recherche dans le contenu se met à jour en temps réel pendant que vous tapez. Pas besoin d'appuyer sur Entrée !

### 💡 Astuce 2 : Effacer les filtres

Le bouton "Effacer filtres" réinitialise tous les filtres et affiche à nouveau tous les résultats.

### 💡 Astuce 3 : Compteur de résultats

Le label en bas de la section filtres vous indique combien de résultats correspondent à vos critères :
```
📊 15 résultat(s) sur 50 total
```

### 💡 Astuce 4 : Filtres prédéfinis intelligents

Les filtres prédéfinis (SPF, DMARC, DKIM) :
- Filtrent automatiquement par type TXT
- Recherchent le bon préfixe de version
- Sont insensibles à la casse

## Questions fréquentes

### Q : Les filtres modifient-ils les résultats DNS ?

**R :** Non, les filtres ne font qu'afficher/masquer les résultats. Les données DNS complètes restent en mémoire.

### Q : Puis-je exporter les résultats filtrés ?

**R :** Actuellement, vous pouvez copier les résultats affichés depuis la zone de texte. L'export CSV des résultats filtrés est prévu pour une future version.

### Q : Les filtres fonctionnent-ils pendant la vérification ?

**R :** Non, les filtres apparaissent après la vérification complète. Cela permet de filtrer rapidement sans relancer de requêtes DNS.

### Q : Puis-je sauvegarder mes filtres favoris ?

**R :** Cette fonctionnalité n'est pas encore disponible mais est prévue pour une future version.

### Q : La recherche est-elle sensible à la casse ?

**R :** Non, la recherche de contenu est insensible à la casse par défaut. "SPF" trouvera "spf", "Spf", "SPF", etc.

## Exemples de recherches utiles

| Recherche | Résultat |
|-----------|----------|
| `v=spf1` | Tous les enregistrements SPF |
| `v=DMARC1` | Tous les enregistrements DMARC |
| `include:` | Tous les SPF avec des includes |
| `~all` | SPF avec softfail |
| `-all` | SPF avec hardfail |
| `google.com` | Tout ce qui pointe vers Google |
| `cloudflare` | Tout ce qui utilise Cloudflare |
| `192.168` | Adresses IP privées |

## Support

Pour toute question ou suggestion concernant les filtres, n'hésitez pas à ouvrir une issue sur le dépôt GitHub.

## Prochaines fonctionnalités

- Export CSV des résultats filtrés
- Sauvegarde des filtres favoris
- Filtres par expressions régulières
- Statistiques sur les résultats filtrés
- Filtrage par serveur DNS spécifique

