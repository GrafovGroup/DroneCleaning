# Restore and test a clean copy

## Get one of the two backups

**GitHub.** Clone [GrafovGroup/DroneCleaning](https://github.com/GrafovGroup/DroneCleaning) into a new folder. The first preservation commit on main identifies this snapshot. If later changes exist, use the full preservation commit in your local recovery receipt.

```sh
git clone https://github.com/GrafovGroup/DroneCleaning.git DroneCleaning-restore
cd DroneCleaning-restore
git rev-parse HEAD
git fsck --full
```

**Private ZIP.** Compare its SHA-256 with the independent receipt before opening. Expand into an empty folder with your usual ZIP utility. On macOS you can run the following from the folder holding the ZIP. The final command checks each extracted entry except the package manifest itself.

```sh
shasum -a 256 DroneCleaning.ca-Recovery-2026-12-17.zip
unzip DroneCleaning.ca-Recovery-2026-12-17.zip -d DroneCleaning-restore
cd DroneCleaning-restore
shasum -a 256 -c PACKAGE-SHA256.txt
```

Keep the private directory, START-HERE file and package manifest out of public hosting and Git. ZIP-only files are outside the public checksums. Read the private notes before cancelling any service.

## Rebuild before editing

Use the root containing project, archive, site and tools. Python 3.9+ is sufficient, including the macOS Command Line Tools Python. Disconnect networking if desired. None of these commands needs the source host, npm, a database, Git when restoring from ZIP or a specific working path.

```sh
python3 tools/verify.py
python3 tools/build.py fresh
python3 tools/verify.py --export fresh
python3 tools/check_content.py --site fresh
python3 tools/serve.py fresh --port 8000
```

Choose another empty output directory if fresh already exists. Expect **298 pages, 356 files**, 377 successful HTTP checks, 297 redirects and 33 expected 404 responses. The verifier hashes every file in [SHA256SUMS](../SHA256SUMS), reconciles the original response indexes and screenshots, verifies a complete file list for the export and tests over a loopback server. The independent content check covers 298 pages, 654 indexed editorial and SEO files, 28 browser data sets and 1,453 response records. Any additional local files outside the export are ignored by the public checksum checker. The package recovery helper also checks the exact extracted file set.

Browse [home](http://127.0.0.1:8000/), [French quotes](http://127.0.0.1:8000/fr/soumission?service=roof-cleaning), [cost comparison](http://127.0.0.1:8000/cost-comparison) and the [off-sitemap Saskatoon example](http://127.0.0.1:8000/services/window-cleaning/saskatoon). Test the drawer, language switches and calculator. No messages are sent. External partner links still point to external sites. Stop with Control-C.

## Work independently

1. Retain a verified clean copy. Edit a separate copy of [project](../project/) using the [editing guide](EDITING.md). The minimal development kit is that folder plus tools/build.py and tools/serve.py in their original relative locations.
2. Build to another new directory, then serve it. The default target is site. Use fresh output for deletions and route changes so no stale files survive. Directly opening exported HTML via file URLs will not resolve root-relative links.
3. The baseline checksums are intentionally pinned to the captured version. A mismatch after editing is expected. If a clean restore fails, compare the path reported with another verified copy. Do not regenerate baseline hashes to hide a failed check.
4. For deeper regression checks, follow [verification](VERIFICATION.md). A static host must internally resolve clean paths to the matching index file and honor slash redirects and 404s. Never host the whole repository. The preview server is intended for local use only.
5. Before production use, replace and test the [quote backend](FUNCTIONALITY.md), review the [search migration plan](SEO.md), validate HTTPS and mail continuity and work through the [deletion gates](READINESS.md). Preserve the domain and working rollback plan.
