# Contributing to Ynifed

## Change boundaries

Keep the decision archive, YNI native language, Ynifed Data Language, Reaper-owned Nexus layer and Ynifed-Core proof compiler within their documented ownership boundaries. Do not merge their execution models or silently change persisted formats.

## Local verification

Use the checks relevant to the files you changed:

```sh
python -m pip install -e ".[proof]"
bash scripts/build.sh
make -C native test
```

For the native YNI and contract surfaces, also run the corresponding commands documented in the README and existing CI workflows.

## Pull requests

Explain the affected component, compatibility impact, and evidence. Add or update tests for behavior changes and update the relevant documentation and changelog. Do not commit credentials, local databases, build output, generated binaries, or unrelated files.
