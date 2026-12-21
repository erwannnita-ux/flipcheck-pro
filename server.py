import base64
import json
import os
from typing import List, Optional

from flask import Flask, jsonify, request, send_from_directory
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

app = Flask(__name__, static_folder=".")
app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024


class AnalysisResult(BaseModel):
    modele_exact: str = Field(description="Nom précis et référence exacte du produit identifié.")
    categorie: str = Field(description="Catégorie la plus proche parmi Téléphonie, Informatique & PC, Composants GPU/CPU, Consoles & Gaming, Audio & Enceintes, Photo & Vidéo, Outillage, Auto & Moto, Mode & Sneakers, Maison & Electroménager, Autre.")
    prix_neuf_estime: float = Field(description="Prix neuf actuel en France en euros (0 si introuvable).")
    prix_annonce: float = Field(description="Prix demandé dans l'annonce en euros (0 si non précisé).")
    etat_deduit: str = Field(description="Un parmi : neuf, comme_neuf, bon, correct.")
    defauts_releves: List[str] = Field(default_factory=list, description="Liste courte des défauts ou accessoires manquants.")
    explication: str = Field(description="Résumé clair en français pour aider à décider si l'achat vaut le coup.")


def decode_data_url(data_url: str) -> Optional[types.Part]:
    if not data_url or "," not in data_url:
        return None
    header, b64_data = data_url.split(",", 1)
    mime_type = "image/jpeg"
    if "image/png" in header:
        mime_type = "image/png"
    elif "image/webp" in header:
        mime_type = "image/webp"
    try:
        raw_bytes = base64.b64decode(b64_data)
        return types.Part.from_bytes(data=raw_bytes, mime_type=mime_type)
    except Exception:
        return None


@app.route("/")
def serve_index():
    return send_from_directory(".", "index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze_ad():
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return jsonify({"error": "GEMINI_API_KEY absente. Redémarre PowerShell après setx."}), 500

    payload = request.get_json(silent=True) or {}
    url = str(payload.get("url", "")).strip()
    name = str(payload.get("name", "")).strip()
    description = str(payload.get("description", "")).strip()
    ask_price = payload.get("price", "")
    photos = payload.get("photos", [])

    if not any([url, name, description, photos]):
        return jsonify({"error": "Ajoute au moins une photo, une description ou un nom d'objet."}), 400

    prompt = (
        "Tu es un expert français de l'achat-revente (Leboncoin, Vinted, eBay).\n"
        "Analyse l'annonce et les photos ci-dessous :\n"
        f"- Lien : {url or 'non fourni'}\n"
        f"- Titre/modèle saisi : {name or 'non fourni'}\n"
        f"- Prix saisi : {ask_price or 'non fourni'}\n"
        f"- Description : {description or 'non fournie'}\n\n"
        "Identifie la référence exacte (notamment grâce aux photos, étiquettes, ports ou boutons), "
        "vérifie le prix neuf actuel en France via Google Search, relève l'état et les défauts visibles "
        "ou mentionnés, puis explique clairement si l'affaire est bonne ou trop chère."
    )

    contents = [prompt]
    for item in photos[:6]:
        if isinstance(item, str):
            part = decode_data_url(item)
            if part is not None:
                contents.append(part)

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())],
                response_mime_type="application/json",
                response_schema=AnalysisResult,
                temperature=0.2,
            ),
        )
        if not response.text:
            return jsonify({"error": "Réponse vide de Gemini API."}), 502
        try:
            data = json.loads(response.text)
        except json.JSONDecodeError:
            return jsonify({"error": "Réponse Gemini non JSON."}), 502
        return jsonify({"ok": True, "data": data})
    except Exception as exc:
        return jsonify({"error": f"Erreur Gemini API : {exc}"}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5173, debug=False)
