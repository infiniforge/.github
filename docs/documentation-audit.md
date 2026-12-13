# Documentation audit — 2026-12-04

This audit checks suite-owned documentation against the source and build metadata
available in this workspace. It covers 30 components: 12 apps (nine with standalone
Android builds and three planned scaffolds), 17 libraries (15 implemented and two
planned), and the canonical icon theme. Distinct pinned checkout revisions are
reviewed separately; an older library README does not acquire APIs from another
app's newer dependency simply because they share a repository name or version.

## Corrections

- Updated workspace/organization overviews, the component manifest and generated
  maps. Launch, Canvas and Play are implemented applications; Play runs in-process
  Libretro cores. Step, Skin and Track remain documentation-only apps.
- Updated current Folder/Play declarations to 0.1.18 and 0.5.12 from Gradle.
  Build version declarations are not published releases; no release was inferred.
- Reconciled Folder's build, architecture, status and companion guides with all
  nine InfiniSelect clients, including Infinikey. Clarified that app-owned
  DocumentsProvider servers publish data but do not replace selector clients.
- Made picker/save/grant guidance consistently require InfiniSelect, with SAF
  fallback only when Folder is absent and visible installed-Folder failures.
  Documented shared Save/Save As/unsaved-change and libinfinibug workflows.
- Updated Play's application overview and core count, regional firmware prompts,
  supported disc imports, estimated ISO/MP3 layouts and background-audio links.
  Existing detailed guides retain their stated conversion and device limits.
- Corrected Store's introductory ownership/dependency description to match its
  Core/Stream integration and remote-backend role. The keep-alive/reconnect
  guides remain explicit about FTP stream and real-server limitations.
- Removed Android SDK/NDK prerequisites from the JVM-only Meta/Stream builds.
- Restored missing library/theme development guidance and documentation indexes;
  indexed additional local guides and repaired cross-repository relative links.
- Corrected icon composition prose: file stamps use 75%, folder/place stamps 60%,
  artwork 85% alpha and the independent white outline 50% alpha. The pipeline
  guide and style settings remain authoritative; no artwork/script was changed.
- Recorded existing wire/document versions: listing/browser/.iflink v1, Programs
  v2, and separately unversioned selection/source/collection contracts. Library
  SemVer and runtime protocol versions remain distinct.
- Synchronized five original-code license declarations verbatim from those same
  repositories' locally available origin/main license files. No new license was
  selected; third-party notices and grants were left intact. Missing declarations
  remain recorded for Launch, Track and the icon theme rather than invented.

Executed checks covered 80 checkout copies, 45 distinct source revisions and
845 owned Markdown files, with zero local-link, heading, selected-component metadata
or generated-copy errors. The Python documentation-validator regression suite
passed four tests.

## Verification and maintenance

Run from the organization documentation checkout:

```sh
python3 -m unittest discover -s tests
python3 scripts/ecosystem.py validate
python3 scripts/ecosystem.py check --file docs/ECOSYSTEM.md
python3 scripts/audit_workspace_docs.py --workspace /path/to/infiniforge --output build/documentation-audit/result.json
```

Use `--render` on the workspace command to regenerate selected component copies
through the central generator. Local checks cover required guides, Gradle-declared
versions, locked dependency identities, explicitly recorded historical repository
aliases, local link paths, heading anchors, reference links, HTML links/images and
current generated copies. Code examples are excluded and upstream gitlinks are
pruned. Every discovered copy gets the generated suite-wide inventory; its own
README/API guide remains specific to its source pin. Runtime code and dependency pins were not
changed for this audit.

The report's source revisions identify the checked-out source bases, not new
runtime test results. Existing dated test counts, handset reports, unresolved
roadmap statuses, provenance hashes and historical decisions remain evidence for
those revisions. This documentation-only pass does not rerun all Android builds,
certify every format or retail game, fetch external websites, or establish
on-device grants, rendering, lifecycle or real-server behavior.

See [component coverage and declarations](component-documentation.md) for the
reviewed checkout paths, files and remaining license-file gaps. New documentation
and generated maps remain reviewable independently in their owning repositories;
a documentation audit does not upgrade app dependency source pins.

## Subsequent regional/archive changes

The local declarations are now Folder 0.1.19 and Play 0.5.13. The initial audit
above predates their regional launch, BIOS diagnostics and archive-decoder fixes.
The refreshed inventory covers 846 owned Markdown files. Dependency checkout
folders are excluded from a parent's owned link scan, consistently with the
Markdown inventory; selected suite dependencies are audited as components.
