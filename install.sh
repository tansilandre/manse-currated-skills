#!/usr/bin/env bash
# manse-currated-skills — installer skill + harness untuk Codex (macOS / Linux / WSL / Git Bash)
#
# Pakai (tanpa clone):
#   curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --studio .
# Pakai (dari clone):
#   bash install.sh [opsi]
#
# Opsi:
#   --studio DIR    bangun folder Content Studio di DIR (file yang sudah ada tidak ditimpa)
#   --only LIST     pasang sebagian: image, video, research (dipisah koma). core selalu ikut.
#   --ref REF       branch/tag repo (default: main)
#   --dest DIR      folder skill tujuan (default: $CODEX_HOME/skills atau ~/.codex/skills)
#   --list          tampilkan bundle dan skill, lalu keluar
#   --uninstall     lepas semua skill yang dipasang installer ini (dipindah ke skills-backup)
#   -h, --help      bantuan ini
set -euo pipefail

REPO_SLUG="tansilandre/manse-currated-skills"
REPO_URL="https://github.com/$REPO_SLUG"
REF="main"
REF_SET=0
ONLY="all"
STUDIO=""
DEST=""
DO_LIST=0
DO_UNINSTALL=0

say()  { printf '%s\n' "$*"; }
warn() { printf 'PERINGATAN: %s\n' "$*" >&2; }
die()  { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

usage() {
  cat <<'EOF'
Installer skill + harness Content Studio untuk Codex.

  bash install.sh [--studio DIR] [--only image,video,research] [--ref REF] [--dest DIR]
  bash install.sh --list
  bash install.sh --uninstall

  --studio DIR   bangun folder Content Studio di DIR (file yang sudah ada tidak ditimpa)
  --only LIST    pasang sebagian: image, video, research (core selalu ikut)
  --ref REF      branch/tag repo (default: main)
  --dest DIR     folder skill tujuan (default: $CODEX_HOME/skills atau ~/.codex/skills)
  --list         tampilkan bundle dan skill
  --uninstall    lepas skill yang dipasang installer ini (dipindah ke skills-backup)
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --studio)    [ $# -ge 2 ] || die "--studio butuh folder"; STUDIO="$2"; shift 2 ;;
    --studio=*)  STUDIO="${1#*=}"; shift ;;
    --only)      [ $# -ge 2 ] || die "--only butuh daftar bundle"; ONLY="$2"; shift 2 ;;
    --only=*)    ONLY="${1#*=}"; shift ;;
    --ref)       [ $# -ge 2 ] || die "--ref butuh nama branch/tag"; REF="$2"; REF_SET=1; shift 2 ;;
    --ref=*)     REF="${1#*=}"; REF_SET=1; shift ;;
    --dest)      [ $# -ge 2 ] || die "--dest butuh folder"; DEST="$2"; shift 2 ;;
    --dest=*)    DEST="${1#*=}"; shift ;;
    --list)      DO_LIST=1; shift ;;
    --uninstall) DO_UNINSTALL=1; shift ;;
    -h|--help)   usage; exit 0 ;;
    *)           die "opsi tidak dikenal: $1 (pakai --help)" ;;
  esac
done

CODEX_HOME_DIR="${CODEX_HOME:-$HOME/.codex}"
DEST="${DEST:-$CODEX_HOME_DIR/skills}"
MANIFEST="$DEST/.manse-currated-skills.json"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$CODEX_HOME_DIR/skills-backup/$STAMP"

manifest_skills() {
  [ -f "$MANIFEST" ] || return 0
  sed -n '/"skills": *\[/,/\]/p' "$MANIFEST" | sed -n 's/^ *"\([A-Za-z0-9._-]*\)",\{0,1\} *$/\1/p'
}

# ---------- uninstall ----------
if [ "$DO_UNINSTALL" -eq 1 ]; then
  names="$(manifest_skills)"
  [ -n "$names" ] || die "tidak ada manifest di $MANIFEST — tidak ada yang dilepas"
  mkdir -p "$BACKUP"
  n=0
  for name in $names; do
    if [ -e "$DEST/$name" ] || [ -L "$DEST/$name" ]; then
      mv "$DEST/$name" "$BACKUP/$name"; n=$((n+1)); say "lepas  $name"
    fi
  done
  mv "$MANIFEST" "$BACKUP/" 2>/dev/null || true
  say ""
  say "Selesai: $n skill dilepas. Salinannya disimpan di $BACKUP"
  say "Folder studio tidak disentuh. Buka sesi Codex baru supaya daftar skill segar."
  exit 0
