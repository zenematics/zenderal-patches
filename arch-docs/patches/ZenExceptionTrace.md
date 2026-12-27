# ZenExceptionTrace

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `_ZenExceptionTrace.dll`
- **Block:** none

**Testing tool, not part of the list.** Logs first-chance exceptions with a chosen plugin on the stack (module + RVA, C++ type/what(), stack): for SKSE's silent "fatal error occurred while loading plugin". Found Shatterveil's missing-ID null read

- **Source:** `src/ZenExceptionTrace/` (CommonLibSSE-NG, AE / Address Library; `build.cmd`)
- **Ships:** nothing — **testing tool, not part of the list**. Output `_ZenExceptionTrace.dll` (the `_` makes SKSE load it
  before most plugins)
- **FormID block:** _(none)_

## Reading a Windows minidump instead (`tools/minidump_stack.py`, 2026-11-28)

When a crash leaves no `crash-*.log` at all, WER usually kept a dump in `%LOCALAPPDATA%\CrashDumps` and a report
under `C:\ProgramData\Microsoft\Windows\WER\ReportArchive`. `python -I src/ZenExceptionTrace/tools/minidump_stack.py
[dump]` prints the exception record, the faulting thread's registers (with `RSP & 0xF`: an aligned SSE store to the
stack faulting means a misaligned entry stack, i.e. a hook above the frame), the modules and the stack's return
addresses as module+offset. No `minidump` package needed. Built for the 2026-11-28 load crash in
`EngineFixes.dll+96E34` (testing-and-debugging.md, "When Crash Logger writes nothing").

## What it does

Adds a vectored exception handler at SKSE load. Every first-chance exception whose stack holds a frame in `kTarget`
(`Shatterveil.dll`) is logged to `My Games/Skyrim Special Edition/SKSE/_ZenExceptionTrace.log`: the code, the faulting
module + RVA, an access violation's address, a C++ exception's type and `what()`, and the stack as module + RVA. It
changes nothing. Change `kTarget` to trace another plugin.

## Why (2026-10-28)

SKSE catches an exception thrown inside a plugin's `SKSEPlugin_Load`, reports only "fatal error occurred while loading
plugin" and disables it; when that happens before the plugin's logger starts, nothing says why. The first run found
Shatterveil's null read at `+0x11793D` (its logger's missing 1.7.104 ID; see [`ShatterveilAE`](ShatterveilAE.md)).

## Deploy for a test

Copy `compiled/_ZenExceptionTrace.dll` into any enabled mod's `SKSE/Plugins/`, launch, read the log, then remove it.
