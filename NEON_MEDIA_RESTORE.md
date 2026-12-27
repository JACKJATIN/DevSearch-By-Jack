# Restoring DevSearch media to Neon

The `devsearch_demo` database contains project and profile records that reference media keys in the `devsearch-media` bucket. The app uses Neon Object Storage through the standard `AWS_*` environment variables. The bucket is `public_read`: browsers can fetch media objects by URL, and only the server-side Neon credential can write them.

The upload script copies the 13 current project/profile image keys from `static/images/` into the branch bucket. It reports any local file that is missing and never prints storage credentials.

From the project directory on a machine that can reach Neon, pull the branch-scoped storage variables and upload the local files:

```sh
neon env pull --project-id frosty-darkness-13096582 --branch br-dry-tooth-bsnc7rzw --service object-storage --file .env.neon-demo
set -a
source .env.neon-demo
set +a
python scripts/upload_neon_media.py
```

The Render service has the matching branch endpoint, bucket name, region, and read/write credential configured. The script writes media to the same `devsearch_demo` branch bucket; it does not change the database or deploy the Render service.

The environment file is ignored by Git. The uploader reads credentials from the environment and does not print them.
