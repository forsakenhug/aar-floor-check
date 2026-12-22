# AAR Floor Check

Check a packaged Android library's **declared** minimum Android API. An AAR whose manifest has no floor, the wrong floor, or only a target SDK must not silently pass a release check.

    python aar_floor_check.py path/to/library.aar --expected 34
    python -m unittest -v

Pass the expected integer API from the library's own build configuration. The checker reads the root AndroidManifest.xml from the AAR without extracting or running anything. Exit 0: exact match. Exit 1: missing or different floor. Exit 2: unreadable or unsupported input, including symbolic SDK levels. Supports UTF-8 text manifests, not compiled binary Android XML.

This does not infer compatibility from native libraries, run Gradle's manifest merger, or establish whether the library works on a device. See [Android's library release guidance](https://developer.android.com/build/publish-library/prep-lib-release). The synthetic examples cover the shape reported in [build-tools #112](https://github.com/outfit-rb/build-tools/issues/112) without building or running Outfitted Ruby.
