# Test de Calibration des Ponts & Pressure Advance pour OrcaSlicer (Compatible Bed Mesh Adaptatif)

*[Read in English](README.md)*

Un test paramétrique de calibration des ponts accompagné d'un plugin natif **OrcaSlicer 2.5+** pour **Klipper**.

### Pourquoi ce test ?
Les tests de *Pressure Advance* plats intégrés à OrcaSlicer (*Lignes* ou *Motif*) sont injectés directement sous forme de G-code brut lors du découpage. Comme il ne s'agit pas de véritables objets 3D, le **Bed Mesh Adaptatif** (`EXCLUDE_OBJECT` / maillage adaptatif Klipper) échoue souvent à détecter correctement leur zone d'impression.

Ce projet résout ce problème grâce à :
1. Une **semelle continue d'une seule couche au sol** qui garantit un palpage précis par le *Bed Mesh* adaptatif.
2. Des **travées de ponts décalées en hauteur** (`+0,20 mm` par pont) posées au-dessus de piliers supports pour un ancrage réaliste.
3. Un **plugin Python natif OrcaSlicer** qui injecte automatiquement les commandes `SET_PRESSURE_ADVANCE` à la hauteur Z exacte de chaque pont.

---

## 📁 Contenu du dépôt

| Fichier | Rôle |
| :--- | :--- |
| **`bridge_pa_pipeline_plugin.py`** | Plugin natif OrcaSlicer 2.5+ qui injecte les commandes PA Klipper par couche Z. |
| **`bridge_test_prototype.3mf`** | Modèle 3MF prêt à découper (6 ponts, portée 10 mm, largeur 2,4 mm, 0 paroi configuré). |
| **`bridge_test_prototype.f3d`** | Fichier source paramétrique Autodesk Fusion 360 (recommandé pour personnaliser facilement). |
| **`BridgeTestF3D.py`** | Script Python Fusion 360 permettant de générer le modèle 3D de zéro. |
| **`bridge_parameters.csv`** | Tableau des paramètres utilisateur Fusion 360 (séparateur virgule, format 6 colonnes). |

---

## 🚀 Tutoriel 1 : Mode Facile (Utiliser le modèle 3MF prêt à l'emploi)

Utilisez cette méthode pour calibrer immédiatement le *Pressure Advance* de vos ponts sans ouvrir de logiciel CAO.

### Étape 1 : Installer le plugin dans OrcaSlicer
1. Téléchargez `bridge_pa_pipeline_plugin.py`.
2. Ouvrez **OrcaSlicer** (v2.5.0 ou plus récent) et allez dans **Fichier > Plugins**.
3. Cliquez sur la flèche à côté de *Parcourir les plugins* > **Installer un plugin local**, puis sélectionnez `bridge_pa_pipeline_plugin.py`.
4. Cochez la case **Activer** à côté de **Bridge PA Pipeline Injector**.

![Plugin Installé](images/01_plugin_installed.png)

### Étape 2 : Importer le modèle 3MF
1. Glissez-déposez `bridge_test_prototype.3mf` sur le plateau.
2. **Fenêtres d'importation importantes :**
   * Lorsque OrcaSlicer demande si les dimensions sont en **pouces** (*convertir les pouces en millimètres ?*), cliquez sur **Non**.
   * Lorsque OrcaSlicer demande s'il faut charger le fichier comme un **objet unique à plusieurs parties**, cliquez sur **Oui**.
3. Vérifiez que votre **Hauteur de couche** et votre **Hauteur de première couche** sont bien réglées sur **`0.20 mm`**.

### Étape 3 : Activer et configurer le plugin
1. Allez dans **Traitement > Global > Autres** et descendez jusqu'à **Plugin de pipeline de découpe**.
2. Cliquez sur **`+ Ajouter un plugin`** et sélectionnez **Bridge PA Calibration (Klipper)**.

![Ajout du Plugin Pipeline](images/02_pipeline_add.png)

3. Cliquez sur **`Configure...`** juste en dessous pour régler votre plage de PA (par défaut : `0.00` à `0.10` avec un pas de `0.02`) :
   ```json
   {
     "pa_start": 0.00,
     "pa_step": 0.02,
     "start_z": 2.40,
     "layer_height": 0.20,
     "bridge_count": 6
   }
   ```
