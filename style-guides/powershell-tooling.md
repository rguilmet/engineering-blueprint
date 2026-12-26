# Style Guide: PowerShell 5.1 / 7.x CLI & Utility Tooling

**License:** `CC-BY-4.0` | **Scope:** Project scripts, cross-workstation utilities, and throwaway/one-off PowerShell scripts

---

## 1. Mandatory Header, Independent SemVer & Start/End Banner

Every PowerShell script -- **including throwaway one-offs** -- MUST carry comment-based help (`.SYNOPSIS`, `.DESCRIPTION`, `.EXAMPLE`), declare `$ScriptName` and an independent Semantic Version `$ScriptVersion`, record start/end timestamps and elapsed duration, and wrap execution in `try { ... } finally { ... }` so the lifecycle banner always emits even on error.

Unambiguous script identity (`name + version + start/end + host + PS version + log path`) eliminates guesswork for both humans and AI agents when reviewing logs, artifacts, or revisions.

```powershell
<#
.SYNOPSIS
    One-line summary of what this script does.

.DESCRIPTION
    Detailed purpose, side effects (read-only vs. mutating), and safety notes.

.EXAMPLE
    pwsh -File example_tool.ps1 -DryRun
#>
param(
    [string]$OutDir = "",
    [switch]$DryRun,
    [switch]$NoLog
)

$ErrorActionPreference = "Stop"

$ScriptName    = Split-Path -Leaf $MyInvocation.MyCommand.Path
$ScriptBase    = [System.IO.Path]::GetFileNameWithoutExtension($ScriptName)
$ScriptVersion = "v1.0.0"
$StartTime     = Get-Date
$Stopwatch     = [System.Diagnostics.Stopwatch]::StartNew()

$RunRoot = if ($PSScriptRoot) { $PSScriptRoot } else { (Get-Location).Path }
if ([string]::IsNullOrWhiteSpace($OutDir)) {
    $OutDir = Join-Path $RunRoot "results"
}
$Stamp   = $StartTime.ToString("yyyyMMdd_HHmmss")
$LogPath = Join-Path $OutDir ("{0}_{1}.log" -f $ScriptBase, $Stamp)

if (-not $NoLog) {
    New-Item -ItemType Directory -Path $OutDir -Force | Out-Null
}

function Write-Log {
    param(
        [string]$Message,
        [ValidateSet("INFO", "OK", "WARN", "FAIL")]
        [string]$Level = "INFO"
    )
    $line = "[{0}] [{1}] {2}" -f (Get-Date -Format "HH:mm:ss"), $Level, $Message
    Write-Output $line
    if (-not $NoLog) {
        Add-Content -LiteralPath $LogPath -Value $line -Encoding ASCII
    }
}

$ExitCode = 0
try {
    $banner = "=== $ScriptName $ScriptVersion ==="
    Write-Output $banner
    $startLine = "Started  : $($StartTime.ToString('yyyy-MM-dd HH:mm:ss')) | Host: $env:COMPUTERNAME | PS: $($PSVersionTable.PSVersion)"
    Write-Output $startLine
    if (-not $NoLog) {
        Add-Content -LiteralPath $LogPath -Value $banner -Encoding ASCII
        Add-Content -LiteralPath $LogPath -Value $startLine -Encoding ASCII
    }

    # Script body goes here
    Write-Log -Level "OK" -Message "Done."
} catch {
    $ExitCode = 1
    Write-Log -Level "FAIL" -Message $_.Exception.Message
} finally {
    $Stopwatch.Stop()
    $EndTime = Get-Date
    $endLine = "Ended    : $($EndTime.ToString('yyyy-MM-dd HH:mm:ss')) | Duration: $($Stopwatch.Elapsed.ToString('hh\:mm\:ss\.ff')) | Exit: $ExitCode"
    Write-Output $endLine
    if (-not $NoLog) {
        $logLine = "Log      : $LogPath"
        Write-Output $logLine
        Add-Content -LiteralPath $LogPath -Value $endLine -Encoding ASCII
        Add-Content -LiteralPath $LogPath -Value $logLine -Encoding ASCII
    }
}

exit $ExitCode
```

Increment `$ScriptVersion` independently on every behavioral change to that script.

---

## 2. Console Progress, Session Logging & Output Capture

