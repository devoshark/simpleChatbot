from pathlib import Path

import streamlit as st

from config import (
    DOCUMENTS_DIR,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GROQ_MODEL,
    OLLAMA_CHAT_MODEL,
    OLLAMA_HOST,
    OPENAI_MODEL,
    SUPPORTED_EXTENSIONS,
)

st.set_page_config(page_title="Chatbot universitaire", page_icon="🎓", layout="wide")

from classifier.predict import predict_intent
from llm import generate_answer
from rag.retrieval import get_document_count, index_all_documents, search_documents

REPLIES = {
    "greeting": "Bonjour ! Comment puis-je vous aider ?",
    "thanks": "Avec plaisir !",
    "goodbye": "Au revoir et bonne journée !",
}

PROVIDER_LABELS = {
    "gemini": "Google Gemini",
    "openai": "OpenAI",
    "groq": "Groq",
    "ollama": "Ollama (local)",
}
DEFAULT_MODELS = {
    "gemini": GEMINI_MODEL,
    "openai": OPENAI_MODEL,
    "groq": GROQ_MODEL,
    "ollama": OLLAMA_CHAT_MODEL,
}

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
st.session_state.setdefault("messages", [])
st.session_state.setdefault("active_provider", "gemini")
st.session_state.setdefault("provider_models", DEFAULT_MODELS.copy())

st.title("🎓 Chatbot universitaire intelligent")
st.caption("Posez vos questions sur les documents de l'établissement.")

# Index the supplied documents automatically if the vector database is empty.
if get_document_count() == 0:
    with st.spinner("Première indexation des documents (peut prendre quelques minutes)..."):
        try:
            index_all_documents()
        except Exception as exc:
            st.error(f"Échec de l'indexation : {exc}")

with st.sidebar:
    st.header("Fournisseur LLM")
    provider = st.selectbox(
        "Choisissez votre fournisseur :",
        options=list(PROVIDER_LABELS),
        format_func=lambda value: PROVIDER_LABELS[value],
        key="active_provider",
    )

    model = st.text_input(
        "Modèle",
        key=f"model_input_{provider}",
        value=st.session_state.provider_models.get(provider, DEFAULT_MODELS[provider]),
        help="Vous pouvez conserver le modèle proposé ou saisir un autre identifiant compatible.",
    ).strip()
    st.session_state.provider_models[provider] = model or DEFAULT_MODELS[provider]

    api_key = None
    if provider == "gemini":
        api_key = st.text_input(
            "Clé API Gemini",
            type="password",
            value=GEMINI_API_KEY,
            key="gemini_api_key_input",
            help="La clé saisie ici reste dans la session Streamlit et n'est pas écrite dans un fichier.",
        ).strip()
    elif provider == "openai":
        api_key = st.text_input(
            "Clé API OpenAI",
            type="password",
            key="openai_api_key_input",
            help="La clé saisie ici reste dans la session Streamlit et n'est pas écrite dans un fichier.",
        ).strip()
    elif provider == "groq":
        api_key = st.text_input(
            "Clé API Groq",
            type="password",
            key="groq_api_key_input",
            help="La clé saisie ici reste dans la session Streamlit et n'est pas écrite dans un fichier.",
        ).strip()
    else:
        st.caption(f"Serveur Ollama : `{OLLAMA_HOST}`")
        st.caption("Aucune clé API nécessaire. Ollama doit être installé et démarré sur votre ordinateur.")

    st.info(f"Mode actif : **{PROVIDER_LABELS[provider]}**\n\nModèle : `{model or DEFAULT_MODELS[provider]}`")

    st.divider()
    st.header("Documents")
    uploads = st.file_uploader(
        "Ajouter des fichiers",
        type=[extension.lstrip(".") for extension in sorted(SUPPORTED_EXTENSIONS)],
        accept_multiple_files=True,
    )
    if st.button("Indexer / réindexer", width="stretch"):
        for uploaded_file in uploads or []:
            safe_name = Path(uploaded_file.name).name
            (DOCUMENTS_DIR / safe_name).write_bytes(uploaded_file.getvalue())
        with st.spinner("Indexation..."):
            try:
                st.success(f"{index_all_documents()} passages indexés.")
            except Exception as exc:
                st.error(f"Échec de l'indexation : {exc}")

    st.metric("Passages indexés", get_document_count())
    if st.button("Effacer la conversation", width="stretch"):
        st.session_state.messages = []
        st.rerun()


def show(message):
    st.markdown(message["content"])
    if message.get("details"):
        st.caption(message["details"])


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        show(message)

if question := st.chat_input("Posez votre question..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Réflexion..."):
                prediction = predict_intent(question)
                intent = prediction["intent"]
                details = f"Intention : {intent} ({prediction['confidence']:.0%})"
                answer = REPLIES.get(intent)
                if answer is None:
                    hits = search_documents(question) if intent != "general_chat" else []
                    context = "\n\n".join(
                        f"Source : {hit['source']}\nExtrait : {hit['text']}" for hit in hits
                    )
                    answer = generate_answer(
                        question,
                        context,
                        provider=provider,
                        api_key=api_key,
                        model=model or DEFAULT_MODELS[provider],
                        host=OLLAMA_HOST if provider == "ollama" else None,
                    )
                    if hits:
                        sources = dict.fromkeys(hit["source"] for hit in hits)
                        details += " · Sources consultées : " + ", ".join(sources)

            reply = {"role": "assistant", "content": answer, "details": details}
            show(reply)
            st.session_state.messages.append(reply)
        except Exception as exc:
            st.error(f"Erreur : {exc}")
            if provider == "ollama":
                st.info("Vérifiez qu'Ollama est installé, démarré et que le modèle choisi a été téléchargé (ollama pull nom_du_modèle).")
            elif provider == "gemini":
                st.info("Vérifiez votre clé API Gemini, le nom du modèle et votre connexion Internet.")
            elif provider == "openai":
                st.info("Vérifiez votre clé API OpenAI, l'accès au modèle et votre connexion Internet. L'API est facturée séparément de ChatGPT.")
            else:
                st.info("Vérifiez votre clé API Groq, le nom du modèle et votre connexion Internet.")
