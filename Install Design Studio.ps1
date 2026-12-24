# Install Design Studio
# Right-click this file and choose "Run with PowerShell".
# To see what it would do without changing anything, add -DryRun.

param(
    # The GitHub repository to install from. This is the only place it is written.
    [string]$Repo = 'Justcallalpha/design-studio',
    [switch]$DryRun
)

$MarketplaceName = 'design-studio'
$PluginId = "design-studio@$MarketplaceName"
$PythonPackages = @('faster-whisper', 'onnxruntime', 'opencv-python', 'numpy', 'imageio-ffmpeg', 'fonttools', 'ezdxf', 'scipy', 'pillow')
# Makes sound effects. Installed on its own, so a problem here does not stop the others.
$SoundPackage = 'https://github.com/Leonxlnx/earshot/archive/refs/tags/v1.0.0.zip'
$Problems = New-Object System.Collections.ArrayList

function Write-Step($Text) { Write-Host ''; Write-Host $Text -ForegroundColor Cyan }
function Write-Good($Text) { Write-Host "  OK    $Text" -ForegroundColor Green }
function Write-Note($Text) { Write-Host "  Note  $Text" -ForegroundColor Yellow }
function Write-Plan($Text) { Write-Host "  Would $Text" -ForegroundColor Magenta }
function Add-Problem($Text) { [void]$Problems.Add($Text); Write-Note $Text }

function Read-YesNo($Question) {
    while ($true) {
        $answer = Read-Host "  $Question (Y/N)"
        if ($answer -match '^\s*(y|yes)\s*$') { return $true }
        if ($answer -match '^\s*(n|no)\s*$') { return $false }
    }
}

function Stop-Setup($Text) {
    Write-Host ''
    Write-Host "  Stopped: $Text" -ForegroundColor Red
    if (-not $DryRun) { [void](Read-Host '  Press Enter to close') }
    exit 1
}

# Lets this window see programs that were installed a moment ago.
function Update-PathFromWindows {
    $all = @($env:Path) + [Environment]::GetEnvironmentVariable('Path', 'Machine') + [Environment]::GetEnvironmentVariable('Path', 'User')
    $env:Path = (($all -join ';') -split ';' | Where-Object { $_ } | Select-Object -Unique) -join ';'
}

function Find-Program($Name) {
    $found = Get-Command $Name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { return $found.Source }
}

function Find-Claude {
    $found = Find-Program 'claude'
    if ($found) { return $found }
    # The Claude desktop app keeps its own copy, which is not on the PATH.
    $places = @(
        "$env:USERPROFILE\.local\bin\claude.exe",
        "$env:LOCALAPPDATA\Claude-Data\*\claude-code\*\claude.exe",
        "$env:LOCALAPPDATA\Claude-Data\*\claude-code\*\*\claude.exe",
        "$env:APPDATA\Claude\claude-code\*\claude.exe",
        "$env:APPDATA\Claude\claude-code\*\*\claude.exe"
    )
    $file = Get-ChildItem -Path $places -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($file) { return $file.FullName }
}

# Windows ships a fake "python" that only opens the Store, so run it to be sure.
function Find-Python {
    foreach ($name in @('python', 'py')) {
        $path = Find-Program $name
        if ($path) {
            $version = ''
            try { $version = (& $path -c 'import sys; print(sys.version_info[0])' 2>$null | Out-String).Trim() } catch { }
            if ($version -eq '3') { return $path }
        }
    }
}

function Confirm-Tool($Label, $WingetId, $Why, [scriptblock]$Find) {
    $path = & $Find
    if ($path) { Write-Good "$Label is installed"; return $path }
    Write-Note "$Label is missing. $Why"
    if ($DryRun) { Write-Plan "ask, then run: winget install --id $WingetId -e"; return }
    if (-not (Find-Program 'winget')) {
        Add-Problem "Windows has no winget here, so install $Label yourself, then run this again."
        return
    }
    if (-not (Read-YesNo "Install $Label now?")) { Add-Problem "$Label was skipped."; return }
    & winget install --id $WingetId -e --source winget --accept-source-agreements --accept-package-agreements | Out-Host
    Update-PathFromWindows
    $path = & $Find
    if ($path) { Write-Good "$Label is installed"; return $path }
    Add-Problem "$Label is not visible yet. Close this window, open it again and rerun."
}

function Read-Settings($Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return (New-Object PSObject) }
    $text = [IO.File]::ReadAllText($Path)
    if (-not $text.Trim()) { return (New-Object PSObject) }
    $data = ConvertFrom-Json -InputObject $text -ErrorAction Stop
    if ($data -isnot [Management.Automation.PSCustomObject]) { throw 'The settings file is not a JSON object.' }
    return $data
}

function Set-Key($Object, $Name, $Value) {
    if ($Object.PSObject.Properties[$Name]) { $Object.$Name = $Value }
    else { $Object | Add-Member -MemberType NoteProperty -Name $Name -Value $Value }
}

# Turns on automatic updates. Every other setting stays as it is.
function Enable-AutoUpdate($Path) {
    $settings = Read-Settings $Path
    if (-not $settings.extraKnownMarketplaces) { Set-Key $settings 'extraKnownMarketplaces' (New-Object PSObject) }
    $markets = $settings.extraKnownMarketplaces
    if (-not $markets.$MarketplaceName) {
        $source = New-Object PSObject -Property @{ source = 'github'; repo = $Repo }
        Set-Key $markets $MarketplaceName (New-Object PSObject -Property @{ source = $source })
    }
    Set-Key $markets.$MarketplaceName 'autoUpdate' $true
    # The Claude desktop app switches plugin updates off. This is Claude's own switch to keep them on.
    if (-not $settings.env) { Set-Key $settings 'env' (New-Object PSObject) }
    Set-Key $settings.env 'FORCE_AUTOUPDATE_PLUGINS' '1'

    $json = ConvertTo-Json -InputObject $settings -Depth 100
    $null = ConvertFrom-Json -InputObject $json -ErrorAction Stop
    $temp = "$Path.design-studio.tmp"
    [IO.File]::WriteAllText($temp, $json, (New-Object Text.UTF8Encoding($false)))
    if (Test-Path -LiteralPath $Path) { [IO.File]::Replace($temp, $Path, [NullString]::Value) }
    else { [IO.File]::Move($temp, $Path) }
}

