"""Chunks + query → réponse Claude.

La construction du prompt est séparée de l'appel réseau :
`build_*` sont pures et testables ; `generate` est la seule fonction impure.
"""
import re

from anthropic import AsyncAnthropic

from config import ANTHROPIC_MODEL, MAX_TOKENS, SYSTEM_PROMPT


def strip_markdown(text: str) -> str:
    """Supprime les symboles markdown résiduels — filet de sécurité après le prompt."""
    text = re.sub(r"#{1,6}\s+", "", text)          # ## Titres
    text = re.sub(r"\*{1,3}(.+?)\*{1,3}", r"\1", text)  # **gras** *italic***
    text = re.sub(r"`{1,3}[^`]*`{1,3}", lambda m: m.group(0).strip("`"), text)  # `code`
    text = re.sub(r"^>\s+", "", text, flags=re.MULTILINE)  # > citations
    text = re.sub(r"\n{3,}", "\n\n", text)          # sauts de ligne excessifs
    return text.strip()


def build_context_block(chunks: list[str]) -> str:
    """Formate les chunks en bloc XML structuré pour ancrer la réponse de Claude."""
    body = "\n---\n".join(chunks)
    return f"<context>\n{body}\n</context>"


def build_user_message(context: str, query: str) -> str:
    """Assemble le bloc de contexte et la question en un seul message utilisateur."""
    return f"{context}\n\nQuestion : {query}"


async def generate(
    client: AsyncAnthropic,
    chunks: list[str],
    query: str,
) -> str:
    """Appelle Claude avec le contexte RAG et retourne la réponse textuelle."""
    context = build_context_block(chunks)
    user_message = build_user_message(context, query)
    response = await client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )
    return strip_markdown(response.content[0].text)
