<#
.SYNOPSIS
  manse-currated-skills - installer skill + harness Content Studio untuk Codex (ChatGPT) dan Claude Code
  (Windows PowerShell 5.1+ / PowerShell 7).

.EXAMPLE
  # Codex: pasang semua skill + bangun studio di folder sekarang (tanpa clone):
  $s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Studio .

.EXAMPLE
  # Claude Code:
  $s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Agent claude -Studio .

.EXAMPLE
  # Dari clone repo (kalau .ps1 diblokir execution policy, pakai -ExecutionPolicy Bypass):
  powershell -ExecutionPolicy Bypass -File .\install.ps1 -Only image,video
  powershell -ExecutionPolicy Bypass -File .\install.ps1 -List
  powershell -ExecutionPolicy Bypass -File .\install.ps1 -Uninstall -Agent both

.NOTES
  Windows lama yang gagal dengan "Could not create SSL/TLS secure channel": jalankan dulu
  [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072
#>
[CmdletBinding()]
param(
  [string]$Studio = "",
  [string[]]$Only = @("all"),
  [string]$Ref = "main",
  [string]$Dest = "",
  [ValidateSet('codex', 'claude', 'both')][string]$Agent = 'codex',
  [switch]$Claude,
  [switch]$List,
  [switch]$Uninstall
)

Set-StrictMode -Off
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$RepoSlug = 'tansilandre/manse-currated-skills'
$RepoUrl = "https://github.com/$RepoSlug"
$RefSet = $PSBoundParameters.ContainsKey('Ref')
if ($Claude) { $Agent = 'claude' }
$Agents = if ($Agent -eq 'both') { @('codex', 'claude') } else { @($Agent) }
if ($Dest -and $Agents.Count -gt 1) { throw "-Dest hanya bisa dipakai dengan satu agent." }

function Get-FullPath([string]$Path) {
  # Path absolut menurut lokasi PowerShell sekarang (bukan cwd proses), tanpa wajib sudah ada.
  return $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path)
}

# Codex memakai %USERPROFILE%\.codex dan Claude Code %USERPROFILE%\.claude.
# $HOME di PowerShell 5.1 bisa menunjuk drive H:\ di PC kantor, jadi USERPROFILE didahulukan.
$UserHome = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }
$CodexHome = Get-FullPath $(if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $UserHome '.codex' })
$ClaudeHome = Get-FullPath $(if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $UserHome '.claude' })
$Stamp = Get-Date -Format 'yyyyMMdd-HHmmss'

