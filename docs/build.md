# Build AGP

Build on Linux x86-64 in the same digest-pinned Debian 13 `trixie-slim` image as AOSStudio JDK. In a clean container, install the host tools as root.

```sh
apt-get update
apt-get install --yes --no-install-recommends ca-certificates curl git make python3 unzip util-linux
```

```sh
git submodule update --init
make build
make verify
```

`make fetch` prepares the locked inputs separately. The build uses published AOSStudio JDK and R8 assets and the Gradle 9.6.0 distribution. The current pins and upstream Maven URLs are in [the input lock](../locks/inputs.json).

The build compiles Java and Kotlin from the 9.5.3 Maven source archives, using the published generated Java files at their canonical paths. It applies [the AAPT2 patch](../patches/sdk-aapt2.patch) to the extracted Gradle plugin sources. The published implementation archives supply the resource files. The builder incorporates the published AOSStudio R8 9.5.29 JAR entries. The build updates the Gradle Module Metadata digests to describe the rebuilt JARs and retains the upstream notices.

The input lock records November 25, 2026 UTC, the source publication date for AGP 9.5.3. The build uses it for JAR and ZIP entry timestamps. Use the same host dependencies and locked inputs when comparing rebuilds.

The output is `out/dist/aosstudio-agp-9.5.3-maven.zip`. All hosts use the same ZIP. SDK Manager installs it as `agp;9.5.3`, with the Maven repository under `agp/9.5.3/maven` in the SDK. The repository contains the plugin and builder modules, POMs, module metadata and plugin markers. Projects keep their standard Android plugin IDs and repositories for other dependencies.

GitHub Actions wraps the ZIP for transfer between jobs. The publish job checks the downloaded ZIP against the SHA-256 recorded by the build job before uploading it to Nightly.

The default verification resolves the plugin through its marker in a clean Gradle environment, checks that Gradle loads the rebuilt modules and checks the embedded R8 classes, source revision metadata and API database. To run the APK verification, provide an installed AOSStudio API 37.0 SDK with Build Tools 36.0.0.

```sh
make verify SDK_ROOT=/path/to/aosstudio-sdk
```

APK verification runs offline with Gradle's configuration cache enabled. It relies on AGP to select the SDK's AAPT2. It builds and verifies Java and Kotlin APKs, then packages an unsigned Java Release APK with code and resource shrinking enabled. It checks that R8 removes an unused class and string while retaining the application label. The offline fixture omits Android lint because the test repository does not include its distribution. Use `make check` with ShellCheck and the Python lint dependencies in the `build-common` submodule for static checks.

Run [Release](../.github/workflows/release.yml) on `main` with a positive build revision starting at `1`. It checks the Maven ZIP's SDK revision against the lock and copies that single Nightly ZIP unchanged to a tag such as `v9.5.3-1`. All hosts use the same ZIP. Use a new build revision for changed bytes.
