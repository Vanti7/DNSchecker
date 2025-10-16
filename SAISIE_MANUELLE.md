# Guide de la Saisie Manuelle

## Vue d'ensemble

La fonctionnalité de saisie manuelle permet d'ajouter des domaines à vérifier directement dans l'interface, sans avoir besoin de créer un fichier CSV. C'est idéal pour des vérifications rapides ou pour compléter une liste CSV existante.

## Interface

La section "✍️ Saisie manuelle" se trouve juste en dessous de la section "📁 Fichier CSV" dans l'interface principale.

### Composants

1. **Champs de saisie** :
   - **Domaine** : Le nom de domaine à vérifier (ex: `google.com`)
   - **Type** : Le type d'enregistrement DNS (liste déroulante)
   - **Valeur attendue** : (Optionnel) La valeur à vérifier pour la propagation

2. **Bouton Ajouter** : Ajoute l'enregistrement à la liste

3. **Liste des enregistrements** : Affiche tous les domaines ajoutés manuellement

4. **Boutons d'action** :
   - **🗑️ Supprimer sélection** : Retire l'enregistrement sélectionné
   - **🧹 Tout effacer** : Supprime tous les enregistrements manuels
   - **Compteur** : Affiche le nombre d'enregistrements

## Utilisation

### Ajouter un enregistrement

**Méthode 1 : Avec la souris**
1. Entrez le domaine dans le champ "Domaine"
2. Sélectionnez le type d'enregistrement
3. (Optionnel) Entrez une valeur attendue
4. Cliquez sur "➕ Ajouter"

**Méthode 2 : Au clavier**
1. Entrez le domaine
2. Appuyez sur `Tab` pour passer au type
3. Sélectionnez le type avec les flèches
4. Appuyez sur `Tab` pour passer à la valeur
5. Entrez la valeur (ou laissez vide)
6. Appuyez sur `Entrée` pour ajouter

### Supprimer un enregistrement

**Méthode 1 : Avec la souris**
1. Cliquez sur l'enregistrement dans la liste
2. Cliquez sur "🗑️ Supprimer sélection"

**Méthode 2 : Au clavier**
1. Cliquez sur l'enregistrement dans la liste
2. Appuyez sur la touche `Delete`

### Effacer tous les enregistrements

1. Cliquez sur "🧹 Tout effacer"
2. Confirmez dans la boîte de dialogue

## Types d'enregistrements disponibles

| Type | Description | Exemple d'utilisation |
|------|-------------|----------------------|
| **A** | Adresse IPv4 | Vérifier l'IP d'un site web |
| **AAAA** | Adresse IPv6 | Vérifier l'IPv6 d'un site |
| **CNAME** | Alias de domaine | Vérifier les redirections |
| **MX** | Serveur de messagerie | Vérifier la configuration email |
| **TXT** | Enregistrement texte | Vérifier SPF, DMARC, DKIM |
| **NS** | Serveur de noms | Vérifier les nameservers |
| **SOA** | Start of Authority | Vérifier la zone DNS |
| **PTR** | Pointeur inverse | Vérifier le reverse DNS |

## Exemples pratiques

### Exemple 1 : Vérifier l'IP d'un site

```
Domaine: google.com
Type: A
Valeur attendue: (laisser vide)
```

### Exemple 2 : Vérifier un enregistrement SPF

```
Domaine: example.com
Type: TXT
Valeur attendue: v=spf1
```

### Exemple 3 : Vérifier un serveur mail

```
Domaine: example.com
Type: MX
Valeur attendue: mail.example.com
```

### Exemple 4 : Vérifier plusieurs types pour un même domaine

Ajoutez plusieurs enregistrements :

```
1. Domaine: example.com, Type: A
2. Domaine: example.com, Type: TXT
3. Domaine: example.com, Type: MX
```

## Combinaison avec CSV

Vous pouvez utiliser la saisie manuelle en complément d'un fichier CSV :

### Scénario : Ajouter des domaines à une liste CSV

1. Chargez votre fichier CSV (50 domaines)
2. Ajoutez manuellement 3 domaines supplémentaires
3. Lancez la vérification
4. **Résultat** : Les 53 domaines seront vérifiés ensemble

### Avantages de la combinaison

- **Flexibilité** : Ajoutez des exceptions sans modifier le CSV
- **Rapidité** : Testez un nouveau domaine sans recréer le fichier
- **Pratique** : Gardez votre CSV de base et ajoutez des variations

## Astuces et raccourcis

### Raccourcis clavier

| Touche | Action |
|--------|--------|
| `Entrée` | Ajouter l'enregistrement (depuis Domaine ou Valeur) |
| `Tab` | Passer au champ suivant |
| `Delete` | Supprimer l'enregistrement sélectionné |

### Bonnes pratiques

1. **Vérifiez l'orthographe** : Les noms de domaine sont sensibles à la casse
2. **Utilisez des FQDN** : Préférez `example.com` à `example`
3. **Testez d'abord** : Ajoutez un domaine, vérifiez, puis ajoutez les autres
4. **Sauvegardez en CSV** : Si vous avez beaucoup de domaines, créez un CSV

### Limitations

- La saisie manuelle ne sauvegarde pas les enregistrements entre les sessions
- Pour des listes importantes (>20 domaines), un CSV est plus pratique
- Les enregistrements manuels ne peuvent pas être exportés directement

## Dépannage

### Le bouton "Ajouter" ne fonctionne pas

**Cause** : Le champ domaine est vide
**Solution** : Entrez un nom de domaine valide

### L'enregistrement n'apparaît pas dans la liste

**Cause** : L'ajout a échoué silencieusement
**Solution** : Vérifiez que tous les champs requis sont remplis

### Je ne peux pas supprimer un enregistrement

**Cause** : Aucun enregistrement n'est sélectionné
**Solution** : Cliquez sur l'enregistrement dans la liste avant de supprimer

### Le compteur affiche 0 mais j'ai ajouté des domaines

**Cause** : Bug d'affichage rare
**Solution** : Relancez l'application

## Workflow recommandé

### Pour 1-5 domaines
→ Utilisez uniquement la saisie manuelle

### Pour 6-20 domaines
→ Saisie manuelle ou CSV selon votre préférence

### Pour 20+ domaines
→ Utilisez un fichier CSV

### Pour tester rapidement un domaine supplémentaire
→ Ajoutez-le manuellement à votre liste CSV existante

## Questions fréquentes

### Q : Puis-je sauvegarder mes enregistrements manuels ?

**R :** Actuellement, non. Les enregistrements manuels sont perdus à la fermeture de l'application. Utilisez un CSV pour sauvegarder vos listes.

### Q : Combien d'enregistrements puis-je ajouter manuellement ?

**R :** Il n'y a pas de limite technique, mais pour plus de 20 enregistrements, un CSV est recommandé.

### Q : Puis-je modifier un enregistrement après l'avoir ajouté ?

**R :** Non, vous devez le supprimer et le rajouter avec les bonnes valeurs.

### Q : Les enregistrements manuels sont-ils vérifiés en même temps que le CSV ?

**R :** Oui ! Tous les enregistrements (CSV + manuels) sont vérifiés ensemble.

### Q : Puis-je copier-coller une liste de domaines ?

**R :** Pas directement. Vous devez les ajouter un par un. Pour des listes importantes, créez un fichier CSV.

## Support

Pour toute question ou suggestion concernant la saisie manuelle, n'hésitez pas à ouvrir une issue sur le dépôt GitHub.

