# manse-currated-skills

Satu tempat untuk semua skill kurasi tim bot Seira (Monica, Ross, Phoebe).
Setiap skill ada di `skills/<nama>/` dan bisa di-import langsung ke bot Seira dari URL folder-nya.

## Katalog

| Skill | Dipakai oleh | Isi | Sumber | Lisensi |
|---|---|---|---|---|
| `workplace-tidy` | Monica, Ross, Phoebe (wajib semua bot) | Struktur folder kerja rapi, versi lama tidak tertimpa | [tansilandre/workplace-tidy](https://github.com/tansilandre/workplace-tidy) | MIT |
| `brandkit` | Ross | Brand-guidelines board, logo system, identity deck, template brand — Ross edition | [nexu-io/open-design](https://github.com/nexu-io/open-design/blob/main/skills/brandkit/SKILL.md) (diadaptasi) | MIT |
| `copywriting` | Ross | Copywriting hook Indonesia, riset dulu (voice of customer, kompetitor, angka bersumber), blacklist AI-tells | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/blob/main/skills/copywriting/SKILL.md) (diadaptasi) | MIT |
| `image-generation` | Phoebe | Workflow bl CLI (Bailian) wan2.7-image-pro: i2i default, recreate-don't-copy, product fidelity, render-inspect-attach | Buatan tim sendiri (dikemas Monica dari kerja image terverifikasi) | — |
| `market-research` | Ross | TAM/SAM/SOM dua arah + rekonsiliasi, segmentasi, triangulasi demand, audit survei | [borghei/Claude-Skills research-ops](https://github.com/borghei/Claude-Skills/tree/main/research-ops/market-research) | MIT + Commons Clause |
| `product-research` | Ross | Discovery: pilih metode, screener, panduan wawancara, skor bukti jadi insight | [borghei/Claude-Skills research-ops](https://github.com/borghei/Claude-Skills/tree/main/research-ops/product-research) | MIT + Commons Clause |
| `synthetic-buyer-panel` | Ross | Panel pembeli simulasi: buy rate, objection, koridor harga (directional, bukan bukti demand nyata) | [borghei/Claude-Skills research-ops](https://github.com/borghei/Claude-Skills/tree/main/research-ops/synthetic-buyer-panel) | MIT + Commons Clause |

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
