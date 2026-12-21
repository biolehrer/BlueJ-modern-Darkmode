# BlueJ Dark Modern - Installer für Windows (PowerShell 5.1 oder neuer)
#
#   Doppelklick auf install.cmd            komplettes Theme
#   install.cmd -Kompilieren               zusätzlich "Übersetzen" -> "Kompilieren"
#   install.cmd -EditorOnly                nur Editor & Dialoge, BlueJ-Ordner bleibt unverändert
#   install.cmd -BlueJPath "D:\Apps\BlueJ" falls BlueJ woanders installiert ist
#
# Das Script fordert selbst Administratorrechte an, weil BlueJ normalerweise
# unter C:\Program Files liegt.
param(
    [switch]$Kompilieren,
    [switch]$EditorOnly,
    [string]$BlueJPath = "",
    [string]$UserHome = $env:USERPROFILE   # nur zum Testen anders setzen
)
$ErrorActionPreference = "Stop"
$Marker = "BlueJ Dark Modern"
$Here   = Split-Path -Parent $MyInvocation.MyCommand.Path
$Theme  = Join-Path $Here "theme"
$UserDir = Join-Path $UserHome "bluej"
$State   = Join-Path $UserHome ".bluej-dark-modern"
$Utf8    = New-Object System.Text.UTF8Encoding $false   # UTF-8 ohne BOM
$Latin1  = [System.Text.Encoding]::GetEncoding("ISO-8859-1")

function Say($t)  { Write-Host "==> $t" -ForegroundColor Cyan }
function Warn($t) { Write-Host "!!  $t" -ForegroundColor Yellow }
function ReadText($p)  { [System.IO.File]::ReadAllText($p, $Utf8) }
function WriteText($p, $t) { [System.IO.File]::WriteAllText($p, $t, $Utf8) }
function Concat([string[]]$files) { ($files | ForEach-Object { ReadText $_ }) -join "" }

# --- BlueJ finden ---------------------------------------------------------
if (-not $BlueJPath) {
    $cands = @()
    if ($env:ProgramFiles)        { $cands += (Join-Path $env:ProgramFiles "BlueJ") }
    if (${env:ProgramFiles(x86)}) { $cands += (Join-Path ${env:ProgramFiles(x86)} "BlueJ") }
    if ($env:LOCALAPPDATA)        { $cands += (Join-Path $env:LOCALAPPDATA "Programs\BlueJ") }
    $cands += "C:\BlueJ"
    $BlueJPath = $cands | Where-Object { Test-Path (Join-Path $_ "lib\stylesheets\pkgmgrframe.css") } | Select-Object -First 1
}
$Lib = if ($BlueJPath) { Join-Path $BlueJPath "lib" } else { "" }

# --- läuft BlueJ? -----------------------------------------------------------
$running = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -match '^(bluej|javaw?)\.exe$' -and $_.CommandLine -match 'bluej' }
if ($running) { Warn "BlueJ läuft gerade. Bitte erst beenden, dann nochmal starten."; exit 1 }

New-Item -ItemType Directory -Force -Path $State, $UserDir | Out-Null

# --- Editor: %USERPROFILE%\bluej\java-colors.css (braucht keine Adminrechte) -
$UserCss = Join-Path $UserDir "java-colors.css"
if ((Test-Path $UserCss) -and -not ((ReadText $UserCss).Contains($Marker))) {
    Copy-Item $UserCss (Join-Path $State "java-colors.user-backup.css") -Force
    Say "Deine bisherige java-colors.css gesichert."
}
WriteText $UserCss (Concat @("$Theme\base.css", "$Theme\glass-motion.css", "$Theme\editor.css", "$Theme\app\misc.css"))
Say "Editor-Theme installiert."

