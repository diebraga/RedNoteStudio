# Journal de conception de RedNote Studio

## 23 décembre 2026 — Publier depuis une application iOS

État — plan seulement, application iOS en pause. Aucun appel d’API développé ni testé. Aucun jeton, cookie, identifiant de compte ou enregistrement HAR dans ce fichier ni dans Git.

### Objectifs

1. Choisir un MP4 terminé sur l’iPhone, relire titre et description, puis publier sur Instagram, TikTok et RedNote sans ouvrir le Mac.
2. Garder une validation humaine par vidéo et par plateforme. Le montage reste séparé de la publication.
3. Utiliser uniquement les voies officielles, pour ne pas mettre les comptes en danger.

### Décision sur reverse-api-engineer

[L’outil](https://github.com/kalil0321/reverse-api-engineer) enregistre le trafic d’un site dans un navigateur, puis génère un client d’API. Il tourne sur ordinateur, pas sur iOS. Non retenu pour publier.

- RedNote a annoncé en mars 2026 le bannissement des comptes gérés par des outils d’IA ou dont les posts sont entièrement créés et publiés par eux ([China Daily](https://www.chinadailyhk.com/article/630610)). Texte original de RedNote non consulté.
- Selon des sources non officielles, les appels web de RedNote sont signés. Un client généré peut casser à chaque changement. Ne pas contourner ces protections.
- Une capture peut contenir des cookies de session.

### Voies retenues

| Plateforme | Voie | Serveur | Dernière action |
|---|---|---|---|
| Instagram | API officielle, compte professionnel | Oui | Notre app, après validation |
| TikTok | Share Kit iOS, ou brouillon par API | Non pour Share Kit, oui pour les brouillons | L’utilisateur, dans TikTok |
| RedNote | Feuille de partage iOS, à tester | Non | L’utilisateur, dans RedNote |

L’API directe de TikTok n’est pas retenue. Une app non auditée ne publie qu’en privé, et les [règles](https://developers.tiktok.com/doc/content-sharing-guidelines) refusent les outils réservés à ses propres comptes. Aucune API publique de publication RedNote trouvée.

### Appels Instagram

Source — [Content Publishing](https://developers.facebook.com/documentation/instagram-platform/content-publishing). Permissions avec Instagram Login — `instagram_business_basic` et `instagram_business_content_publish`.

| Étape | Appel | Points clés |
|---|---|---|
| Vérifier la limite | `GET graph.instagram.com/<VERSION>/<IG_ID>/content_publishing_limit` | 100 posts par 24 h glissantes. La même page cite aussi 50 pour les carrousels |
| Créer le conteneur | `POST graph.instagram.com/<VERSION>/<IG_ID>/media` | `media_type=REELS`, `video_url`, `caption`. Conserver l’`id` reçu |
| Suivre le traitement | `GET graph.instagram.com/<VERSION>/<CONTAINER_ID>?fields=status_code` | Attendre `FINISHED` avant de publier |
| Publier | `POST graph.instagram.com/<VERSION>/<IG_ID>/media_publish` | `creation_id` = conteneur. Conserver l’identifiant du post |

`video_url` doit être accessible publiquement au moment de l’appel. L’envoi direct du fichier passe par `upload_type=resumable` et `POST rupload.facebook.com/ig-api-upload/<VERSION>/<CONTAINER_ID>`, réservé aux apps utilisant Facebook Login for Business. Aucun paramètre de programmation trouvé dans ce guide. Prévoir que notre serveur appelle `media_publish` à l’heure choisie.

### Appels TikTok

Share Kit d’abord ([guide](https://developers.tiktok.com/doc/share-kit-ios-quickstart-v2)) — enregistrer le MP4 dans Photos, puis `TikTokShareRequest(localIdentifiers:mediaType:redirectURI:)` et `send`. Il faut une app déclarée chez TikTok, l’accès à Photos et un lien universel. Un retour `20015` signifie brouillon, pas publication.

Brouillons ensuite si besoin ([guide](https://developers.tiktok.com/doc/content-posting-api-get-started-upload-content)), avec la permission `video.upload` approuvée.

| Étape | Appel | Points clés |
|---|---|---|
| Ouvrir l’envoi | `POST open.tiktokapis.com/v2/post/publish/inbox/video/init/` | `source=FILE_UPLOAD`, un seul bloc jusqu’à 64 Mo. Conserver `publish_id` |
| Envoyer le MP4 | `PUT <upload_url>` | URL valable 1 heure |
| Suivre l’état | `POST open.tiktokapis.com/v2/post/publish/status/fetch/` | `SEND_TO_USER_INBOX` = à terminer dans TikTok. `PUBLISH_COMPLETE` = publié |

Maximum 5 brouillons en attente par 24 h. L’exemple d’envoi vidéo ne transmet pas de légende. Prévoir un bouton pour la copier.

### Notre API, appelée par l’app iOS

Proposition, uniquement pour Instagram au départ. Les secrets et jetons restent sur le serveur. L’app s’authentifie auprès de lui.

| Appel | Rôle |
|---|---|
| `POST /videos` | Recevoir le MP4 et son empreinte, refuser un doublon |
| `POST /posts` | Créer une publication avec vidéo, plateforme, jour, texte approuvé et heure UTC facultative |
| `GET /posts/<id>` | Lire l’état vérifié et l’identifiant du post |
| `DELETE /posts/<id>` | Annuler avant l’envoi |

États — prêt, programmé, envoi, traitement, publié, échec, inconnu. Après une coupure, vérifier la plateforme avant tout nouvel essai. Un créneau dépassé n’est jamais publié automatiquement.

### Étapes et tests

1. **Version 1, sans serveur.** Aperçu, copie du titre et du corps, feuille de partage. Tester sur un vrai iPhone si RedNote, Instagram et TikTok acceptent le MP4 1080 × 1920, et si le texte doit être collé.
2. **Version 2, Instagram.** Confirmer le type de compte et l’accès de l’app Meta, puis publier une seule vidéo approuvée. Tester ensuite l’heure programmée, la double pression et la perte de réseau.
3. **Version 3, brouillons TikTok.** Seulement si Share Kit ne suffit pas et si TikTok approuve l’app.

À confirmer — conditions de RedNote sur le partage depuis une app tierce, existence d’un SDK officiel accessible hors de Chine, coût de l’hébergement et du compte développeur Apple.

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