# ---------------------------------------------------------------- start

Write-Host ''
Write-Host 'Design Studio setup' -ForegroundColor White
if ($DryRun) { Write-Host 'Practice run: nothing will be changed.' -ForegroundColor Magenta }

$ConfigFolder = Join-Path $env:USERPROFILE '.claude'
if ($env:CLAUDE_CONFIG_DIR) { $ConfigFolder = $env:CLAUDE_CONFIG_DIR }
$SettingsPath = Join-Path $ConfigFolder 'settings.json'

Write-Step '1. Checking what is on this computer'
$claude = Confirm-Tool 'Claude Code' 'Anthropic.ClaudeCode' 'Design Studio runs inside it.' { Find-Claude }
$git = Confirm-Tool 'Git' 'Git.Git' 'It downloads Design Studio and its updates.' { Find-Program 'git' }
$node = Confirm-Tool 'Node' 'OpenJS.NodeJS.LTS' 'It is used to build and check websites and videos.' { Find-Program 'node' }
$python = Confirm-Tool 'Python' 'Python.Python.3.13' 'It is used for videos, floor plans and keeping old versions.' { Find-Python }
$ffmpeg = Confirm-Tool 'FFmpeg' 'Gyan.FFmpeg' 'It cuts and saves videos.' { Find-Program 'ffmpeg' }

Write-Step '2. Helpers for videos and floor plans'
$pipText = "python -m pip install $($PythonPackages -join ' ')"
if ($DryRun) { Write-Plan "ask, then run: $pipText"; Write-Plan "run: python -m pip install $SoundPackage" }
elseif (-not $python) { Add-Problem 'The helpers were skipped, because Python is not ready. Websites, posters and logos still work. For videos and floor plans, run this file again.' }
elseif (Read-YesNo 'Install them now? The download is about 200 MB.') {
    & $python -m pip install $PythonPackages | Out-Host
    if ($LASTEXITCODE -eq 0) { Write-Good 'Helpers installed' }
    else { Add-Problem 'The helpers did not install. Websites, posters and logos still work; video editing and floor plans do not. Check the internet connection and run this file again.' }
    & $python -m pip install $SoundPackage | Out-Host
    if ($LASTEXITCODE -eq 0) { Write-Good 'Sound effects installed' }
    else { Add-Problem 'The sound effects did not install. Videos will use the simpler built-in sounds.' }
}
else { Add-Problem 'The helpers were skipped. Video editing and floor plans need them; run this file again when you want them.' }

Write-Step '3. Installing Design Studio'
if ($DryRun) {
    Write-Plan "back up $SettingsPath (if it exists)"
    Write-Plan "run: claude plugin marketplace add $Repo"
    Write-Plan "run: claude plugin install $PluginId"
}
else {
    if (-not $claude) { Stop-Setup 'Claude Code is needed. Install it, then run this again.' }
    if (-not $git) { Stop-Setup 'Git is needed. Install it, then run this again.' }

    # Check the settings file can be read before anything touches it.
    try { $null = Read-Settings $SettingsPath }
    catch { Stop-Setup "Your Claude settings file could not be read, so nothing was changed: $SettingsPath" }
    if (Test-Path -LiteralPath $SettingsPath) {
        $backup = "$SettingsPath.backup-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
        try { Copy-Item -LiteralPath $SettingsPath -Destination $backup -ErrorAction Stop }
        catch { Stop-Setup 'Your Claude settings could not be backed up, so nothing was changed.' }
        Write-Good "Settings backed up to $backup"
    }

    & $claude plugin marketplace add $Repo | Out-Host
    if ($LASTEXITCODE -ne 0) { Stop-Setup "Could not reach $Repo. Check the internet connection and try again." }
    & $claude plugin install $PluginId | Out-Host
    if ($LASTEXITCODE -ne 0) { Stop-Setup 'Design Studio did not install. The message above says why.' }
    Write-Good 'Design Studio and its helper skills are installed'
}

Write-Step '4. Turning on automatic updates'
if ($DryRun) {
    Write-Plan "set extraKnownMarketplaces.$MarketplaceName.autoUpdate to true in $SettingsPath"
    Write-Plan 'set env.FORCE_AUTOUPDATE_PLUGINS to 1 there, so updates also reach the desktop app'
    Write-Plan 'keep every other setting as it is'
}
else {
    try { Enable-AutoUpdate $SettingsPath; Write-Good 'Updates will arrive by themselves' }
    catch { Add-Problem "Automatic updates could not be turned on: $($_.Exception.Message)" }
}

Write-Step 'Finished'
if ($DryRun) { Write-Host '  Practice run complete. Nothing was changed.'; exit 0 }
foreach ($problem in $Problems) { Write-Note $problem }
Write-Host '  Close Claude completely and open it again.'
Write-Host '  Then open Code, choose a folder, and say: make me a poster for my exhibition'
    Write-Host '  Ten more requests to copy are in README.md, next to this file.'
[void](Read-Host '  Press Enter to close')
