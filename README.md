# Gmail Triage Agent

> Agent de tri Gmail prudent, réutilisable et contrôlé par l’humain.

![Architecture du Gmail Triage Agent](https://private-us-east-1.manuscdn.com/sessionFile/eNnxsIkr7CmLElRIzexZYZ/sandbox/mnqeoiKeeIIMdCknLVLuvg-images_1796513562902_na1fn_L2hvbWUvdWJ1bnR1L2dtYWlsLXRyaWFnZS1hZ2VudC9kb2NzL2FyY2hpdGVjdHVyZQ.png?Policy=eyJTdGF0ZW1lbnQiOlt7IlJlc291cmNlIjoiaHR0cHM6Ly9wcml2YXRlLXVzLWVhc3QtMS5tYW51c2Nkbi5jb20vc2Vzc2lvbkZpbGUvZU5ueHNJa3I3Q21MRWxSSXpleFpZWi9zYW5kYm94L21ucWVvaUtlZUlJTWRDa25MVkx1dmctaW1hZ2VzXzE3OTY1MTM1NjI5MDJfbmExZm5fTDJodmJXVXZkV0oxYm5SMUwyZHRZV2xzTFhSeWFXRm5aUzFoWjJWdWRDOWtiMk56TDJGeVkyaHBkR1ZqZEhWeVpRLnBuZyIsIkNvbmRpdGlvbiI6eyJEYXRlTGVzc1RoYW4iOnsiQVdTOkVwb2NoVGltZSI6MTc5ODc2MTYwMH19fV19&Key-Pair-Id=K2QY5QTL8JSY6C&Signature=MEQCIAMo96WnMW46bKyKyVxwYOiEMcs~goSEwVw~B4-vsEq7AiB7C8c~DZFnikxL8rJ8aNLq21FB1qrC5pLXKgz9PA-zuw__)

## Le problème

Une boîte Gmail accumule vite des milliers de messages non lus : alertes d’emploi, newsletters, promotions, notifications sociales, messages de sécurité et parfois tentatives de phishing. Un tri manuel est lent et une automatisation agressive peut déplacer un relevé bancaire ou une alerte de connexion vers Spam.

## La solution

**Gmail Triage Agent** sépare l’analyse de l’action :

1. il lit un lot limité de messages, par défaut `is:unread` ;
2. il classe chaque message avec des règles conservatrices et, si configuré, un modèle IA à sortie JSON structurée ;
3. il produit une file de revue `review.jsonl` ;
4. un humain approuve explicitement les lignes à traiter ;
5. l’agent applique les libellés thématiques et peut envoyer dans Spam uniquement les éléments approuvés, avec un seuil de confiance ;
6. il écrit un audit local de l’opération.

Les catégories intégrées sont : sécurité, banque, personnel, emploi, formation, abonnements, promotions, réseaux sociaux et autre.

## Garde-fous

- **Dry-run par défaut** : `scan` ne modifie jamais Gmail.
- **Approbation humaine** : une ligne doit contenir `approved=true` avant toute action.
- **Protection sensible** : sécurité, banque, emploi et personnel ne sont jamais éligibles au Spam automatique.
- **Pas de suppression définitive** : le projet ajoute des libellés et utilise le dossier Spam, jamais la suppression irréversible.
- **Secrets exclus du dépôt** : `credentials.json`, `token.json` et `.env` sont ignorés par Git.
- **Lots bornés** : utilisez `--limit` et une pagination externe pour éviter les actions massives involontaires.

> L’IA est une aide au classement, pas une preuve de phishing. Un message réellement suspect doit être vérifié avant toute action.

## Installation

### 1. Préparer Google Cloud

1. Créez un projet dans Google Cloud Console.
2. Activez **Gmail API**.
3. Configurez l’écran de consentement OAuth.
4. Créez un identifiant OAuth **Desktop app**.
5. Téléchargez le fichier JSON sous `credentials.json` dans le dossier du projet.

Le premier lancement ouvre une fenêtre OAuth. Le jeton local `token.json` est ensuite réutilisé ; il ne doit jamais être commité.

### 2. Installer

```bash
git clone https://github.com/<votre-compte>/gmail-triage-agent.git
cd gmail-triage-agent
python -m venv .venv
source .venv/bin/activate             # Windows : .venv\\Scripts\\activate
pip install -e .
cp .env.example .env
```

Par défaut, l’agent fonctionne sans fournisseur IA grâce aux règles déterministes. Pour activer une classification IA, renseignez dans `.env` :

```dotenv
OPENAI_API_KEY=votre-cle
OPENAI_MODEL=le-modele-choisi-chez-votre-fournisseur
OPENAI_BASE_URL=https://api.openai.com/v1
```

Le modèle est volontairement configurable : chaque client peut choisir son fournisseur et son modèle. Ne copiez jamais votre clé dans le code ou dans GitHub.

## Connexion simple à une IA : Manus ou ChatGPT

Cette partie est destinée aux utilisateurs non techniques. Il y a deux façons simples d’utiliser le projet.

### Avec Manus

Ajoutez le dépôt à Manus, connectez le compte Gmail avec le connecteur Gmail, puis demandez toujours une **simulation sur 10 à 50 messages** avant toute action. Manus peut lire le README, lancer le workflow et vous présenter les décisions à valider.

Prompt prêt à copier dans Manus :

```text
Tu es l’agent Gmail Triage Agent de ce dépôt.

Trie ma boîte Gmail par petits lots, sans supprimer de message.
Commence par une simulation sur 50 messages non lus maximum et montre-moi l’expéditeur, l’objet, la catégorie, la raison et le niveau de confiance.

Règles obligatoires : ne marque aucun message comme lu ; ne mets jamais automatiquement dans Spam les messages de sécurité, de banque, de connexion, d’emploi, de candidature ou les messages personnels ; ne déplace vers Spam qu’après ma validation explicite ; ne continue pas avec un autre lot sans me demander confirmation.

Termine par un résumé chiffré et attends ma validation avant toute modification.
```

### Avec ChatGPT

ChatGPT peut expliquer le code, préparer les commandes et relire le fichier `review.jsonl`. Pour agir directement sur Gmail, il faut un connecteur Gmail disponible dans votre compte ou exécuter le projet avec votre propre autorisation Google OAuth.

Prompt prêt à copier dans ChatGPT :

```text
Tu es mon assistant de revue pour Gmail Triage Agent.

Je vais te fournir un fichier review.jsonl contenant des e-mails déjà analysés. Explique les décisions en termes simples et signale les messages de banque, sécurité, connexion, emploi, candidature ou conversation personnelle.

Propose approved=false par défaut. Ne propose approved=true que pour une newsletter ou une promotion clairement inutile. Si un message est ambigu, conserve approved=false. Ne décide jamais seul de déplacer un message vers Spam : attends ma confirmation.
```

Pour une première utilisation, il n’est pas nécessaire de donner une clé API : laissez les variables IA vides et utilisez les règles locales, ou faites relire `review.jsonl` par ChatGPT. Une clé API n’est nécessaire que si le programme doit appeler automatiquement un fournisseur IA. Le guide détaillé se trouve dans [GUIDE-IA-SIMPLE.md](GUIDE-IA-SIMPLE.md).

## Utilisation sûre

### Étape A — analyser sans modifier Gmail

```bash
gmail-triage scan --query 'is:unread' --limit 50 --output review.jsonl
```

Le fichier contient une ligne JSON par message :

```json
{
  "id": "gmail-message-id",
  "sender": "Newsletter <news@example.com>",
  "subject": "50% off this week",
  "category": "promotion",
  "confidence": 0.92,
  "suggested_label": "Promotions",
  "spam_eligible": false,
  "approved": false
}
```

Relisez le fichier. Changez `approved` à `true` uniquement pour les messages que vous acceptez de traiter. Pour déplacer un élément vers Spam, activez également `TRIAGE_ALLOW_SPAM=true` et vérifiez que `spam_eligible=true` ; les garde-fous du code bloquent les catégories sensibles.

### Étape B — appliquer après validation

```bash
# Demande une confirmation interactive APPLY
gmail-triage apply --review review.jsonl --audit audit.json
```

Pour une tâche planifiée, utilisez seulement après un pilote contrôlé :

```dotenv
TRIAGE_ALLOW_SPAM=true
TRIAGE_MIN_CONFIDENCE=0.95
```

```bash
gmail-triage apply --review review.jsonl --audit audit.json --yes
```

`--yes` ne remplace pas la revue humaine : il confirme seulement l’application de lignes déjà marquées `approved=true`.

## Automatisation

### Cron Linux

Exemple hebdomadaire :

```cron
0 9 * * 1 cd /opt/gmail-triage-agent && .venv/bin/gmail-triage scan --query 'is:unread newer_than:7d' --limit 50 --output review.jsonl
```

Pour l’application automatique, ajoutez une étape de revue dans votre workflow (GitHub Actions avec approbation d’environnement, n8n, Make, Zapier ou un job interne). Évitez de connecter directement un cron à Spam sans contrôle et sans journalisation.

### GitHub Actions : recommandation

Utilisez les **GitHub Actions secrets** pour les clés IA et les identifiants OAuth, jamais des fichiers committés. Pour un vrai déploiement, préférez un secret manager et un compte Google dédié ou un OAuth multi-utilisateur avec consentement explicite. Les tokens Gmail sont des données sensibles.

## Architecture

```text
OAuth Gmail -> recherche bornée -> règles / IA JSON -> review.jsonl
                                      |
                         validation humaine obligatoire
                          /                        \
                  libellés thématiques       Spam sous conditions
                                      \
                                      audit.json
```

## Développement

```bash
pip install -e .
pytest -q
```

Les tests vérifient notamment qu’une alerte de sécurité ou un relevé bancaire ne devient jamais éligible au Spam.

## Structure

```text
src/gmail_triage_agent/
├── cli.py          # commandes scan/apply
├── gmail_client.py # OAuth et Gmail API
├── classifier.py   # IA structurée + repli règles
└── policy.py       # catégories et garde-fous
 tests/
 docs/architecture.mmd
```

## Limites connues et feuille de route

- Ajouter une interface Web de revue avec authentification.
- Ajouter le désabonnement contrôlé, séparé du Spam.
- Ajouter la pagination robuste et la reprise après incident.
- Ajouter un adaptateur multi-fournisseurs IA et un mode sans transmission du contenu à un fournisseur externe.
- Ajouter des métriques de précision/erreur sur un jeu de validation propre à chaque client.

## Licence et responsabilité

MIT. Le logiciel est fourni tel quel. Le propriétaire de la boîte reste responsable de la validation des actions, des scopes OAuth, de la conservation des journaux et du respect des règles applicables aux données personnelles.
