# AniList Sync

A small, privacy-conscious starting point for synchronizing an AniList anime list.

## Current state

- `sync.py` retrieves anime list entries through the AniList GraphQL API.
- `.gitignore` excludes the local `data/` directory and environment files.
- No AniList token, password, or personal list export is stored in this repository.
- The script currently writes `data/anilist.json` on the machine where it is run.
- GitHub Actions automation and private storage are not configured yet.

## Local use

Python 3.10 or newer is recommended.

```bash
python sync.py YOUR_ANILIST_USERNAME
```

For a private AniList profile, set `ANILIST_TOKEN` as an environment variable before running the script. Do not put the token in a source file or commit it.

## Privacy

This repository may be public. The source code is safe to publish, but the generated anime list can reveal personal viewing activity. The generated `data/` directory is ignored by Git and must not be committed. Before adding GitHub Actions, choose a private destination for synchronized data.
