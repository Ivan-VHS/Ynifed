# YNIFED Inter-Repository Contract Language (YNI) v1

**Profile:** native-preview 0.3.0
**Source extension:** `.yni`
**Native implementation:** C11 parser, validator and directed-graph tracer
**Purpose:** declarative repository topology, typed peer contracts and read-only impact/reachability traces.

## 1. Language boundary

YNI is a bounded domain-specific declarative language. It is not a general-purpose programming language, remote execution system, package installer, Git client or privileged federation gateway. A YNI program describes relationships and guarantees; the native tool validates the description and can compute a graph path from the declared data.

A `penetration` is a **read-only impact/reachability trace** across declared repository links. It does not probe a network host, authenticate to a peer, access a private repository, load a library, execute peer code or change repository state. In v1, all declared penetration modes must be `read_only`.

The language does not unify the independent grammars or runtimes of Reaper, Pytyliki, OPLAG/OPL, Ventu or DAK. It records versioned interfaces while their source repositories remain authoritative.

## 2. Canonical grammar

The v1 grammar is intentionally small:

```text
federation STRING version STRING {
    [matrix directed_complete;]
    limits {
        bundle_bytes UINT;
        max_repositories UINT;
        max_links UINT;
        max_contracts UINT;
        max_depth UINT;
    }
    repository STRING url STRING role STRING;
    link STRING -> STRING transport STRING interface STRING maturity STRING;
    contract STRING from STRING to STRING version STRING status STRING {
        requires STRING;
        ensures STRING;
        effect STRING;
    }
    penetration STRING from STRING to STRING max_depth UINT mode STRING;
}
```

Whitespace is insignificant. `#` and `//` begin line comments. Strings use double quotes; v1 accepts `\\`, `\"`, `\n` and `\t` escapes. Identifiers are stored as strings and validated against the stable ASCII ID alphabet `[A-Za-z0-9_.-]` where an identifier is required.

## 3. Declarations

- `federation` gives the manifest identity and contract version.
- `matrix directed_complete` requires exactly one directed edge for every ordered pair of distinct declared repositories.
- `limits` declares explicit count/depth bounds and the maximum bundle envelope.
- `repository` names a stable repository ID, canonical GitHub URL and responsibility role.
- `link` declares one directed peer relationship, transport, interface ID and evidence maturity.
- `contract` attaches preconditions, postconditions and an allowlisted effect to a declared non-empty link.
- `penetration` requests a bounded route through declared non-empty links. It is descriptive and read-only.

## 4. Maturity vocabulary

`implemented`, `partial`, `source_pinned_only`, `specified_only`, `planned` and `not_applicable` are distinct evidence states. They must not be collapsed into a boolean.

`git-submodule-pin` requires `source_pinned_only`; a source pin proves a selected revision, not runtime integration. A link with transport `none` must use interface `not-applicable.v1` and maturity `not_applicable`. Kaskad may exchange mathematical artifacts with Reaper only; it cannot acquire native ABI, runtime, build or hardware dependencies.

## 5. Effect model

The v1 allowlist is:

- `read_only`
- `bounded_json`
- `native_ffi_opt_in`
- `git_pin_read_only`
- `artifact_only`

Transport/effect pairs are constrained: `native-ffi` requires `native_ffi_opt_in`; `git-submodule-pin` requires `git_pin_read_only`; `mathematical-artifact` requires `artifact_only`; `bounded-json` requires `bounded_json`; `reaper-language-contract` requires `read_only`.

There is no v1 effect for network access, credentials, repository writes, driver/device mutation, firmware writes or arbitrary command execution. The parser has no implementation for these effects and rejects them.

## 6. Resource envelope

The canonical bundle ceiling is exactly **524,288,000 bytes (500 MiB)**. It is a declared maximum, not a claim that a 500 MiB binary archive was generated. The native source parser separately caps a `.yni` manifest at 8 MiB and applies fixed hard ceilings to repositories, links, contracts, penetration declarations, token length and graph depth before accepting the document.

The current native preview validates the declared bundle budget and graph metadata. A binary packer, chunked payload transport, streaming importer/exporter and a complete 500 MiB archive round-trip are future work; they are not claimed as implemented.

## 7. Native commands

Build and run from the repository root:

```sh
make -C native test
native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni dak pytyliki 2
```

`validate` parses the manifest, validates limits, repository IDs, edge uniqueness/completeness, maturity/transport consistency, contract coverage/effects, Kaskad's ownership boundary and each read-only penetration route. `trace` returns a shortest directed route over declared links and never accesses the remote repositories.

## 8. Compatibility

The `.rpr` files remain Reaper-owned source-level domain contracts and the existing decision archive/storage adapters remain untouched in this first native-language slice. YNI does not claim that Reaper parses `.yni`, that the old archive CLI has migrated to C, or that a native binary packer exists. The native preview is independently compiled and tested as C11.
