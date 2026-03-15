import os
import json
from google import genai
from typing import Dict, Any

def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables")
    return genai.Client(api_key=api_key)

def generate_script(prompt: str) -> Dict[str, Any]:
    client = get_client()
    system_prompt = """You are an expert YouTube script writer. 
Write a Hindi script based on the given prompt.
Output JSON only with the following format:
{
  "title": "...",
  "scenes": [
    {
      "scene_number": 1,
      "description": "Visual description in English for image generation",
      "hindi_text": "Hindi narration for this scene"
    }
  ]
}
Create 15 to 20 scenes.
"""
    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json"
        )
    )
    return json.loads(response.text)

def generate_image(description: str, theme: str) -> str:
    client = get_client()
    result = client.models.generate_images(
        model='gemini-2.5-flash',
        prompt=f"{description}. Theme: {theme}. Cinematic, high quality.",
        config=genai.types.GenerateImagesConfig(
            number_of_images=1,
            output_mime_type="image/jpeg",
            aspect_ratio="16:9"
        )
    )
    import uuid
    filename = f"/tmp/{uuid.uuid4()}.jpg"
    with open(filename, "wb") as f:
        f.write(result.generated_images[0].image.image_bytes)
    return filename

def generate_audio(text: str, tone: str) -> str:
    client = get_client()
    import uuid
    filename = f"/tmp/{uuid.uuid4()}.wav"
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=f"Read the following text in a {tone} tone in Hindi: {text}",
        config=genai.types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config={"voice_config": {"prebuilt_voice_config": {"voice_name": tone}}}
        )
    )
    for part in response.candidates[0].content.parts:
        if part.inline_data:
            with open(filename, "wb") as f:
                f.write(part.inline_data.data)
            break
    return filename

def translate_to_english(hindi_text: str) -> str:
    client = get_client()
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=f"Translate the following Hindi text to English captions: {hindi_text}"
    )
    return response.text.strip()
