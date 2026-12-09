Siapkan Content Studio (video editing + animasi) di folder ini, pakai repo https://github.com/tansilandre/manse-currated-skills.

1. Pasang skill + harness untuk Claude Code di komputer ini dan bangun studio di folder ini dengan installer resmi. Pilih perintah sesuai OS saya, dan minta izin kalau perlu:
   - macOS / Linux: curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --agent claude --studio .
   - Windows: $s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Agent claude -Studio .
2. Lalu buka skill studio-setup yang baru terpasang (folder skills Claude, biasanya ~/.claude/skills/studio-setup/SKILL.md) dan ikuti bagian "Setup pertama" sampai selesai, termasuk Brand Profile dari brandkit di 0_Source/. Kalau 0_Source/ kosong, tawarkan pilihannya ke saya.
3. Tutup dengan tabel singkat: apa yang sudah siap, apa yang kurang, dan langkah saya berikutnya.

Jangan bikin video dulu. Tanya saya sebelum memasang software lain.
