import boto3
from flask import current_app
from werkzeug.utils import secure_filename
import uuid

def upload_file_to_s3(file_obj, filename=None):
    s3 = boto3.client('s3', region_name=current_app.config.get('AWS_REGION'))
    bucket = current_app.config.get('AWS_S3_BUCKET')
    fname = (filename or secure_filename(file_obj.filename))
    unique = f"{uuid.uuid4().hex}_{fname}"
    s3.upload_fileobj(file_obj, bucket, unique, ExtraArgs={'ACL':'public-read'})
    url = f"https://{bucket}.s3.amazonaws.com/{unique}"
    return url