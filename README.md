# kaiHEN Custom Build

Unofficial builds of [kaiHEN](https://github.com/ouncebrew/kaihen) using the upstream Dockerfiles, release rules and upstream patches only. No additional modifications. Use at your own risk.

## Build and update

Open [Actions → Build kaiHEN](https://github.com/jimmyorz/kaiHEN-custom-build/actions/workflows/build.yml), select **Run workflow** on `main`, enter the upstream branch, tag or full commit SHA (default `main`), and click **Run workflow**. Use `refs/heads/...` or `refs/tags/...` for ambiguous names. Repeat to update. No local tools are needed to build.

Only manual dispatch is enabled. Pushes, pull requests, tags and schedules never start a build. Each successful dispatch publishes a separate release dated in Taipei time. Older upstream revisions without the required release layout may fail validation.

## Download and verify

Download `kaiHEN-<tag>.zip` and its matching `kaiHEN-<tag>.zip.sha256` from [Releases](https://github.com/jimmyorz/kaiHEN-custom-build/releases). GitHub's automatic source archives contain this workflow. On macOS, replace the example tag below with the full release tag, including any suffix such as `-r2`, and run in the download directory:

```sh
tag=20261225-94ad64a-r2
shasum -a 256 -c "kaiHEN-$tag.zip.sha256"
```

Expect `kaiHEN-20261225-94ad64a-r2.zip: OK` for this example. The upstream ZIP is unchanged. Layout checks cover the [Civ-Autoloader](https://github.com/SeanHeuc/Civ-Autoloader) fallback path and do not establish hardware compatibility.

## Sources and licenses

See each release's build-info.json for source revisions, toolchain and package versions. [ounce-devkit](https://github.com/ouncebrew/ounce-devkit) uses live package repositories, so rebuilding a commit can produce different bytes. Package versions are reported separately from source commits. The upstream manual build uses VERSION=dev.

The ZIP includes upstream license notices under licenses/. kaiHEN is GPL-2.0-only with the upstream exemption, libkaihen is ISC. See the linked source revisions for full terms.
