# Changelog

All notable changes to **ER & Trauma 2569** are documented in this file.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) ·
Versioning: [Semantic Versioning](https://semver.org/).

## [1.0.1] — 2026-12-30

### Fixed
- `assets/site.webmanifest` ชี้ `start_url` ไป `../guide.html` ที่ไม่มีใน repo — เปลี่ยนเป็น `../index.html` (ติดตั้งเป็นแอปแล้วเปิดไม่เจอ 404 อีก)

### Changed
- `scripts/check.py` ตรวจว่า `start_url` ของ manifest resolve ไปไฟล์ที่มีจริง

## [1.0.0] — 2026-12-29

First public release.

### Added
- คู่มือหน้าเดียวสำหรับบล็อค ER & Trauma (2–29 พ.ย. 2569) — ภาค ก ER · ภาค ข G-trauma 16A1 · ภาค ค แผนทบทวน · Checklist
- ตารางเวร เกณฑ์ประเมิน หัตถการ และตารางสอนของรายวิชา 3000539 Emergency Medicine I และ 3000537 Traumatology
- ไฟล์ `ER-Trauma-2569.pdf` สำหรับพิมพ์/แชร์ + ปุ่มพิมพ์ (`Ctrl + P`)
- ธีมมืด, identity mark, favicons และ share card
- `LICENSE` — CC BY-NC-SA 4.0
- `CHANGELOG.md` และ release notes `docs/releases/v1.0.0.md`

[1.0.1]: https://github.com/Plub-Supanut/mdcu-er-trauma-2569/releases/tag/v1.0.1
[1.0.0]: https://github.com/Plub-Supanut/mdcu-er-trauma-2569/releases/tag/v1.0.0
