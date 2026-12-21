# BlueJ Dark Modern - installer for Windows (PowerShell 5.1 or newer)
#
#   double-click install.cmd               full theme
#   install.cmd -Kompilieren               German UI only: rename "Übersetzen" to "Kompilieren"
#   install.cmd -EditorOnly                editor and dialogs only, BlueJ folder stays untouched
#   install.cmd -BlueJPath "D:\Apps\BlueJ" if BlueJ is installed elsewhere
#
# The script asks for administrator rights itself, because BlueJ usually
# lives in C:\Program Files.
param(
    [switch]$Kompilieren,
    [switch]$EditorOnly,
    [string]$BlueJPath = "",
    [string]$UserHome = $env:USERPROFILE   # only change for testing
)
$ErrorActionPreference = "Stop"
$Marker = "BlueJ Dark Modern"
$Here   = Split-Path -Parent $MyInvocation.MyCommand.Path
$Theme  = Join-Path $Here "theme"
$UserDir = Join-Path $UserHome "bluej"
$State   = Join-Path $UserHome ".bluej-dark-modern"
$Utf8    = New-Object System.Text.UTF8Encoding $false   # UTF-8 without BOM
$Latin1  = [System.Text.Encoding]::GetEncoding("ISO-8859-1")

function Say($t)  { Write-Host "==> $t" -ForegroundColor Cyan }
function Warn($t) { Write-Host "!!  $t" -ForegroundColor Yellow }
function ReadText($p)  { [System.IO.File]::ReadAllText($p, $Utf8) }
function WriteText($p, $t) { [System.IO.File]::WriteAllText($p, $t, $Utf8) }
function Concat([string[]]$files) { ($files | ForEach-Object { ReadText $_ }) -join "" }

# --- find BlueJ -----------------------------------------------------------
if (-not $BlueJPath) {
    $cands = @()
    if ($env:ProgramFiles)        { $cands += (Join-Path $env:ProgramFiles "BlueJ") }
    if (${env:ProgramFiles(x86)}) { $cands += (Join-Path ${env:ProgramFiles(x86)} "BlueJ") }
    if ($env:LOCALAPPDATA)        { $cands += (Join-Path $env:LOCALAPPDATA "Programs\BlueJ") }
    $cands += "C:\BlueJ"
    $BlueJPath = $cands | Where-Object { Test-Path (Join-Path $_ "lib\stylesheets\pkgmgrframe.css") } | Select-Object -First 1
}
$Lib = if ($BlueJPath) { Join-Path $BlueJPath "lib" } else { "" }

# --- is BlueJ running? -----------------------------------------------------
$running = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -match '^(bluej|javaw?)\.exe$' -and $_.CommandLine -match 'bluej' }
if ($running) { Warn "BlueJ is running. Quit it first, then run this again."; exit 1 }

New-Item -ItemType Directory -Force -Path $State, $UserDir | Out-Null

# --- editor: %USERPROFILE%\bluej\java-colors.css (no admin rights needed) ---
$UserCss = Join-Path $UserDir "java-colors.css"
if ((Test-Path $UserCss) -and -not ((ReadText $UserCss).Contains($Marker))) {
    Copy-Item $UserCss (Join-Path $State "java-colors.user-backup.css") -Force
    Say "Backed up your existing java-colors.css."
}
WriteText $UserCss (Concat @("$Theme\base.css", "$Theme\glass-motion.css", "$Theme\editor.css", "$Theme\app\misc.css"))
Say "Editor theme installed."

# --- terminal scope boxes: an older version turned them off, undo that ----
$Props = Join-Path $UserDir "bluej.properties"
$Old   = Join-Path $State "showScopes-old"
if ((Test-Path $Old) -and (Test-Path $Props)) {
    $lines = @(Get-Content $Props | Where-Object { $_ -notmatch '^bluej\.terminal\.showScopes=' })
    $lines += @(Get-Content $Old)
    [System.IO.File]::WriteAllLines($Props, [string[]]$lines, $Latin1)
    Remove-Item $Old -Force
    Say "Terminal execution scopes turned back on."
}

if ($EditorOnly) { Say "Done (editor only). Start BlueJ and open a class."; exit 0 }

if (-not $BlueJPath) {
    Warn "BlueJ not found. Run it like this:  install.cmd -BlueJPath ""C:\path\to\BlueJ"""
    exit 1
}

# --- admin rights for the BlueJ folder ---------------------------------------
$probe = Join-Path $Lib "stylesheets\.dm-write-test"
$canWrite = $true
try { [System.IO.File]::WriteAllText($probe, "x"); Remove-Item $probe -Force } catch { $canWrite = $false }
if (-not $canWrite) {
    $isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if ($isAdmin) { Warn "No write access to $Lib, even as administrator."; exit 1 }
    Say "Asking for administrator rights for $BlueJPath ..."
    $args2 = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$($MyInvocation.MyCommand.Path)`"",
               "-BlueJPath", "`"$BlueJPath`"", "-UserHome", "`"$UserHome`"")
    if ($Kompilieren) { $args2 += "-Kompilieren" }
    $p = Start-Process powershell -Verb RunAs -ArgumentList $args2 -Wait -PassThru
    exit $p.ExitCode
}

