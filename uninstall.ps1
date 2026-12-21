# BlueJ Dark Modern - restores the original state on Windows.
#   double-click uninstall.cmd   (or: uninstall.cmd -BlueJPath "D:\Apps\BlueJ")
param(
    [string]$BlueJPath = "",
    [string]$UserHome = $env:USERPROFILE
)
$ErrorActionPreference = "Stop"
$UserDir = Join-Path $UserHome "bluej"
$State   = Join-Path $UserHome ".bluej-dark-modern"
$Latin1  = [System.Text.Encoding]::GetEncoding("ISO-8859-1")
function Say($t) { Write-Host "==> $t" -ForegroundColor Cyan }

if (-not $BlueJPath) {
    $cands = @()
    if ($env:ProgramFiles)        { $cands += (Join-Path $env:ProgramFiles "BlueJ") }
    if (${env:ProgramFiles(x86)}) { $cands += (Join-Path ${env:ProgramFiles(x86)} "BlueJ") }
    if ($env:LOCALAPPDATA)        { $cands += (Join-Path $env:LOCALAPPDATA "Programs\BlueJ") }
    $cands += "C:\BlueJ"
    $BlueJPath = $cands | Where-Object { Test-Path (Join-Path $_ "lib\stylesheets") } | Select-Object -First 1
}

# need write access to the BlueJ folder?
if ($BlueJPath -and (Test-Path (Join-Path $State "original-stylesheets"))) {
    $probe = Join-Path $BlueJPath "lib\stylesheets\.dm-write-test"
    $ok = $true
    try { [System.IO.File]::WriteAllText($probe, "x"); Remove-Item $probe -Force } catch { $ok = $false }
    if (-not $ok) {
        Say "Asking for administrator rights for $BlueJPath ..."
        $a = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$($MyInvocation.MyCommand.Path)`"",
               "-BlueJPath", "`"$BlueJPath`"", "-UserHome", "`"$UserHome`"")
        $p = Start-Process powershell -Verb RunAs -ArgumentList $a -Wait -PassThru
        exit $p.ExitCode
    }
}

if ($BlueJPath) {
    $Lib = Join-Path $BlueJPath "lib"
    if (Test-Path (Join-Path $State "original-stylesheets")) {
        Copy-Item (Join-Path $State "original-stylesheets\*") (Join-Path $Lib "stylesheets") -Recurse -Force
        Say "Restored original stylesheets."
    }
    if (Test-Path (Join-Path $State "original-german")) {
        Copy-Item (Join-Path $State "original-german\*") (Join-Path $Lib "german") -Force
        Remove-Item (Join-Path $State "original-german") -Recurse -Force
        Say "Restored original German labels."
    }
}

$UserCss = Join-Path $UserDir "java-colors.css"
$UserBackup = Join-Path $State "java-colors.user-backup.css"
if (Test-Path $UserBackup) {
    Copy-Item $UserBackup $UserCss -Force; Say "Restored your previous java-colors.css."
} elseif ((Test-Path $UserCss) -and ([System.IO.File]::ReadAllText($UserCss)).Contains("BlueJ Dark Modern")) {
    Remove-Item $UserCss -Force; Say "Removed editor theme."
}

$Props = Join-Path $UserDir "bluej.properties"
$Old = Join-Path $State "showScopes-old"
if ((Test-Path $Old) -and (Test-Path $Props)) {
    $lines = @(Get-Content $Props | Where-Object { $_ -notmatch '^bluej\.terminal\.showScopes=' })
    $lines += @(Get-Content $Old)
    [System.IO.File]::WriteAllLines($Props, [string[]]$lines, $Latin1)
    Remove-Item $Old -Force
    Say "Reset terminal setting."
}

# restore shortcut icons
$saved = Join-Path $State "shortcut-icons.txt"
if (Test-Path $saved) {
    $shell = New-Object -ComObject WScript.Shell
    foreach ($line in (Get-Content $saved -Encoding UTF8)) {
        $parts = $line.Split("|", 2)
        if ($parts.Count -eq 2 -and (Test-Path $parts[0])) {
            $lnk = $shell.CreateShortcut($parts[0]); $lnk.IconLocation = $parts[1]
            try { $lnk.Save() } catch { }
        }
    }
    Remove-Item $saved -Force
    Say "Restored original shortcut icons."
}

Say "Done. Restart BlueJ."
