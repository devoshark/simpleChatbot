
## Changer de modèle

1. Dans la barre latérale, sous **Modèle d'IA**, cliquez sur Gemini, OpenAI, Groq ou Ollama.
2. Pour Gemini, OpenAI et Groq, une fenêtre s'ouvre : collez la clé API puis cliquez sur **Valider**.
3. Posez votre question. La conversation affichée est conservée, mais chaque question est envoyée au modèle sans l'historique.

La clé est **redemandée à chaque changement de modèle**. Elle reste en mémoire pendant la session et n'est écrite dans aucun fichier. Si vous fermez la fenêtre, utilisez **Saisir / remplacer la clé**. Ollama ne demande pas de clé.

| Fournisseur | Modèle par défaut |
|---|---|
| Gemini | `gemini-3.5-flash-lite` |
| OpenAI | `gpt-6-luna` |
| Groq | `openai/gpt-oss-120b` |
| Ollama | `llama3.2:3b` |

## Prérequis

- Windows 10/11.
- Python 3.12 recommandé (Python 3.11 peut également fonctionner).
- Une connexion Internet pour installer les bibliothèques, télécharger le modèle d'embeddings et utiliser les fournisseurs API.
- Ollama uniquement si vous souhaitez utiliser le fournisseur local. --> to download ollama, open terminal and run 
    irm https://ollama.com/install.ps1 | iex
    ollama pull llama3.2:3b

## Installation et lancement – Windows



. Double-cliquez sur `run.bat`.

. Ouvrez l'adresse indiquée dans le terminal, généralement `http://localhost:8501`. (L'adresse ouvre automatiquement)
. Collez la clé API dans la fenêtre qui s'ouvre, ou choisissez un autre modèle dans la barre latérale. (Premierment gemini est demende, vous pouvez fermer la fenetre et choisir un autre modele)

Le script `run.bat` installe les dépendances au premier lancement, puis seulement lorsque `requirements.txt` change. Il recrée aussi `venv` si l'environnement est cassé (par exemple copié depuis un autre PC).

## Questions de teste:
Questions sur les documents (RAG)

« Quelles sont les filières du pôle Design ? »
« Quels outils apprend-on en Design Graphique ? » 
« Quels sont les débouchés en cybersécurité ? » 
« Quels modules sont enseignés en Développement Mobile ? » 
« Quel est l'objectif du module Docker ? » 
« Que fait un Data Analyst ? »

Comparaison et synthèse (plus difficiles)

« Compare les filières Développement Mobile et Fullstack. »
« J'aime le dessin et les interfaces, quelle filière me conseilles-tu ? »

Conversation générale

« Qui es-tu ? »
« Raconte-moi une blague. »

Pièges (le chatbot devrait dire qu'il ne trouve pas l'information)

« Quels sont les frais d'inscription ? »
« Parle-moi du robot ZEBRA-7. »

## Lancement manuel (Si run.bat ne fonctionne pas)

Dans un terminal ouvert à la racine du projet :

```bat
py -3.12 -m venv venv
venv\Scripts\activate (pas de probleme si retourne erreur UnothorizedAccess)
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

Si l'environnement `venv` existe déjà, ne relancez pas la première commande ; activez-le puis exécutez les commandes d'installation et de lancement.

## Configuration des fournisseurs

### Gemini

Créez une clé dans Google AI Studio, choisissez **Google Gemini** et collez-la dans la fenêtre.

### OpenAI

Utilisez une clé de la plateforme OpenAI. L'API est facturée séparément de l'abonnement ChatGPT.

### Groq

Créez une clé dans la console Groq. Les modèles disponibles évoluent : si une erreur « model not found » apparaît, modifiez le champ **Version du modèle**.

### Ollama (local) (Deja fait)

1. Installez Ollama : https://ollama.com/download
2. Démarrez Ollama.
3. Dans un terminal, téléchargez le modèle par défaut :

```bash
ollama pull llama3.2:3b
```

4. Sélectionnez **Ollama (local)** dans l'application.

Le serveur par défaut est `http://localhost:11434`. Le modèle peut être changé dans la barre latérale si un autre modèle est déjà téléchargé.

## Documents et indexation

Les documents initiaux sont dans `data/documents`. Formats acceptés : TXT, Markdown, PDF, DOCX et JSON. Utilisez **Indexer / réindexer** dans la barre latérale après avoir ajouté des documents. L'index vectoriel est conservé dans `data/chroma_db`.

## Structure principale

```text
university-chatbot/
├── app.py
├── config.py
├── requirements.txt
├── run.bat
├── llm/
│   ├── __init__.py
│   ├── base.py
│   ├── manager.py
│   └── providers/
│       ├── gemini.py
│       ├── openai.py
│       ├── groq.py
│       └── ollama.py
├── rag/
├── classifier/
└── data/
    ├── documents/
    └── chroma_db/
```

## Dépannage

- **Clé API manquante/invalide** : vérifiez le fournisseur sélectionné, puis cliquez sur **Saisir / remplacer la clé**.
- **Modèle inconnu ou indisponible** : vérifiez l'identifiant du modèle autorisé par votre compte, puis modifiez le champ « Version du modèle ». Si vous avez un ancien fichier `.env`, ses noms de modèles remplacent les valeurs par défaut : mettez-le à jour.
- **Ollama inaccessible** : démarrez Ollama et vérifiez `http://localhost:11434`.
- **Modèle Ollama introuvable** : exécutez `ollama pull nom_du_modele`.
- **Premier démarrage lent** : Sentence Transformers peut télécharger le modèle d'embeddings multilingue au premier lancement.
- **Erreur de dépendance** : relancez `run.bat` ou exécutez `pip install -r requirements.txt` dans l'environnement virtuel.

## Sécurité

Ne mettez jamais de clé API dans le code source, dans un dépôt Git ou dans un ZIP partagé. Les champs de clé sont masqués dans l'interface. La session Streamlit garde la clé en mémoire pour les requêtes de cette session ; évitez d'utiliser l'application sur un ordinateur partagé.
