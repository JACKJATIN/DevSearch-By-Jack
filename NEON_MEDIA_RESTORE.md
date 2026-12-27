# Restoring DevSearch media to Neon

The restored `devsearch_demo` database already contains project and profile records that reference media keys in the `devsearch-media` bucket. The app is configured to use Neon Object Storage through the standard `AWS_*` environment variables.

This checkout contains 10 of the 13 referenced source files. Two project images and one profile image are missing locally, so the upload script reports them and uploads the available files without changing database rows.

From the project directory on a machine that can reach Neon, pull the branch-scoped storage variables and upload the local files:

```sh
neon env pull --project-id frosty-darkness-13096582 --branch br-dry-tooth-bsnc7rzw --service object-storage --file .env.neon-demo
set -a
source .env.neon-demo
set +a
python scripts/upload_neon_media.py
```

The environment file is ignored by Git. The uploader reads credentials from the environment and does not print them.