# --- main window, terminal, inspector, tests, debugger, dialogs -------------
$SS = Join-Path $Lib "stylesheets"
$Backup = Join-Path $State "original-stylesheets"
if ((ReadText (Join-Path $SS "pkgmgrframe.css")).Contains("===== $Marker")) {
    if (-not (Test-Path $Backup)) { Warn "Theme is installed but no backup was found. Aborting."; exit 1 }
} else {
    if (Test-Path $Backup) { Remove-Item $Backup -Recurse -Force }
    Copy-Item $SS $Backup -Recurse
    Say "Backed up original stylesheets to $Backup"
}
function Patch($target, [string[]]$parts) {
    $orig = Join-Path $Backup $target
    if (-not (Test-Path $orig)) { return }
    $text = (ReadText $orig) + "`n`n/* ===== $Marker ===== */`n" + (Concat $parts)
    WriteText (Join-Path $SS $target) $text
}
$common = @("$Theme\base.css", "$Theme\glass-motion.css")
Patch "pkgmgrframe.css" ($common + "$Theme\app\pkgmgrframe.css")
Patch "terminal.css"    ($common + "$Theme\app\terminal.css")
Patch "inspectors.css"  ($common + "$Theme\app\inspectors.css")
Patch "tests.css"       ($common + "$Theme\app\misc.css")
Patch "debugger.css"    ($common + "$Theme\app\misc.css")
Patch "dialogs.css"     ($common + "$Theme\app\misc.css")
Say "Main window, terminal, inspector, tests, debugger and dialogs themed."

# --- German UI: Übersetzen -> Kompilieren -----------------------------------
$LangDir = Join-Path $Lib "german"
$LangBackup = Join-Path $State "original-german"
$LangFiles = @("labels", "dialogues", "moe.help")
if ($Kompilieren -and (Test-Path $LangDir)) {
    if (-not (Test-Path $LangBackup)) {
        New-Item -ItemType Directory -Force -Path $LangBackup | Out-Null
        foreach ($f in $LangFiles) { $s = Join-Path $LangDir $f; if (Test-Path $s) { Copy-Item $s $LangBackup } }
    }
    foreach ($f in $LangFiles) {
        $s = Join-Path $LangBackup $f
        if (-not (Test-Path $s)) { continue }
        # The files store umlauts as \u00dc etc.; read and write byte-exact
        $t = [System.IO.File]::ReadAllText($s, $Latin1)
        $t = $t.Replace('\u00dc_bersetzen', '_Kompilieren').Replace('\u00dcbersetzung', 'Kompilierung')
        $t = $t.Replace('\u00fcbersetzung', 'Kompilierung').Replace('\u00dcbersetzen', 'Kompilieren')
        $t = $t.Replace('\u00fcbersetzen', 'kompilieren').Replace('\u00fcbersetzt', 'kompiliert')
        [System.IO.File]::WriteAllText((Join-Path $LangDir $f), $t, $Latin1)
    }
    Say 'German UI: "Übersetzen" is now "Kompilieren".'
} elseif (-not $Kompilieren -and (Test-Path $LangBackup) -and (Test-Path $LangDir)) {
    Copy-Item (Join-Path $LangBackup "*") $LangDir -Force
    Remove-Item $LangBackup -Recurse -Force
    Say "Restored original German labels (use -Kompilieren to rename again)."
}

# --- app icon: shortcuts (Start menu, desktop, taskbar) ---------------------
$Ico = Join-Path $Theme "icon\bluej-dark.ico"
if (Test-Path $Ico) {
    $IcoDst = Join-Path $State "bluej-dark.ico"
    Copy-Item $Ico $IcoDst -Force
    $shell = New-Object -ComObject WScript.Shell
    $dirs = @(
        [Environment]::GetFolderPath("CommonStartMenu"), [Environment]::GetFolderPath("StartMenu"),
        [Environment]::GetFolderPath("Desktop"), [Environment]::GetFolderPath("CommonDesktopDirectory"),
        (Join-Path $env:APPDATA "Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar")
    ) | Where-Object { $_ -and (Test-Path $_) }
    $saved = Join-Path $State "shortcut-icons.txt"
    $n = 0
    foreach ($d in $dirs) {
        Get-ChildItem $d -Filter "*.lnk" -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
            $lnk = $shell.CreateShortcut($_.FullName)
            # some installer shortcuts do not point at bluej.exe directly, so also match by name
            $isBlueJ = ($lnk.TargetPath -match '\\bluej\.exe$') -or ($_.BaseName -match '^BlueJ(\b|$)')
            if ($isBlueJ -and $_.BaseName -notmatch 'Greenfoot') {
                if ($lnk.IconLocation -notlike "*bluej-dark.ico*") {
                    Add-Content -Path $saved -Value ($_.FullName + "|" + $lnk.IconLocation) -Encoding UTF8
                }
                $lnk.IconLocation = "$IcoDst,0"
                try { $lnk.Save(); $n++ } catch { }
            }
        }
    }
    if ($n -gt 0) { Say "Dark icon set on $n BlueJ shortcut(s)." }
}

Say "Done. Start BlueJ."
Write-Host "    Restore the original look: uninstall.cmd"
