import os
from google.cloud import storage
import datetime

def upload_to_gcs(file_path: str) -> str:
    """
    Uploads the final video to Google Cloud Storage and returns a signed URL.
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME", "aivideoforge-bucket")
    if not os.path.exists(file_path):
        return ""
        
    try:
        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        blob_name = os.path.basename(file_path)
        blob = bucket.blob(blob_name)
        
        blob.upload_from_filename(file_path)
        
        url = blob.generate_signed_url(
            version="v4",
            expiration=datetime.timedelta(hours=2),
            method="GET",
        )
        return url
    except Exception as e:
        print(f"Error uploading to GCS: {e}")
        # Fallback for local testing
        return f"file://{file_path}"
