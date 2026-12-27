"""Restore available DevSearch media files to the Neon Object Storage bucket."""

import mimetypes
import os
from pathlib import Path

import boto3
from botocore.config import Config


BASE_DIR = Path(__file__).resolve().parent.parent
BUCKET = os.environ.get("AWS_STORAGE_BUCKET_NAME", "devsearch-media")
OBJECT_KEYS = (
    "codesniper_cw72uAa.png",
    "Screenshot_2024-03-19_232755.png",
    "mumble_hsDPxUL.PNG",
    "portfolio_LHYbM7g.PNG",
    "GOV_banner_wNHa4w9.png",
    "project-a_jQIS2xR.png",
    "THE_HOUSE_OF_TECH_STORE.png",
    "HD-wallpaper-linux-programmer-pixel-art-linux-computer-hacker-pixel-8-bit.jpg",
    "profiles/DSC_1724.JPG",
    "profiles/84181154.png",
    "profiles/33843378.jpg",
    "profiles/1.png",
    "profiles/user-default.png",
)


def main():
    required = (
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "AWS_ENDPOINT_URL_S3",
    )
    missing_env = [name for name in required if not os.environ.get(name)]
    if missing_env:
        raise SystemExit("Missing storage environment variables: " + ", ".join(missing_env))

    client = boto3.client(
        "s3",
        endpoint_url=os.environ["AWS_ENDPOINT_URL_S3"],
        region_name=os.environ.get("AWS_REGION", "ap-southeast-1"),
        aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"],
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )

    uploaded = []
    unavailable = []
    for key in OBJECT_KEYS:
        source = BASE_DIR / "static" / "images" / key
        if not source.is_file():
            unavailable.append(key)
            continue

        content_type = mimetypes.guess_type(source.name.lower())[0] or "application/octet-stream"
        client.put_object(
            Bucket=BUCKET,
            Key=key,
            Body=source.read_bytes(),
            ContentType=content_type,
            CacheControl="public, max-age=86400",
        )
        uploaded.append(key)

    print(f"Uploaded {len(uploaded)} of {len(OBJECT_KEYS)} database-referenced media files to {BUCKET}.")
    if unavailable:
        print("Source files not present in this checkout:")
        for key in unavailable:
            print(f"  - {key}")


if __name__ == "__main__":
    main()
