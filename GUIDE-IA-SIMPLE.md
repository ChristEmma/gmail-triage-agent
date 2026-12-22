# Guide simple : utiliser le Gmail Triage Agent avec une IA

Ce guide est destiné à une personne qui ne veut pas entrer dans les détails techniques.

## En une phrase

Le programme lit un petit lot d’e-mails, l’IA propose une catégorie, puis **vous validez avant toute action**.

## Choix 1 — utiliser Manus

1. Ajoutez le dossier du projet ou son dépôt GitHub à Manus.
2. Dans Manus, connectez le compte Gmail à trier avec le connecteur Gmail.
3. Commencez par demander une simulation, jamais un déplacement direct vers Spam.
4. Vérifiez la liste proposée.
5. Demandez ensuite l’application des seuls messages confirmés.

### Prompt Manus à copier-coller

```text
Tu es l’agent Gmail Triage Agent de ce dépôt.

Objectif : trier ma boîte Gmail par petits lots, sans supprimer de message.

Règles obligatoires :
1. Commence par analyser au maximum 50 messages non lus.
2. Fais d’abord une simulation et montre-moi l’expéditeur, l’objet, la catégorie, la raison et ton niveau de confiance.
3. Ne marque aucun message comme lu.
4. Ne mets jamais automatiquement dans Spam les messages de sécurité, de banque, de connexion, de candidature, d’emploi ou les messages personnels.
5. Ne déplace un message vers Spam qu’après ma validation explicite.
6. Ne poursuis pas avec un autre lot sans me demander confirmation.
7. Termine chaque lot par un résumé : nombre par catégorie, messages sensibles et actions réellement effectuées.

Commence par le mode simulation sur 50 messages et attends ma validation.
```

## Choix 2 — utiliser ChatGPT

ChatGPT peut expliquer le code, préparer les commandes et analyser un fichier de revue. Pour agir directement sur Gmail, il faut soit un connecteur Gmail disponible dans votre compte, soit exécuter le programme sur votre ordinateur avec votre propre autorisation Google OAuth.

1. Téléchargez le projet depuis GitHub.
2. Suivez la partie **Installation** du README.
3. Lancez `scan` : cela crée `review.jsonl` sans modifier Gmail.
4. Ouvrez ce fichier avec ChatGPT et demandez-lui de vous aider à vérifier les décisions.
5. Mettez `approved=true` seulement sur les lignes que vous acceptez.
6. Lancez `apply` lorsque vous êtes prêt.

### Prompt ChatGPT à copier-coller

```text
Tu es mon assistant de revue pour Gmail Triage Agent.

Je vais te fournir un fichier review.jsonl contenant des e-mails déjà analysés.
Aide-moi à repérer les erreurs, mais ne décide jamais seul de déplacer un message vers Spam.

Pour chaque ligne :
- explique en termes simples pourquoi elle a été classée ainsi ;
- signale les messages de banque, sécurité, connexion, emploi, candidature ou conversation personnelle ;
- propose approved=false par défaut ;
- ne propose approved=true que pour une newsletter ou une promotion clairement inutile ;
- si le message est ambigu, conserve approved=false.

Retourne une liste claire des lignes que je peux éventuellement approuver, puis attends ma confirmation.
```

## Faut-il donner une clé API ?

- **Avec Manus et son connecteur Gmail** : pas besoin de donner une clé API OpenAI au projet pour commencer une revue ; Manus peut piloter le workflow.
- **Avec ChatGPT comme assistant de revue** : pas besoin de clé API si vous analysez manuellement `review.jsonl`.
- **Pour que le programme appelle automatiquement une IA** : renseignez une clé dans `.env` sur votre propre ordinateur ou serveur. Ne la publiez jamais sur GitHub.

La configuration ressemble à ceci :

```dotenv
OPENAI_API_KEY=votre-cle-secrète
OPENAI_MODEL=le-modele-que-vous-avez-choisi
OPENAI_BASE_URL=https://api.openai.com/v1
```

Si vous ne voulez envoyer aucun contenu d’e-mail à un fournisseur externe, laissez ces variables vides : le programme utilise alors ses règles locales prudentes.

## La méthode recommandée pour un débutant

1. Tester 10 à 50 messages.
2. Lire la revue.
3. Corriger les catégories si nécessaire.
4. Approuver seulement les promotions et newsletters évidentes.
5. Garder les messages de sécurité, banque, travail et personnels hors de Spam.
6. Automatiser uniquement après plusieurs lots vérifiés.