# --- Konsolen-Kästen: frühere Version hat sie abgeschaltet -> zurück --------
$Props = Join-Path $UserDir "bluej.properties"
$Old   = Join-Path $State "showScopes-old"
if ((Test-Path $Old) -and (Test-Path $Props)) {
    $lines = @(Get-Content $Props | Where-Object { $_ -notmatch '^bluej\.terminal\.showScopes=' })
    $lines += @(Get-Content $Old)
    [System.IO.File]::WriteAllLines($Props, [string[]]$lines, $Latin1)
    Remove-Item $Old -Force
    Say "Ausführungs-Kästen in der Konsole wieder eingeschaltet."
}

if ($EditorOnly) { Say "Fertig (nur Editor). BlueJ starten und eine Klasse öffnen."; exit 0 }

if (-not $BlueJPath) {
    Warn "BlueJ nicht gefunden. Starte so:  install.cmd -BlueJPath ""C:\Pfad\zu\BlueJ"""
    exit 1
}

# --- Adminrechte für den BlueJ-Ordner -----------------------------------------
$probe = Join-Path $Lib "stylesheets\.dm-write-test"
$canWrite = $true
try { [System.IO.File]::WriteAllText($probe, "x"); Remove-Item $probe -Force } catch { $canWrite = $false }
if (-not $canWrite) {
    $isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if ($isAdmin) { Warn "Kein Schreibzugriff auf $Lib, auch nicht als Administrator."; exit 1 }
    Say "Frage nach Administratorrechten für $BlueJPath ..."
    $args2 = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$($MyInvocation.MyCommand.Path)`"",
               "-BlueJPath", "`"$BlueJPath`"", "-UserHome", "`"$UserHome`"")
    if ($Kompilieren) { $args2 += "-Kompilieren" }
    $p = Start-Process powershell -Verb RunAs -ArgumentList $args2 -Wait -PassThru
    exit $p.ExitCode
}

# --- Hauptfenster, Konsole, Inspektor, Tests, Debugger, Dialoge -------------
$SS = Join-Path $Lib "stylesheets"
$Backup = Join-Path $State "original-stylesheets"
if ((ReadText (Join-Path $SS "pkgmgrframe.css")).Contains("===== $Marker")) {
    if (-not (Test-Path $Backup)) { Warn "Theme ist drin, aber kein Backup gefunden. Abbruch."; exit 1 }
} else {
    if (Test-Path $Backup) { Remove-Item $Backup -Recurse -Force }
    Copy-Item $SS $Backup -Recurse
    Say "Original-Stylesheets gesichert nach $Backup"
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
Say "Hauptfenster, Konsole, Inspektor, Tests, Debugger und Dialoge installiert."

# --- Übersetzen -> Kompilieren ----------------------------------------------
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
        # Die Dateien enthalten Umlaute als \u00dc usw.; byte-genau lesen und schreiben
        $t = [System.IO.File]::ReadAllText($s, $Latin1)
        $t = $t.Replace('\u00dc_bersetzen', '_Kompilieren').Replace('\u00dcbersetzung', 'Kompilierung')
        $t = $t.Replace('\u00fcbersetzung', 'Kompilierung').Replace('\u00dcbersetzen', 'Kompilieren')
        $t = $t.Replace('\u00fcbersetzen', 'kompilieren').Replace('\u00fcbersetzt', 'kompiliert')
        [System.IO.File]::WriteAllText((Join-Path $LangDir $f), $t, $Latin1)
    }
    Say '"Übersetzen" heißt jetzt "Kompilieren".'
} elseif (-not $Kompilieren -and (Test-Path $LangBackup) -and (Test-Path $LangDir)) {
    Copy-Item (Join-Path $LangBackup "*") $LangDir -Force
    Remove-Item $LangBackup -Recurse -Force
    Say "Originale deutsche Texte wiederhergestellt (für Kompilieren: -Kompilieren)."
}

# --- App-Icon: Verknüpfungen (Startmenü, Desktop, Taskleiste) ----------------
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
            # Installer-Verknüpfungen zeigen teils nicht direkt auf bluej.exe -> auch nach Namen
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
    if ($n -gt 0) { Say "Dunkles Icon für $n BlueJ-Verknüpfung(en) gesetzt." }
}

Say "Fertig. BlueJ starten."
Write-Host "    Zurück zum Original: uninstall.cmd"