fi

# ---------- sumber: clone lokal atau unduh ----------
SRC=""
COMMIT="unknown"
SCRIPT_PATH="${BASH_SOURCE[0]:-}"
if [ -n "$SCRIPT_PATH" ] && [ -f "$SCRIPT_PATH" ] && [ "$REF_SET" -eq 0 ]; then
  here="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
  if [ -d "$here/skills" ] && [ -f "$here/bundles.txt" ]; then
    SRC="$here"
    if command -v git >/dev/null 2>&1 && git -C "$SRC" rev-parse HEAD >/dev/null 2>&1; then
      COMMIT="$(git -C "$SRC" rev-parse HEAD)"
      REF="$(git -C "$SRC" rev-parse --abbrev-ref HEAD 2>/dev/null || echo local)"
    else
      REF="local"
    fi
  fi
fi

TMP=""
cleanup() { [ -n "$TMP" ] && rm -rf "$TMP"; }
trap cleanup EXIT

if [ -z "$SRC" ]; then
  TMP="$(mktemp -d 2>/dev/null || mktemp -d -t manse-skills)"
  say "Mengunduh $REPO_URL ($REF) ..."
  if command -v git >/dev/null 2>&1 && git clone --depth 1 --branch "$REF" -q "$REPO_URL.git" "$TMP/repo" 2>/dev/null; then
    COMMIT="$(git -C "$TMP/repo" rev-parse HEAD)"
  else
    url="https://codeload.github.com/$REPO_SLUG/tar.gz/$REF"
    mkdir -p "$TMP/x"
    if command -v curl >/dev/null 2>&1; then
      curl -fsSL "$url" | tar -xz -C "$TMP/x" || die "gagal mengunduh $url"
    elif command -v wget >/dev/null 2>&1; then
      wget -qO- "$url" | tar -xz -C "$TMP/x" || die "gagal mengunduh $url"
    else
      die "butuh git, curl, atau wget untuk mengunduh repo"
    fi
    mv "$TMP"/x/*/ "$TMP/repo"
    COMMIT="tarball:$REF"
  fi
  SRC="$TMP/repo"
fi

[ -f "$SRC/bundles.txt" ] || die "bundles.txt tidak ditemukan di sumber ($SRC)"

bundle() { sed -n "s/^$1:[[:space:]]*//p" "$SRC/bundles.txt"; }
all_skills() { for d in "$SRC"/skills/*/; do [ -f "$d/SKILL.md" ] && basename "$d"; done; }

if [ "$DO_LIST" -eq 1 ]; then
  say "Bundle di $REPO_URL ($REF):"
  grep -E '^[a-z]+:' "$SRC/bundles.txt" | sed 's/^/  /'
  say ""
  say "Semua skill: $(all_skills | tr '\n' ' ')"
  exit 0
fi

# ---------- daftar skill yang dipasang ----------
WANT=""
if [ "$ONLY" = "all" ]; then
  WANT="$(all_skills | tr '\n' ' ')"
else
  WANT="$(bundle core)"
  for b in $(printf '%s' "$ONLY" | tr ',' ' '); do
    case "$b" in core) continue ;; esac
    list="$(bundle "$b")"
    [ -n "$list" ] || die "bundle tidak dikenal: $b (pilihan: image, video, research)"
    WANT="$WANT $list"
  done
fi
# hapus duplikat, jaga urutan
NAMES=""
for n in $WANT; do case " $NAMES " in *" $n "*) ;; *) NAMES="$NAMES $n" ;; esac; done

# ---------- pasang ----------
mkdir -p "$DEST"
say ""
say "Memasang skill ke $DEST"
installed=0; same=0; updated=0
for name in $NAMES; do
  src="$SRC/skills/$name"
  dst="$DEST/$name"
  if [ ! -f "$src/SKILL.md" ]; then warn "lewati $name (tidak ada SKILL.md)"; continue; fi
  if [ -L "$dst" ]; then
    mkdir -p "$BACKUP"; mv "$dst" "$BACKUP/$name"; state="ganti "; updated=$((updated+1))
  elif [ -d "$dst" ]; then
    if diff -rq "$src" "$dst" >/dev/null 2>&1; then
      say "  sama   $name"; same=$((same+1)); installed=$((installed+1)); continue
    fi
    mkdir -p "$BACKUP"; mv "$dst" "$BACKUP/$name"; state="update"; updated=$((updated+1))
  else
    state="baru  "
  fi
  cp -R "$src" "$dst"
  find "$dst" -name '.DS_Store' -delete 2>/dev/null || true
  say "  $state $name"
  installed=$((installed+1))
done

# manifest (gabung dengan instalasi sebelumnya)
ALL_NAMES="$(manifest_skills | tr '\n' ' ') $NAMES"
MERGED=""
for n in $ALL_NAMES; do
  [ -f "$DEST/$n/SKILL.md" ] || continue
  case " $MERGED " in *" $n "*) ;; *) MERGED="$MERGED $n" ;; esac
done
{
  printf '{\n'
  printf '  "repo": "%s",\n' "$REPO_URL"
  printf '  "ref": "%s",\n' "$REF"
  printf '  "commit": "%s",\n' "$COMMIT"
  printf '  "installed_at": "%s",\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf '  "installer": "install.sh",\n'
  printf '  "skills": [\n'
  set -- $MERGED
  while [ $# -gt 0 ]; do
    if [ $# -gt 1 ]; then printf '    "%s",\n' "$1"; else printf '    "%s"\n' "$1"; fi
    shift
  done
  printf '  ]\n}\n'
} > "$MANIFEST"

# ---------- studio ----------
STUDIO_ABS=""
if [ -n "$STUDIO" ]; then
  tpl="$SRC/skills/studio-setup/templates/studio"
  [ -d "$tpl" ] || die "template studio tidak ditemukan ($tpl)"
  mkdir -p "$STUDIO"
  STUDIO_ABS="$(cd "$STUDIO" && pwd)"
  created=0; kept=0
  while IFS= read -r d; do mkdir -p "$STUDIO_ABS/${d#./}"; done < <(cd "$tpl" && find . -type d)
  while IFS= read -r f; do
    rel="${f#./}"
    case "$(basename "$rel")" in .gitkeep|.DS_Store) continue ;; esac
    if [ -e "$STUDIO_ABS/$rel" ]; then kept=$((kept+1)); else cp "$tpl/$rel" "$STUDIO_ABS/$rel"; created=$((created+1)); fi
  done < <(cd "$tpl" && find . -type f)
fi

# ---------- ringkasan ----------
say ""
say "Selesai ✓  $installed skill siap di $DEST ($updated diperbarui, $same sudah sama)"
[ -d "$BACKUP" ] && say "   Versi lama dibackup ke $BACKUP"
if [ -n "$STUDIO_ABS" ]; then
  say "   Studio: $STUDIO_ABS ($created file baru, $kept sudah ada dan dibiarkan)"
fi
if [ -d "$CODEX_HOME_DIR/skills/.system/imagegen" ]; then
  :
else
  warn "skill sistem 'imagegen' belum terlihat di $CODEX_HOME_DIR/skills/.system — update Codex lalu buka sesi baru agar tool image_gen tersedia."
fi
command -v codex >/dev/null 2>&1 || warn "perintah 'codex' tidak ditemukan. Pasang Codex dulu: https://github.com/openai/codex"
say ""
say "Berikutnya:"
if [ -n "$STUDIO_ABS" ]; then
  say "  1. Buka sesi Codex BARU (skill baru terbaca di sesi baru)."
  say "  2. Gambar: buka Codex di \"$STUDIO_ABS/2_Image_Generation\" lalu tempel Prompt 2"
  say "  3. Video:  buka Codex di \"$STUDIO_ABS/3_Video_Animation\" lalu tempel Prompt 3"
else
  say "  Buat studio: jalankan lagi dengan --studio <folder>, atau tempel Prompt 1 di Codex."
fi
say "  Prompt: $REPO_URL#mulai-dalam-3-prompt"