* **Default Output Folder:** Write logs, CSVs, and generated reports to `.\results\` below `$PSScriptRoot` (falling back to `(Get-Location).Path` if invoked interactively), overridable via `-OutDir <path>`.
* **Git Hygiene:** Keep `results/` and `reports/` `.gitignore`'d inside Git repositories so session artifacts never pollute commits.
* **Dual Output (`Write-Log`):** Emit clean `[INFO]`, `[OK]`, `[WARN]`, `[FAIL]` lines to both the console and the timestamped `<ScriptBase>_<YYYYMMDD_HHMMSS>.log` file (prefer `Write-Log` over `Start-Transcript` for predictable formatting and pure 7-bit ASCII output). Support `-NoLog` for quick read-only probes.
* **Progress Visibility:** Long loops over directories, files, or packages MUST emit throttled `Write-Progress` updates (or periodic milestone counts) so runs never appear hung.

---

## 3. 3-Tier Script Placement, Reuse-Before-Write & Promotion Rule

| Tier | Scope | Canonical Location | Rules |
| :--- | :--- | :--- | :--- |
| **1. Project-Specific** | Coupled to one repository or instrument | `<Repo>\scripts\` *(Git-tracked)* | E.g., `ci_compile_all.ps1`, `bootstrap_repos.ps1`, `backup_restic.ps1` |
| **2. Reusable Utilities** | Generic helpers usable across machines, drives, or repos | `workstation-setup\scripts\tools\` *(Git-tracked)* | Parameterized via `param(...)`, sanitized, `-DryRun`, cataloged 1-line-per-script in `scripts/tools/README.md` |
| **3. Throwaway / Private One-Offs** | Single-use or machine/LAN-specific scripts | `D:\dev\sandbox\scripts\` *(not in Git; pruneable)* | Still uses the banner, timing, and `.\results\` session log; never committed to Git |

### Reuse-Before-Write Gate
Before authoring **any** new utility or one-off script, check in order:
1. `workstation-setup\scripts\tools\README.md` (reusable catalog)
2. `<Repo>\scripts\` (project tools)
3. `D:\dev\sandbox\scripts\` (recent one-offs)

Reuse or parameterize an existing script before creating a duplicate.

### Promotion Rule ("2-Use OR Functional-Evolution")
* **Patch (`v1.0.x`) defect fixes** on a throwaway sandbox script may stay in `D:\dev\sandbox\scripts\`.
* **Promote into `workstation-setup\scripts\tools\`** (strip hardcoded paths/hostnames, add `param(...)` + `-DryRun`, register in `scripts/tools/README.md`) whenever **either**:
  1. You reach for the script a **second time**, **OR**
  2. You make a **functional enhancement or generalization** (Minor bump `v1.x.0`).

---

## 4. Cross-Version Compatibility, Safety & Parse Gate

* **Dual PS 5.1 / 7.x Compatibility:** Write scripts to run cleanly on both Windows PowerShell `5.1` (`powershell.exe`) and PowerShell `7.x` (`pwsh.exe`). Avoid PS 7-only syntax (`&&`, `||`, ternary `?:`, null-coalescing `??`) unless `#Requires -Version 7.0` is explicitly declared and justified.
* **Explicit Error Handling:** Set `$ErrorActionPreference = "Stop"` and check `$LASTEXITCODE` explicitly after every native executable (`git`, `restic`, `arduino-cli`, `robocopy` failing on `>= 8`).
* **Safe Path Handling:** Always pass `-LiteralPath` (never `-Path`) when touching arbitrary user filenames so `[` and `]` brackets are not interpreted as wildcards.
* **Dry-Run & Self-Test:** Mutating scripts (copy/move/delete/registry/disk/config) MUST provide `-DryRun`. Add `-SelfTest` using isolated `$env:TEMP` fixtures with guaranteed `finally` cleanup for reusable utilities.
* **Pure 7-Bit ASCII & Zero Secrets:** Keep code, logs, and comments pure 7-bit ASCII (`->`, `<=`, `>=`, `+/-`). Never hardcode `C:\Users\<user>\...`, private LAN hostnames/IPs, or credentials in tracked scripts; resolve roots relative to `$PSScriptRoot` or `param(...)`.
* **AST Parse Gate:** Verify every `.ps1` file reports `0` syntax errors before commit:

```powershell
$tokens = $null; $errors = $null
[void][System.Management.Automation.Language.Parser]::ParseFile($Path, [ref]$tokens, [ref]$errors)
if ($errors.Count -gt 0) { throw "Parse errors: $($errors | Out-String)" }
```
