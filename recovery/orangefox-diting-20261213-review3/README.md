# OrangeFox diting / ditingp review3 source

Review3 removes stale and redundant Goodix requests. The loader normalizes module names, uses the deduplicated list and closes the directory handle on early return. Phone acceptance remains pending.

## Reproduce the source

Sync the pinned manifest.xml using the OrangeFox manifest repository and branch in SOURCE.json. Check out the separate device project at its listed upstream commit under device/xiaomi/diting. From this bundle run the following commands with the absolute checkout path.

    python3 apply-source.py /path/to/source
    python3 apply-source.py /path/to/source --verify-applied
    bash build.sh /path/to/source

The local build revisions identify patched trees. The two cumulative patches replay against the upstream commits. SOURCE-VALIDATION.json records exact Git tree comparisons. HOST-TESTS.json covers OTA aliases and module loading. IMAGE-AUDIT.json describes the locally built image. Recovery relies on the device kernel and vendor boot modules. No byte-identical image rebuild or device testing is claimed.
