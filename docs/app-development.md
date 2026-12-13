# Developing an InfiniForge application

This guide is for adding an application to the InfiniForge suite. Each app is
an independent Android product that can use shared libraries and documented
Android handoffs without depending on another app.

## Start with ownership and scope

1. Define the app's purpose, supported workflows, application ID, and current
   limitations. A directory or prototype does not mean a planned app is complete.
2. Keep the app's UI, lifecycle, permissions, settings, and user data in its own
   repository. Put reusable format processing or platform-independent features
   in a library when another app could use them.
3. Treat Infinifolder as an optional companion. The app must still install and
   provide its documented local-file workflow when Folder is absent.

## Keep the repository buildable on its own

- Give the app its own Gradle root, launcher entry point, package/application
  ID, build script, and standalone build instructions.
- Pin every shared-library dependency to a reviewed version or commit and keep
  the dependency closure reproducible.
- Do not include sibling applications as Gradle projects, source folders, or
  build-output dependencies. Do not rely on workspace paths, machine-specific
  absolute paths, or another app's private files.
- Record SDK, JDK, NDK, native tools, and other prerequisites in the app's
  README. Test the standalone checkout, not only the suite workspace.

## Extend third-party libraries from our code

Keep third-party checkouts unmodified at their pinned upstream revisions. Put
wrappers, subclasses where supported, public-API adapters, callbacks, and build
configuration in the owning InfiniForge app or reusable InfiniForge library.
Do not edit or delete tracked files in vendor checkouts to adapt packaging or
clean builds. Build upstream projects out of tree and select packaged artifacts
in our build scripts instead. Preserve license and attribution notices.

Where an upstream limitation cannot be addressed through its public interfaces,
document that limitation and the proposed integration before adopting a fork or
source patch. Any generated source adaptation must be reproducible, live under
app-owned build output, and leave the pinned checkout intact. A fork is not the
default response to an integration problem.

See [InfiniPlay's dependency integration guide](https://github.com/infiniforge/infiniplay/blob/main/docs/dependency-integration.md)
for existing native adapters, generated-source compatibility rules, and the
restoration of deleted vendor files.

## Use libinfiniselect for file and storage flows

libinfiniselect is the required app-facing integration for file selection,
source resolution, Android URI grants, and user-chosen save destinations. Apps
must not launch Android SAF pickers directly or add another app-owned file
picker/storage backend. The library may use SAF internally when Infinifolder
is unavailable.

Use its public APIs according to the workflow:

- `InfiniSelect.open` with `OpenRequest` for user-selected input.
- `InfiniSelect.readResult` and `requireSelectedSource` /
  `requireSource` to interpret selection results and resolve readable sources.
- `StorageAccess` for supported stream and descriptor operations on granted
  content URIs.
- `InfiniSelect.createDocument` and `InfiniSelect.save` with
  `SaveRequest` for generated exports and user-selected output destinations.

Keep the selected item's authoritative location separate from its current
content URI. A content URI can be a temporary access relay; use it while its
grant is valid and never store it as the durable identity when the library
provides an authoritative URI. Retain only grants actually returned by Android.
Do not parse backend-specific URI syntax or store storage credentials in the app.

For an in-place edit, use an existing guarded shared-library write API when the
source and provider support it. If that is not available, offer an output copy
through libinfiniselect instead of implementing direct SAF or provider access
inside the app. Keep staged inputs, generated output, and cleanup owned by the
app that created them.

## Share through public contracts

- Reuse functionality through declared library APIs with explicit dependency
  pins and documented ownership.
- Connect apps through documented intents, granted content URIs, or provider
  contracts. Handle missing companion apps and denied or expired grants.
- Never read another app's private database, files, preferences, or source
  implementation.
- Preserve URI identity and grants across handoffs. Keep app-created data and
  settings in the app that owns them.

## Document and maintain the app

Each repository should document its purpose, implemented and partial behavior,
known limitations, build prerequisites, standalone build command, shared-library
pins, and storage/handoff contracts. Keep the local docs index current when
adding a guide. Preserve bundled-library attribution and license notices.

A practical implementation sequence is:

1. Read the suite guidance and the target app's README, architecture, storage,
   and format documentation.
2. Identify the owning app or library API before adding code; inspect the exact
   pinned library revision.
3. Implement the smallest owner-scoped change and document new behavior.
4. Build from a fresh standalone checkout with documented prerequisites.
5. Check platform behavior separately on Android where grants, provider writes,
   lifecycle, or rendering are involved.

## Enforce the storage boundary in every build

After fetching pinned dependencies, run
`python3 libraries/libinfiniselect/scripts/check-client-storage.py .` from the
application checkout. Do not add app-owned ACTION_OPEN_DOCUMENT,
ACTION_CREATE_DOCUMENT, ACTION_OPEN_DOCUMENT_TREE, GetContent or document-grant
fallbacks. Use `StorageAccess`/`DocumentAccess` or `InfiniSelect` instead. Folder
is always preferred when installed; a Folder error is not permission to bypass
it with SAF. Its storage-source authorization is also implemented by the library.
Android DocumentsProvider servers may publish their app-owned documents through
standard Android contracts. Codec access and app-private data are not alternate
user-facing storage pickers.

Basic selector APIs support Android 7 (API 24). Optional local shortcut collection
and guarded storage operations require API 26, and embedded browser surfaces
require API 30. Include `select-storage` only for clients using guarded provider
replacement; simple picker clients need only `select-android`.

## Saving and debug reports

Save and Save As are separate application actions. Save targets the opened
file through the shared guarded replacement/revision APIs; an unchanged target
name does not require a second destination picker. Save As uses InfiniSelect to
choose another filename or location. Applications choose where to expose both
actions. Use the shared Save / Save As / Discard / Cancel choices when leaving
an edited document. Provider conflicts and denied writes remain visible; never
silently discard edits or bypass installed Folder with another backend.

Every buildable app uses pinned libinfinibug for debug report buttons, notes,
attachment choices, long-press destination selection, export and ZIP sharing.
With no destination, its button opens the InfiniSelect directory chooser first.
This workflow requires no GitHub login or automated issue upload and is disabled
in release builds. Register bounded app-specific diagnostics through the public
library API; do not copy capture or storage code into apps. See the
[shared integration guide](https://github.com/infiniforge/libinfinibug/blob/main/docs/integration.md).

Keep current behavior guides separate from dated validation records. Update
component status and versions from actual source, never from directory presence,
and update generated ecosystem documents through the central manifest/generator.
A library README describes that library revision: an app's pinned older copy
must not claim APIs added only in another app's newer dependency.
