# Politique de sécurité

Ne publiez jamais de fichier `credentials.json`, `token.json`, `.env`, export Gmail ou journal contenant le contenu de messages.

Pour signaler une vulnérabilité, ouvrez une alerte privée dans GitHub Security Advisories plutôt qu’une issue publique. Indiquez la version, les étapes de reproduction et l’impact sans joindre de données Gmail réelles.

Les permissions OAuth demandées sont limitées à `https://www.googleapis.com/auth/gmail.modify`, car le programme doit appliquer des libellés et déplacer des messages vers Spam après approbation. Pour une variante strictement en lecture, remplacez ce scope par `gmail.readonly` et désactivez `apply`.
