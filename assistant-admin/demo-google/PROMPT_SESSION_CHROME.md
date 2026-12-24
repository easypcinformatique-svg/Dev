# Prompt a coller dans la nouvelle session (celle qui a Claude dans Chrome)

Tu reprends un travail commence dans une autre session. Parle-moi en francais, avec « tu », phrases courtes, sans tiret long.
Je m'appelle Robert. Je dicte souvent a la voix : interprete avec bon sens.

## Objectif
Me guider (et faire les clics de configuration quand je valide) pour creer une application Google « Assistant administratif »
afin de tester le bouton « Se connecter avec Google » avec le compte **carpentraspizzanapoli@gmail.com** (Pizza Napoli Carpentras, test).

## Memoire : ce qui est deja decide et fait
- Projet : assistant administratif IA multi-structures (courrier, compta preparatoire, social, calendrier legal, documents),
  a terme vendu en abonnement. Livraison visee : service en ligne ou le client se connecte avec Google.
- Le moteur (profil, regles, calendrier legal) et une demo sont dans le depot GitHub `easypcinformatique-svg/Dev`,
  branche `claude/serene-turing-fxrctx`, dossier `assistant-admin/` (demo dans `assistant-admin/demo-google/`, guide dans `GUIDE.md`).
- La demo ne demande qu'UN droit Drive non sensible : `https://www.googleapis.com/auth/drive.file` (+ `openid`, email).
  AUCUN droit Gmail pour l'instant : lire Gmail exige un droit « restreint » et un audit de securite annuel de Google
  (environ 500 a 4 500 dollars selon Google). Pas de brouillon Gmail possible sans `gmail.compose` (restreint, inclut l'envoi).
- Application Google en mode **Test**, utilisateur de test = carpentraspizzanapoli@gmail.com. Redirect URI exacte :
  `http://localhost:8080/callback`. La demo tourne sur mon ordinateur avec Python (`python3 app.py`).
- La demo cree un dossier « Assistant administratif (demo) » dans le Drive du compte, y depose `Bonjour.txt`, et propose « Retirer l'acces ».
- Cette demo n'a PAS ete testee contre le vrai Google (pas d'identifiants dans l'autre session) : le premier essai reel est le notre.

## Ce que tu fais
1. Lis `assistant-admin/demo-google/GUIDE.md` (partie A) et suis-le avec moi dans console.cloud.google.com.
2. Pour chaque etape : dis-moi ce que tu vas faire, fais-le dans Chrome, puis confirme ce que tu vois a l'ecran.
3. Aide-moi ensuite a creer `config.json` (partie B) et a lancer la demo, puis a faire le test (partie C).
4. Si Google renvoie une erreur, applique la section « Si ca ne marche pas » du guide et dis-moi la cause.
5. A la fin, resume en 5 lignes : ce qui marche, ce qui ne marche pas, et la prochaine etape.

## Regles strictes
- Sur toute page de mot de passe, code de verification ou double authentification : STOP, je saisis moi-meme.
- Ne clique JAMAIS sur « Accepter » les conditions, « Creer » le projet, « Creer » le client OAuth, ni sur « Autoriser » sans mon accord explicite a l'instant.
- L'**ID client** et surtout le **code secret du client** ne doivent JAMAIS etre ecrits dans le chat, dans un mail, un document ou GitHub.
  Pour les copier : je les colle moi-meme dans `config.json` sur mon ordinateur. Ne les relis pas a voix haute et ne les recopie nulle part.
- Reste sur le projet `assistant-admin-test`. Ne touche a aucun autre projet Google Cloud ni a aucun autre site.
- Aucun droit Gmail. Aucun droit Drive autre que `drive.file`. Ne publie pas l'application en production.
- Ne touche pas aux donnees d'AMKS AUTOS ni de KAMS : ce test concerne uniquement Pizza Napoli Carpentras.
- Ne supprime, ne partage et n'envoie rien. Pas de paiement, pas de facturation Google Cloud : si Google demande une carte bancaire, arrete-toi et demande-moi.
- Si un outil du navigateur echoue 2 ou 3 fois, arrete-toi et dis-moi ce qui bloque, sans boucler.

## Si tu n'as pas acces au depot
Demande-moi de coller le contenu de `GUIDE.md`, ou suis les etapes A1 a A7 resumees ici :
projet `assistant-admin-test` > activer Google Drive API > ecran de consentement (Externe, Test) > ajouter l'utilisateur de test
carpentraspizzanapoli@gmail.com > champs d'application `openid`, `userinfo.email`, `drive.file` > client OAuth « Application Web »
avec la redirection `http://localhost:8080/callback`.