4. Cliquez sur **Découper le plateau** (*Slice plate*).

### Étape 4 : Comment vérifier le dégradé de Pressure Advance
* **Lors du découpage normal (aperçu du 3MF) :** L'aperçu 3D d'OrcaSlicer affiche une couleur de *Pressure Advance* uniforme sur toute la pièce, car les plugins de post-traitement s'exécutent *après* le calcul graphique de l'aperçu.

![Aperçu Uniforme Avant Export](images/03_preview_before_gcode.png)

* **Vérification dans le G-code exporté :** Pour visualiser le dégradé de PA dans OrcaSlicer, cliquez sur **Exporter le fichier G-code**, puis glissez-déposez le fichier `.gcode` exporté dans OrcaSlicer et sélectionnez **Pressure Advance** dans la légende en haut à droite. Chaque pont affichera clairement sa propre valeur de PA :

![Dégradé PA Vérifié dans le G-code](images/04_preview_gcode_pa.png)

---

## 🛠️ Tutoriel 2 : Mode Personnalisé (Générer votre propre modèle dans Fusion 360)

Si vous souhaitez tester des portées plus longues (ex. 20 mm ou 40 mm), davantage de ponts ou une hauteur de piliers différente, il est préférable d'éditer directement le fichier **`.f3d`** fourni, ou de régénérer la pièce par script.

### Option A : Modifier le fichier `.f3d` (Recommandé)
1. Ouvrez `bridge_test_prototype.f3d` dans **Autodesk Fusion 360**.
2. Allez dans **Modifier > Modifier les paramètres** (*Modify > Change Parameters*) et ajustez vos dimensions (`bridge_length`, `beam_width`, `pillar_height`, etc.).
3. Faites un clic droit sur le composant racine tout en haut de l'arborescence à gauche > **Enregistrer au format maillage** (*Save As Mesh*) > choisissez **3MF**.

### Option B : Générer de zéro avec le script et le fichier CSV
1. Ouvrez une conception vierge dans **Fusion 360**.
2. Allez dans **Modifier > Modifier les paramètres**, cliquez sur **Importer**, et chargez `bridge_parameters.csv`.
3. Appuyez sur `Maj + S` (**Utilitaires > Scripts et compléments**), créez ou sélectionnez `BridgeTestF3D.py`, puis cliquez sur **Exécuter** (*Run*).

![Menu Scripts Fusion 360](images/05_fusion_scripts.png)

4. Une fois le modèle généré, faites un clic droit sur le composant racine > **Enregistrer au format maillage** > choisissez **3MF**.

![Modèle Généré dans Fusion 360](images/06_fusion_generated.png)

### Important : Synchroniser votre modèle personnalisé avec le plugin OrcaSlicer
1. **Fenêtres d'importation :** Lors du glisser-déposer de votre `.3mf` personnalisé dans OrcaSlicer, répondez **Non** à la conversion depuis les pouces, et **Oui** au chargement comme objet unique à plusieurs parties.
2. **Mettre 0 paroi sur les ponts :** Passez dans l'onglet **Objets** à gauche, sélectionnez tous les sous-objets `Bridge_X` (ou `Bridge X`), et réglez **Boucles de paroi = `0`**, **Coques supérieures = `0`**, et **Densité de remplissage = `100%`** afin que chaque pont soit imprimé uniquement en lignes parallèles sans contours.
3. **Mettre à jour `start_z` et `bridge_count` dans le plugin :** Si vous avez modifié `base_thickness`, `pillar_height` ou `bridge_count` dans Fusion 360, cliquez sur **`Configure...`** sur le plugin dans OrcaSlicer et recalculez `start_z` avec cette formule :
   $$\text{start\_z} = \text{base\_thickness} + \text{pillar\_height} + \text{layer\_height}$$
   *(Par exemple, si vous avez passé `pillar_height` à `4.0 mm` avec une semelle de `0.2 mm` et une hauteur de couche de `0.2 mm`, indiquez `"start_z": 4.40`).*
