# manse-currated-skills

Satu tempat untuk semua skill kurasi tim bot Seira (Monica, Ross, Phoebe).
Setiap skill ada di `skills/<nama>/` dan bisa di-import langsung ke bot Seira dari URL folder-nya.

## Katalog

| Skill | Dipakai oleh | Isi | Sumber | Lisensi |
|---|---|---|---|---|
| `workplace-tidy` | Monica, Ross, Phoebe, Joey, Script Director, Video Editor, Gunther, Janice (wajib semua bot) | Struktur folder kerja rapi, versi lama tidak tertimpa | [tansilandre/workplace-tidy](https://github.com/tansilandre/workplace-tidy) | MIT |
| `brandkit` | Ross | Brand-guidelines board, logo system, identity deck, template brand — Ross edition | [nexu-io/open-design](https://github.com/nexu-io/open-design/blob/main/skills/brandkit/SKILL.md) (diadaptasi) | MIT |
| `copywriting` | Ross | Copywriting hook Indonesia, riset dulu (voice of customer, kompetitor, angka bersumber), blacklist AI-tells | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/blob/main/skills/copywriting/SKILL.md) (diadaptasi) | MIT |
| `image-generation` | Phoebe | Workflow bl CLI (Bailian) wan2.7-image-pro: i2i default, recreate-don't-copy, product fidelity, render-inspect-attach | Buatan tim sendiri (dikemas Monica dari kerja image terverifikasi) | — |
| `market-research` | Ross | TAM/SAM/SOM dua arah + rekonsiliasi, segmentasi, triangulasi demand, audit survei | [borghei/Claude-Skills research-ops](https://github.com/borghei/Claude-Skills/tree/main/research-ops/market-research) | MIT + Commons Clause |
| `product-research` | Ross | Discovery: pilih metode, screener, panduan wawancara, skor bukti jadi insight | [borghei/Claude-Skills research-ops](https://github.com/borghei/Claude-Skills/tree/main/research-ops/product-research) | MIT + Commons Clause |
| `synthetic-buyer-panel` | Ross | Panel pembeli simulasi: buy rate, objection, koridor harga (directional, bukan bukti demand nyata) | [borghei/Claude-Skills research-ops](https://github.com/borghei/Claude-Skills/tree/main/research-ops/synthetic-buyer-panel) | MIT + Commons Clause |
| `video-studio-ops` | Joey, Rachel, Chandler, Gunther, Janice | SOP studio video: peran, tiga gate, jalur idea-to-publish, kontrak task, worktree, cap fix round, retro | [buildwithyerke.com](https://buildwithyerke.com/systems/video-studio/) (diekstrak) | MIT |
| `video-script-director` | Rachel | Cek fakta primer → script tiga beat → storyboard hook 0–3 s → material list → teks per network | [buildwithyerke.com](https://buildwithyerke.com/guides/paper-reels-script/) (diekstrak) | MIT |
| `remotion-video-build` | Chandler | Scene dari satu reference clip, aturan craft, daftar larangan, sound by event, cek stills | [buildwithyerke.com](https://buildwithyerke.com/guides/paper-reels-build/) (diekstrak) | MIT |
| `video-qc-checklist` | Janice | Checklist QC satu halaman + cara memberi verdict dan memblokir hanya dengan bukti | [buildwithyerke.com](https://buildwithyerke.com/downloads/free-preview-paper-videos.txt) (diekstrak) | MIT |
| `video-release-publish` | Gunther | Cover dari render, master A/B, post text per network, lisensi musik, retro | [buildwithyerke.com](https://buildwithyerke.com/guides/paper-reels-review-release/) (diekstrak) | MIT |
| `product-ads-reel` | Rachel, Chandler | Format iklan produk vertikal 15–30 s: hook 1.5 s, satu benefit, satu CTA, klaim whitelist brand | [buildwithyerke.com](https://buildwithyerke.com/guides/paper-reels-script/) (diadaptasi) | MIT |
| `video-word-timings` | Chandler | whisper.cpp → word list, koreksi nama, deteksi kata hilang/ganda, turunkan durasi shot | [buildwithyerke.com](https://buildwithyerke.com/downloads/free-preview-paper-videos.txt) (diekstrak) | MIT |
| `video-worktree-hygiene` | Joey | Satu video = satu folder = satu branch = satu worktree; merge dan bersih-bersih setelah publish | [buildwithyerke.com](https://buildwithyerke.com/guides/parallel-workers-own-worktree/) (diekstrak) | MIT |
| `watch` | Monica, Joey | Tonton video apa pun (URL/lokal): frame dedup scene-aware, OCR, transkrip Whisper lokal, indeks persisten untuk pertanyaan lanjutan | [oxbshw/watch-skill](https://github.com/oxbshw/watch-skill) | MIT |
| `prior-artifact-recovery` | Monica, semua bot | Temukan artefak dari sesi lama, verifikasi state sistem, baru jalankan; tidak menimpa file lama | Buatan tim sendiri | MIT |
| `generate-prompt-image-codex` | Image Generator (Codex) | Ubah ide/brief jadi prompt `gpt-image-2` siap produksi + settings, atau minta varian | Buatan tim sendiri | MIT |
| `generate-actual-image-codex` | Image Generator (Codex) | Panggil endpoint Images/Images-edits OpenAI-compatible, decode `b64_json`, simpan file lokal + verifikasi | Buatan tim sendiri | MIT |

## Cara pasang di Codex

Codex membaca skill dari `$CODEX_HOME/skills` (default `~/.codex/skills`). Salin folder skill ke sana, satu folder per skill, lalu mulai turn baru:

```bash
cp -R skills/workplace-tidy skills/brandkit ~/.codex/skills/
```

Urutan yang dipakai tim untuk dua project Codex (Video Editor dan Image Generator):

```bash
mkdir -p ~/.codex/skills
cp -R skills/{workplace-tidy,brandkit,copywriting} ~/.codex/skills/
cp -R skills/{video-studio-ops,video-script-director,remotion-video-build,video-qc-checklist,video-release-publish,product-ads-reel,video-word-timings,video-worktree-hygiene,watch} ~/.codex/skills/
cp -R skills/{image-generation,image-editing,visual-reference-sourcing,generate-prompt-image-codex,generate-actual-image-codex} ~/.codex/skills/
```

Untuk gambar, Codex memakai tool bawaan `image_gen` (skill sistem `imagegen`, tanpa API key, cukup login ChatGPT di Codex). Dua skill `generate-*` di atas hanya fallback bila tool bawaan tidak tersedia dan `OPENAI_API_KEY`/gateway tersedia.

## Cara pasang di Seira

Import skill dari URL folder GitHub-nya (SKILL.md + references ikut otomatis), misalnya:

```text
https://github.com/tansilandre/manse-currated-skills/tree/main/skills/market-research
```

Untuk skill research-ops, `scripts/` (Python stdlib) dan `assets/` (template + sample JSON) tidak ikut import otomatis — download dari repo ini ke folder skill yang aktif, lalu uji satu script per skill.

## Catatan kurasi

- Frontmatter `description` semua skill ditulis satu baris dikutip ganda (parser skill Seira tidak meng-expand YAML block scalar).
- Deskripsi `market-research`, `product-research`, `synthetic-buyer-panel` diterjemahkan ke Indonesia + trigger words; body, references, scripts, dan assets tidak diubah dari upstream.
- `brandkit` dan `copywriting` adalah edisi adaptasi tim (konteks Seira, output Indonesia, aturan riset dan brandkit); komentar provenance ada di dalam SKILL.md masing-masing.
- Hasil `synthetic-buyer-panel` selalu directional — bukan bukti demand nyata.
- Lisensi tiap skill ada di file `LICENSE` dalam foldernya. Commons Clause artinya boleh dipakai/dibagikan bebas, tapi tidak boleh dijual sebagai produk berbayar.
