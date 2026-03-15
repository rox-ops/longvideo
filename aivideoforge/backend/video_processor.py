import subprocess
import os
import uuid

def assemble_video(scenes: list, animation: str) -> str:
    """
    Uses FFmpeg to assemble images, audio, and captions.
    Since this requires complex FFmpeg filters for Ken Burns, parralax, etc.
    We'll do a basic concatenation for now to represent the pipeline.
    """
    output_filename = f"/tmp/{uuid.uuid4()}_final.mp4"
    list_filename = f"/tmp/{uuid.uuid4()}_list.txt"
    
    with open(list_filename, "w", encoding="utf-8") as f:
        for scene in scenes:
            image_path = scene.get("image_path")
            audio_path = scene.get("audio_path")
            # Usually would process each scene into a sub-video with FFmpeg, then concat
            f.write(f"file '{image_path}'\n")
            
    # Placeholder FFmpeg command for the example
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", list_filename,
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        output_filename
    ]
    
    subprocess.run(cmd, check=False)
    return output_filename
