import os
from celery import Celery
from gemini_client import generate_script, generate_image, generate_audio, translate_to_english
from video_processor import assemble_video
from gcs_client import upload_to_gcs

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "aivideoforge_worker",
    broker=REDIS_URL,
    backend=REDIS_URL
)

@celery_app.task(bind=True)
def generate_video_task(self, prompt: str, tone: str, theme: str, animation: str):
    self.update_state(state='SCRIPT_GENERATION', meta={'progress': 10})
    script_data = generate_script(prompt)
    
    self.update_state(state='ASSET_GENERATION', meta={'progress': 30})
    scenes = script_data.get("scenes", [])
    
    for i, scene in enumerate(scenes):
        scene["image_path"] = generate_image(scene["description"], theme)
        scene["audio_path"] = generate_audio(scene["hindi_text"], tone)
        scene["caption_text"] = translate_to_english(scene["hindi_text"])
        self.update_state(state='ASSET_GENERATION', meta={'progress': 30 + int(40 * (i+1)/len(scenes))})
        
    self.update_state(state='VIDEO_ASSEMBLY', meta={'progress': 70})
    final_video_path = assemble_video(scenes, animation)
    
    self.update_state(state='UPLOADING', meta={'progress': 90})
    download_url = upload_to_gcs(final_video_path)
    
    return {"download_url": download_url, "status": "completed"}
