# Guide : tester « Se connecter avec Google » avec Pizza Napoli Carpentras

Objectif : sur votre ordinateur, ouvrir une page, cliquer sur « Se connecter avec Google » avec le compte
**carpentraspizzanapoli@gmail.com**, et voir un dossier « Assistant administratif (demo) » apparaitre dans son Drive.

La demo ne lit AUCUN mail. Elle demande un seul droit Drive (`drive.file`) : elle ne voit que les fichiers qu'elle cree.
Aucun mot de passe n'est donne a l'assistant. Aucun melange avec les donnees d'AMKS ou de KAMS.

## Partie A : creer l'application Google (environ 10 minutes, une seule fois)
Les noms des menus Google changent parfois un peu. Si un libelle differe, cherchez le plus proche.

1. Allez sur https://console.cloud.google.com et connectez-vous avec le compte qui sera proprietaire de l'application
   (votre compte easypc.informatique@gmail.com convient). Acceptez les conditions si Google les affiche.
2. En haut, menu des projets > **Nouveau projet**. Nom : `assistant-admin-test`. Cliquez sur **Creer**, puis selectionnez ce projet.
3. Menu **API et services > Bibliotheque**. Cherchez **Google Drive API** et cliquez sur **Activer**.
4. Menu **Google Auth Platform** (ou **API et services > Ecran de consentement OAuth**) :
   - **Commencer** / configurer : nom de l'application `Assistant administratif`, e-mail d'assistance = votre adresse.
   - Audience / type d'utilisateur : **Externe**.
   - Contact : votre adresse e-mail. Acceptez la politique des donnees utilisateur de Google, puis **Creer**.
5. **Audience** (ou « Utilisateurs de test ») : l'application doit rester en **Test**. Cliquez sur **Add users** et ajoutez
   `carpentraspizzanapoli@gmail.com` (et votre propre adresse si vous voulez tester avec). Enregistrez.
6. **Acces aux donnees** (ou « Champs d'application ») : **Ajouter ou supprimer des champs d'application**, cochez
   `openid`, `.../auth/userinfo.email` et `.../auth/drive.file`. Enregistrez. Ne cochez aucun droit Gmail.
7. **Clients** (ou « Identifiants ») > **Creer un client** (ou **Creer des identifiants > ID client OAuth**) :
   - Type d'application : **Application Web**. Nom : `demo locale`.
   - **URI de redirection autorises** : `http://localhost:8080/callback` (exactement, sans espace ni `/` final).
   - **Creer**. Google affiche un **ID client** et un **Code secret du client**.

## Partie B : lancer la demo sur votre ordinateur
Il faut Python 3.10 ou plus recent (https://www.python.org/downloads/ ; sous Windows cochez « Add Python to PATH »).

1. Recuperez le dossier `assistant-admin/demo-google` (depuis GitHub, branche `claude/serene-turing-fxrctx`).
2. Dans ce dossier, copiez `config.example.json` en `config.json`.
3. Ouvrez `config.json` avec le Bloc-notes et collez votre ID client et votre secret. **Ne les envoyez a personne, pas meme a Claude.**
   `config.json` est ignore par git : il ne partira jamais sur GitHub.
4. Dans un terminal, dans ce dossier : `python3 app.py` (sous Windows : `python app.py`).
5. Ouvrez http://localhost:8080/ dans Chrome.

## Partie C : le test
1. Cliquez sur **Se connecter avec Google** et choisissez `carpentraspizzanapoli@gmail.com`.
2. Google affiche « Google n'a pas verifie cette application » : normal en mode test. **Continuer** (ou Avance > Acceder).
3. Google liste les droits (voir et gerer les fichiers que cette application cree). Acceptez.
4. La page affiche le compte, un lien vers le dossier cree et un lien vers `Bonjour.txt`. Verifiez dans le Drive.
5. Cliquez sur **Retirer l'acces** : le jeton est revoque et efface. Verifiez dans https://myaccount.google.com/permissions
   que l'application a disparu.

## Si ca ne marche pas
- `redirect_uri_mismatch` : l'URI de redirection de la partie A.7 n'est pas exactement `http://localhost:8080/callback`.
- `access_denied` / « application en cours de test » : le compte n'est pas dans les utilisateurs de test (A.5).
- `Drive API has not been used` : l'API Drive n'est pas activee (A.3), attendez 1 minute apres l'activation.
- Le port 8080 est pris : changez `port` dans `config.json` ET l'URI de redirection dans Google, au meme numero.

## Limites de la demo (a ne pas oublier)
- Les jetons sont dans `tokens.json`, en clair, sur votre ordinateur. En production : base chiffree, un coffre par client.
- Une seule session a la fois, aucun compte utilisateur, aucun paiement.
- En mode test, Google limite a 100 comptes de test et les autorisations expirent apres 7 jours : il faudra reconnecter.
- Cette demo n'a pas ete testee contre le vrai Google depuis la session de Claude (pas d'identifiants). Les parties locales sont
  testees (`python3 -m unittest discover -s tests`). Le premier essai reel est le votre.
