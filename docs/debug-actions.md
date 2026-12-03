# Debug actions for applications and future agents

Use [libinfinibug](https://github.com/infiniforge/libinfinibug) for every app’s
debug screenshot/log buttons, report composer and export actions. Its
[integration guide](https://github.com/infiniforge/libinfinibug/blob/main/docs/integration.md)
is authoritative. Pin the library and selector closure inside the app’s own
checkout; never depend on a sibling application or copy its debug implementation.

The supplied button uses tap to prepare debug information and long-press to set
or change a dump directory. With no directory set, tap opens the directory chooser
directly. InfiniSelect owns that chooser and its fallback. The composer allows
extra text and excludes either the log or screenshot on request. Save writes
metadata plus selected artifacts; Share offers a ZIP. No GitHub account, OAuth
registration, paid account or automatic issue posting is involved. Release builds
must have no reporting UI, collectors or added permissions.

Apps contribute bounded domain diagnostics with InfiniBug.register, not separate
sharing, screenshot or login implementations. libinfiniui’s DebugTools preserves
its existing callers through delegation. Private startup/crash/stall logging is
separate from user-triggered report export. Capture only the host’s own window,
respect FLAG_SECURE, and leave the user in control of exported information.
