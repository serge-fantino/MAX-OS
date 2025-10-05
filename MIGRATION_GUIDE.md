# Guide de Migration des Schémas Weaviate

## 🎯 Philosophie

Le système est maintenant **NON-DESTRUCTIF** par défaut :
- Les données existantes sont **toujours préservées**
- Les nouvelles collections sont créées automatiquement au démarrage
- Les collections existantes ne sont **jamais supprimées** automatiquement

## 🔄 Ajouter une nouvelle propriété à une collection existante

### Option 1 : Automatique (Recommandé)
Weaviate crée automatiquement les nouvelles propriétés quand tu les utilises.

**Exemple** : Si tu ajoutes `location` aux tâches dans le schéma et que tu relances l'app :
1. Les anciennes tâches auront `location = ""` (valeur vide)
2. Les nouvelles tâches auront la valeur que tu définis
3. **Aucune donnée n'est perdue**

### Option 2 : Vérification manuelle
Utilise le script de migration pour voir ce qui manque :

```bash
python migrate_schema.py
```

Ce script :
- ✅ Ne supprime rien
- ✅ Liste les propriétés manquantes
- ✅ Te dit si tout est à jour

## 🗑️ Supprimer et recréer (Destructif)

⚠️ **Utilise UNIQUEMENT si nécessaire** :

```bash
python reset_collections.py
```

Le script va maintenant demander confirmation avant de supprimer quoi que ce soit.

**Quand l'utiliser ?**
- Tu veux repartir de zéro en développement
- Tu as changé un type de données incompatible (ex: `text` → `number`)
- Tu veux nettoyer complètement la base

## 📊 Types de changements de schéma

### ✅ Changements compatibles (non-destructifs)
Ces changements peuvent être faits sans perdre de données :

1. **Ajouter une nouvelle propriété**
   ```python
   # Ajouter "location" à Task
   {
       "name": "location",
       "dataType": ["text"],
       ...
   }
   ```
   → Les objets existants auront une valeur vide

2. **Ajouter une nouvelle collection**
   ```python
   # Ajouter la collection Location
   get_location_schema()
   ```
   → Crée la nouvelle collection, les autres restent intactes

3. **Modifier une description**
   ```python
   "description": "Nouvelle description"
   ```
   → N'affecte pas les données

### ⚠️ Changements incompatibles (nécessitent reset)
Ces changements nécessitent de recréer la collection :

1. **Changer le type de données**
   ```python
   # Avant
   "dataType": ["text"]
   # Après
   "dataType": ["number"]
   ```

2. **Changer le vectorizer**
   ```python
   # Avant
   "vectorizer": "text2vec-cohere"
   # Après  
   "vectorizer": "none"
   ```

3. **Supprimer une propriété requise**

## 🔧 Workflow de développement

### Développement local
```bash
# 1. Modifier les schémas dans schemas.py
nano backend/database/schemas.py

# 2. Vérifier ce qui va changer
python migrate_schema.py

# 3. Si changement compatible : redémarrer l'app
./run.sh

# 4. Si changement incompatible : reset (avec confirmation)
python reset_collections.py
```

### Production (avec données importantes)

```bash
# 1. TOUJOURS faire une sauvegarde avant
# (export des données depuis Weaviate Console)

# 2. Vérifier les changements
python migrate_schema.py

# 3. Si compatible : déployer normalement
# Les nouvelles propriétés seront créées automatiquement

# 4. Si incompatible : planifier une maintenance
# - Exporter les données
# - Reset les collections
# - Réimporter les données
```

## 🛡️ Sauvegardes

### Méthode 1 : Weaviate Console
1. Aller sur https://console.weaviate.cloud/
2. Sélectionner ton cluster
3. Aller dans "Data" → "Export"
4. Télécharger le backup

### Méthode 2 : Script Python (à créer)
```python
# backup_data.py (à créer si besoin)
# Exporte toutes les données en JSON
```

## 📝 Exemple pratique

### Scénario : Ajouter le champ "location" aux tâches

```python
# 1. Modifier schemas.py
{
    "name": "location",
    "dataType": ["text"],
    "description": "Lieu de la tâche",
    "indexFilterable": True,
    "indexSearchable": True
}

# 2. Modifier weaviate_client.py - create_task()
def create_task(..., location: Optional[str] = None):
    properties = {
        ...
        "location": location or "",
    }

# 3. Relancer l'application
./run.sh

# 4. Vérifier
python migrate_schema.py
# → Devrait montrer que "location" existe maintenant
```

**Résultat** :
- ✅ Tâches anciennes : `location = ""`
- ✅ Nouvelles tâches : `location = "Bureau"` (par exemple)
- ✅ Aucune donnée perdue !

## 🎓 Bonnes pratiques

1. **Toujours ajouter avec valeurs par défaut**
   ```python
   "location": location or ""  # Pas None
   ```

2. **Tester en local d'abord**
   - Utilise `reset_collections.py` librement en dev
   - Sois prudent en production

3. **Documenter les migrations**
   - Note les changements dans CHANGELOG.md
   - Explique pourquoi c'était nécessaire

4. **Versionner les schémas**
   - Commit chaque changement de schéma
   - Tag les versions importantes

## 🆘 En cas de problème

### "PropertyNotFoundError"
→ Une propriété manque dans le schéma
→ Solution : Ajoute-la dans `schemas.py` et redémarre

### "Les données sont corrompues"
→ Tu as peut-être changé un type incompatible
→ Solution : Restaure depuis backup ou reset

### "Je veux revenir en arrière"
→ Utilise `reset_collections.py` (perte de données)
→ Ou restaure depuis backup

## 📞 Support

En cas de doute :
1. Lance `python migrate_schema.py` pour voir l'état
2. Consulte les logs dans `assistant.log`
3. Vérifie Weaviate Console pour voir les collections

