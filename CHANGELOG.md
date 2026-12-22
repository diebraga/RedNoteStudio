# Journal de conception de RedNote Studio

## 22 décembre 2026 — Du montage à la programmation sur iPhone

Méthode de [Craft Anything](https://github.com/storytold/craft-anything) appliquée manuellement en mode clean room. Observer les écrans et les résultats visibles, proposer une interface originale, comparer chaque résultat et consigner les écarts. Aucun jeton, cookie, code de plateforme ou identifiant de compte dans ce fichier. Les confirmations individuelles restent dans Suivi.

### Montage observé sur le Mac

1. Sélectionner le dernier enregistrement Bubblegum demandé. Afficher durée et aperçu avant de le retenir. Ici, seul le fichier de 342 secondes a été utilisé. Garder l’original.
2. Extraire le son mono à 16 kHz avec FFmpeg. Recouper la transcription Whisper avec les phrases visibles de Duolingo. La transcription répétait à tort une phrase sur plusieurs exercices. Le texte affiché sert de référence pour les sous-titres. Ne pas inventer de correction pour un exercice uniquement audio.
3. Distinguer les leçons par les changements d’écran. Retirer menus, blancs et consignes répétées. Conserver la réponse, les hésitations expressives et le visage. Écouter les raccords, notamment les fins de phrase. Deux coupes ont dû être rallongées. Les décisions de coupe de ce lot sont manuelles.
4. Rendre une vidéo verticale par sujet, écran en haut, bandeau derrière le visage, chinois et pinyin à gauche. Pour un enregistrement composite, contrôler le cadrage avant de réutiliser les coordonnées. Exporter H.264 et AAC 48 kHz en MP4 1080 × 1920 à 30 images/s. Vérifier décodage, synchronisation, durée et échantillons visuels. Résultats du jour 6 en secondes — 27,77, 32,03 et 26,23.
5. Générer le nom avec naming.next_export. Conserver uniquement les MP4 finaux dans Videos. Exécuter ./rednote inspect NUMERO et comparer nom, empreinte et historique. Un fichier non vérifié nécessite une recherche de doublons. Un export ne déclenche aucun envoi.

### Préparer le lot

Attribuer le jour à la série entière, même si un créneau dépasse minuit. Vérifier le dernier jour publié et les programmations sur chaque compte. Présenter le titre Day N | suivi du sujet chinois, la description chinoise, la question de prononciation puis les hashtags. Montrer la traduction à l’utilisateur. Séparer les autorisations de transfert, de publication immédiate et de programmation. Conserver le fuseau Europe/Dublin et l’instant UTC pour chaque créneau. Vérifier la date après conversion.

### RedNote Creator — observations

Vérifier le compte dans Chrome puis 笔记管理 et 定时发布. Les quatre titres du jour 5 étaient visibles et la file vide. Dans 发布笔记 choisir 上传视频. Sélectionner le MP4 exact avec Cmd + Maj + G dans la fenêtre macOS. Contrôler la sélection avant de valider. Attendre la détection HD. La saisie directe a perdu le chinois du titre. Coller chaque champ séparément et vérifier le texte complet dans l’aperçu mobile, y compris la question et les tags. Contrôler 公开可见. Pour le premier clip, 发布 a donné 发布成功 puis un retour au formulaire. Contrôler ensuite la modération dans le gestionnaire. Si le navigateur change d’onglet, vérifier le compte et le champ actif avant de reprendre.

Pour différer, cocher 定时发布, lire le fuseau affiché, saisir la date et l’heure, puis relire la valeur et le bouton 定时发布. Le champ proposait une heure d’avance. Sur ce Mac il affichait America/Fortaleza. Le message 发布成功 apparaît aussi pour une programmation. Dans 笔记管理, vérifier le premier titre sous 已发布 et les deux lignes 定时发布 avec leurs dates. La mention 审核中 a disparu au rechargement pour le troisième titre. Garder les deux horaires au statut programmé jusqu’à diffusion vérifiée.

### TikTok Studio — observations

Dans Posts, rapprocher les liens des derniers posts de l’historique. Le nom de profil affiché différait du guide, les identifiants correspondaient. Upload → Select video. Vérifier le nom, 1080P et Uploaded. Remplacer le nom par défaut de Description par le titre, un saut de ligne, le texte puis les tags. Relire toute la légende, la visibilité Everyone et la durée. Garder la couverture et l’audio d’origine.

- Immédiat — When to post → Now → Post. Vérifier le lien individuel dans Posts.
- Différé — Schedule, date, heure et GMT−3 Local Time. Les minutes avancent de cinq en cinq. Les deux colonnes défilent indépendamment. Le champ extérieur garde l’ancienne heure jusqu’à fermeture. Quitter le sélecteur puis relire heure, date et fuseau avant Schedule. Ne pas réutiliser de coordonnées fixes. Une modification de couverture ouverte par accident a été annulée. Vérifier dans Posts un lien différent par vidéo et les horaires complets.

### Instagram — observations

Dans Meta Business Suite → Content, contrôler Published et Scheduled. Create reel → Share to. Vérifier que la sélection contient uniquement Instagram même si le libellé mentionne Facebook. Add video, un seul fichier. Vérifier le nom et 1080 × 1920. Coller le même bloc dans Caption reel. Attendre 100 % et le bouton Next actif en bas, distinct du bouton des miniatures. Next puis Next sans modification audio. Vérifier Instagram reel preview et Public.

- Immédiat — Share now → Share. Dans Published vérifier titre, durée de 28 secondes et identifiant.
- Différé — Schedule → Date picker → heures, minutes et PM. Contrôler chaque champ avant Schedule. Meta affiche la même confirmation générique dans les deux cas. La file semblait vide pendant le chargement. Après actualisation, Scheduled indiquait les deux horaires, Public et Not a crosspost. Processing peut rester visible pendant le traitement. Ne pas renvoyer.

### Proposition iOS à tester

1. Importer une vidéo depuis Photos ou Fichiers. Montrer les séquences, proposer les coupes et permettre de rallonger une phrase. Prévisualiser à taille de téléphone avec visage, son et sous-titres. Comparer avec les trois MP4 de référence avant de valider le montage.
2. Présenter trois cartes avec miniature, durée, jour, texte et traduction. Prévoir de grandes commandes accessibles à VoiceOver et au contrôle vocal. Afficher par destination le compte, le public, la date complète et les deux fuseaux. Prévoir une validation explicite du lot.
3. Première version à tester — exporter le MP4, copier la légende et guider vers le compositeur officiel de chaque plateforme. Prévoir des boutons séparés pour le titre et le corps RedNote. Une feuille de partage fermée ne prouve aucun envoi. Si la programmation native manque, proposer un rappel clairement identifié et garder le statut à faire. Vérifier séparément sur iPhone la prise en charge de chaque compte, des liens, du partage et des API officielles. Aucune publication autonome sur iOS n’a été démontrée.
4. Conserver localement un enregistrement par compte, plateforme et empreinte du MP4 avec jour, texte approuvé, action, instant UTC, fuseau, état, lien éventuel et dernière vérification. Distinguer transfert, traitement, modération, programmation, publication, refus et résultat inconnu. Après interruption ou perte de réseau, consulter la plateforme avant de réessayer. Ne jamais transformer un créneau expiré en envoi immédiat.
5. Critères de validation — trois sujets, neuf lignes distinctes, trois publications vérifiées et six horaires confirmés. Tester le passage de minuit, les caractères chinois et emoji, la sélection d’un mauvais compte, une double pression, un transfert interrompu et une confirmation retardée. Le 22 décembre à 20 h 20 et 22 h 20 à Fortaleza correspond au 22 à 23 h 20 et au 23 à 1 h 20 à Dublin. Tous conservent Day 6. Tester les changements saisonniers séparément.