function Get-AgentDest([string]$A) {
  if ($Dest) { return (Get-FullPath $Dest).TrimEnd('\', '/') }
  if ($A -eq 'claude') { return (Join-Path $ClaudeHome 'skills') }
  return (Join-Path $CodexHome 'skills')
}
function Get-AgentLabel([string]$A) { if ($A -eq 'claude') { 'Claude Code' } else { 'Codex (ChatGPT)' } }
# Backup di sebelah folder skill (drive yang sama), supaya Move-Item tidak gagal lintas drive.
function Get-AgentBackup([string]$D) { return (Join-Path (Join-Path (Split-Path -Parent $D) 'skills-backup') $Stamp) }

function Say([string]$m) { Write-Host $m }
function Warn([string]$m) { Write-Warning $m }

function Get-ManifestSkills([string]$ManifestPath) {
  if (-not (Test-Path -LiteralPath $ManifestPath)) { return @() }
  try { return @((Get-Content -LiteralPath $ManifestPath -Raw | ConvertFrom-Json).skills) } catch { return @() }
}

function Write-Utf8NoBom([string]$Path, [string]$Text) {
  [IO.File]::WriteAllText($Path, $Text, (New-Object Text.UTF8Encoding $false))
}

function Get-FullName([string]$Path) {
  return (Get-Item -LiteralPath $Path -Force).FullName.TrimEnd('\', '/')
}

function Get-ChildEntry([string]$Dir, [string]$Name) {
  # Juga menemukan symlink/junction yang rusak (Test-Path mengikuti link dan bisa bilang tidak ada).
  if (-not (Test-Path -LiteralPath $Dir)) { return $null }
  return Get-ChildItem -LiteralPath $Dir -Force | Where-Object { $_.Name -eq $Name } | Select-Object -First 1
}

function Test-SameDir([string]$A, [string]$B) {
  $ra = Get-FullName $A; $rb = Get-FullName $B
  $fa = @(Get-ChildItem -LiteralPath $ra -Recurse -File -Force | ForEach-Object { $_.FullName.Substring($ra.Length) } | Sort-Object)
  $fb = @(Get-ChildItem -LiteralPath $rb -Recurse -File -Force | ForEach-Object { $_.FullName.Substring($rb.Length) } | Sort-Object)
  if (($fa -join '|') -ne ($fb -join '|')) { return $false }
  foreach ($rel in $fa) {
    $ha = (Get-FileHash -LiteralPath (Join-Path $ra $rel) -Algorithm SHA256).Hash
    $hb = (Get-FileHash -LiteralPath (Join-Path $rb $rel) -Algorithm SHA256).Hash
    if ($ha -ne $hb) { return $false }
  }
  return $true
}

# ---------- uninstall ----------
if ($Uninstall) {
  $total = 0
  foreach ($ag in $Agents) {
    $d = Get-AgentDest $ag
    $manifest = Join-Path $d '.manse-currated-skills.json'
    $names = @(Get-ManifestSkills $manifest)
    if ($names.Count -eq 0) { Say ("{0}: tidak ada manifest di {1}, dilewati" -f (Get-AgentLabel $ag), $manifest); continue }
    $backup = Get-AgentBackup $d
    New-Item -ItemType Directory -Force -Path $backup | Out-Null
    $n = 0
    foreach ($name in $names) {
      $entry = Get-ChildEntry $d $name
      if ($entry) { Move-Item -LiteralPath $entry.FullName -Destination (Join-Path $backup $name); $n++; Say "lepas  $name" }
    }
    Move-Item -LiteralPath $manifest -Destination $backup -ErrorAction SilentlyContinue
    Say ("{0}: {1} skill dilepas. Salinannya di {2}" -f (Get-AgentLabel $ag), $n, $backup)
    $total += $n
  }
  if ($total -eq 0) { throw "Tidak ada skill yang dilepas." }
  Say "Folder studio tidak disentuh. Buka sesi baru supaya daftar skill segar."
  return
}

# ---------- studio: cek lokasi sebelum mengunduh apa pun ----------
$StudioPath = $null
if ($Studio) {
  $StudioPath = Get-FullPath $Studio
  if ($env:windir -and $StudioPath.StartsWith($env:windir, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Folder studio ada di dalam $env:windir. Pindah dulu ke folder kerja (mis. cd `$HOME\Documents\My_Studio), lalu jalankan lagi."
  }
}

# ---------- sumber: clone lokal atau unduh ----------
$Src = $null
$Commit = 'unknown'
$Tmp = $null
if ($PSScriptRoot -and -not $RefSet -and (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'skills')) -and (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'bundles.txt'))) {
  $Src = $PSScriptRoot
  $Ref = 'local'
  if (Get-Command git -ErrorAction SilentlyContinue) {
    $prev = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    $c = & git -C $Src rev-parse HEAD 2>$null
    if ($LASTEXITCODE -eq 0 -and $c) { $Commit = "$c".Trim() }
    $b = & git -C $Src rev-parse --abbrev-ref HEAD 2>$null
    if ($LASTEXITCODE -eq 0 -and $b) { $Ref = "$b".Trim() }
    $ErrorActionPreference = $prev
  }
}

try {
  if (-not $Src) {
    try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch { }
    # GetTempPath() memberi path panjang (bukan 8.3) - jangan ganti dengan $env:TEMP.
    $Tmp = Join-Path ([IO.Path]::GetTempPath()) ("manse-skills-" + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Force -Path $Tmp | Out-Null
    $repoDir = Join-Path $Tmp 'repo'
    Say "Mengunduh $RepoUrl ($Ref) ..."
    $cloned = $false
    if (Get-Command git -ErrorAction SilentlyContinue) {
      $prev = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
      & git clone --depth 1 --branch $Ref -q "$RepoUrl.git" $repoDir 2>&1 | Out-Null
      if ($LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath (Join-Path $repoDir 'bundles.txt'))) {
        $cloned = $true
        $Commit = ("" + (& git -C $repoDir rev-parse HEAD 2>$null)).Trim()
      }
      $ErrorActionPreference = $prev
    }
    if (-not $cloned) {
      if (Test-Path -LiteralPath $repoDir) { Remove-Item -LiteralPath $repoDir -Recurse -Force }
      $zip = Join-Path $Tmp 'repo.zip'
      Invoke-WebRequest -UseBasicParsing -Uri "https://codeload.github.com/$RepoSlug/zip/$Ref" -OutFile $zip
      $x = Join-Path $Tmp 'x'
      Expand-Archive -LiteralPath $zip -DestinationPath $x -Force
      $inner = Get-ChildItem -LiteralPath $x -Directory | Select-Object -First 1
      Move-Item -LiteralPath $inner.FullName -Destination $repoDir
      $Commit = "zip:$Ref"
    }
    $Src = $repoDir
  }

  $bundleFile = Join-Path $Src 'bundles.txt'
  if (-not (Test-Path -LiteralPath $bundleFile)) { throw "bundles.txt tidak ditemukan di $Src" }
  $bundleLines = Get-Content -LiteralPath $bundleFile

  function Get-Bundle([string]$Name) {
    foreach ($line in $bundleLines) {
      if ($line -match ("^" + [regex]::Escape($Name) + ":\s*(.*)$")) { return @($Matches[1].Trim() -split '\s+' | Where-Object { $_ }) }
    }
    return @()
  }
  $skillsRoot = Join-Path $Src 'skills'
  $allSkills = @(Get-ChildItem -LiteralPath $skillsRoot -Directory | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') } | ForEach-Object { $_.Name } | Sort-Object)

  if ($List) {
    Say "Bundle di $RepoUrl ($Ref):"
    $bundleLines | Where-Object { $_ -match '^[a-z]+:' } | ForEach-Object { Say "  $_" }
    Say ""
    Say ("Semua skill: " + ($allSkills -join ' '))
    return
  }

  # ---------- daftar skill ----------
  $onlyList = @($Only | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim().ToLower() } | Where-Object { $_ })
  if ($onlyList -contains 'all') {
    $want = $allSkills
  } else {
    $want = @(Get-Bundle 'core')
    foreach ($b in $onlyList) {
      if ($b -eq 'core') { continue }
      $l = Get-Bundle $b
      if ($l.Count -eq 0) { throw "Bundle tidak dikenal: $b (pilihan: image, video, research)" }
      $want += $l
    }
  }
  $names = @()
  foreach ($n in $want) { if ($names -notcontains $n) { $names += $n } }

  # ---------- pasang per agent ----------
  $summary = @()
  foreach ($ag in $Agents) {
    $d = Get-AgentDest $ag
    $manifest = Join-Path $d '.manse-currated-skills.json'
    $backup = Get-AgentBackup $d
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    Say ""
    Say ("Memasang skill untuk {0} ke {1}" -f (Get-AgentLabel $ag), $d)
    $installed = 0; $same = 0; $updated = 0
    foreach ($name in $names) {
      $s = Join-Path $skillsRoot $name
      $dst = Join-Path $d $name
      if (-not (Test-Path -LiteralPath (Join-Path $s 'SKILL.md'))) { Warn "lewati $name (tidak ada SKILL.md)"; continue }
      $state = 'baru  '
      $entry = Get-ChildEntry $d $name
      if ($entry) {
        $isLink = [bool]($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)
        if (-not $isLink -and $entry.PSIsContainer -and (Test-SameDir $s $dst)) { Say "  sama   $name"; $same++; $installed++; continue }
        New-Item -ItemType Directory -Force -Path $backup | Out-Null
        Move-Item -LiteralPath $entry.FullName -Destination (Join-Path $backup $name)
        $state = if ($isLink) { 'ganti ' } else { 'update' }
        $updated++
      }
      Copy-Item -LiteralPath $s -Destination $dst -Recurse
      Get-ChildItem -LiteralPath $dst -Recurse -Force -Filter '.DS_Store' -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
      Say "  $state $name"
      $installed++
    }

    # manifest (gabung dengan instalasi sebelumnya)
    $merged = @()
    foreach ($n in (@(Get-ManifestSkills $manifest) + $names)) {
      if ($n -and ($merged -notcontains $n) -and (Test-Path -LiteralPath (Join-Path (Join-Path $d $n) 'SKILL.md'))) { $merged += $n }
    }
    $obj = [ordered]@{
      repo = $RepoUrl; ref = $Ref; commit = $Commit
      installed_at = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ', [Globalization.CultureInfo]::InvariantCulture)
      installer = 'install.ps1'; agent = $ag; skills = $merged
    }
    Write-Utf8NoBom $manifest ($obj | ConvertTo-Json -Depth 4)
    $summary += ("OK {0}: {1} skill di {2} ({3} diperbarui, {4} sudah sama)" -f (Get-AgentLabel $ag), $installed, $d, $updated, $same)
    if (Test-Path -LiteralPath $backup) { $summary += "   versi lama dibackup ke $backup" }
  }

  # ---------- studio ----------
  $StudioAbs = $null; $created = 0; $kept = 0
  if ($StudioPath) {
    $tpl = Join-Path $Src 'skills/studio-setup/templates/studio'
    if (-not (Test-Path -LiteralPath $tpl)) { throw "Template studio tidak ditemukan ($tpl)" }
    $tpl = Get-FullName $tpl
    New-Item -ItemType Directory -Force -Path $StudioPath | Out-Null
    $StudioAbs = Get-FullName $StudioPath
    Get-ChildItem -LiteralPath $tpl -Recurse -Directory -Force | ForEach-Object {
      $rel = $_.FullName.Substring($tpl.Length).TrimStart('\', '/')
      New-Item -ItemType Directory -Force -Path (Join-Path $StudioAbs $rel) | Out-Null
    }
    Get-ChildItem -LiteralPath $tpl -Recurse -File -Force | Where-Object { @('.gitkeep', '.DS_Store') -notcontains $_.Name } | ForEach-Object {
      $rel = $_.FullName.Substring($tpl.Length).TrimStart('\', '/')
      $target = Join-Path $StudioAbs $rel
      if (Test-Path -LiteralPath $target) { $kept++ } else { Copy-Item -LiteralPath $_.FullName -Destination $target; $created++ }
    }
  }

  # ---------- ringkasan ----------
  Say ""
  Say "Selesai."
  $summary | ForEach-Object { Say $_ }
  if ($StudioAbs) { Say "OK Studio: $StudioAbs ($created file baru, $kept sudah ada dan dibiarkan)" }
  if ($Agents -contains 'codex') {
    if (-not (Test-Path -LiteralPath (Join-Path $CodexHome 'skills/.system/imagegen'))) {
      Warn "Skill sistem 'imagegen' belum terlihat. Buka Codex sekali (atau update Codex), lalu buka sesi baru agar tool image_gen tersedia."
    }
    if (-not (Get-Command codex -ErrorAction SilentlyContinue)) { Warn "Perintah 'codex' tidak ditemukan. Pasang Codex dulu: https://github.com/openai/codex" }
  }
  if (($Agents -contains 'claude') -and -not (Get-Command claude -ErrorAction SilentlyContinue)) {
    Warn "Perintah 'claude' tidak ditemukan di terminal ini. Pakai aplikasi Claude (tab Code) atau pasang Claude Code: https://claude.com/claude-code"
  }
  Say ""
  Say "Berikutnya:"
  if ($StudioAbs) {
    Say "  1. Buka sesi BARU (skill baru terbaca di sesi baru)."
    if ($Agent -eq 'claude') {
      Say ("  2. Video: buka Claude Code di `"" + (Join-Path $StudioAbs '3_Video_Animation') + "`" lalu tempel Prompt 3")
      Say "     Gambar AI butuh Codex (langganan ChatGPT). Tanpa itu, pakai foto sendiri."
    } else {
      Say ("  2. Gambar: buka Codex di `"" + (Join-Path $StudioAbs '2_Image_Generation') + "`" lalu tempel Prompt 2")
      Say ("  3. Video:  buka Codex atau Claude Code di `"" + (Join-Path $StudioAbs '3_Video_Animation') + "`" lalu tempel Prompt 3")
    }
  } else {
    Say "  Buat studio: jalankan lagi dengan -Studio <folder>, atau tempel Prompt 1."
  }
  Say "  Prompt: $RepoUrl#mulai-dalam-3-prompt"
}
finally {
  if ($Tmp -and (Test-Path -LiteralPath $Tmp)) { Remove-Item -LiteralPath $Tmp -Recurse -Force -ErrorAction SilentlyContinue }
}
