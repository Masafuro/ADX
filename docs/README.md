<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX `docs/` Directory Boundary & Permalink Contract

> **Role of `docs/`**: This directory serves as the **Public Interface & Permalink Surface** of the ADX repository. External websites (`arle.cc`), published Hackaday.io logs, jsDelivr CDN links, and GitHub Pages tools point directly to paths under `docs/`.

To prevent confusion between authoritative engineering specifications, storytelling media, and web tools, every subdirectory inside `docs/` belongs strictly to one of **three zones**:

---

## 1. Zone Classification

| Zone | Paths | Authority / Trust Level | URL Stability Rule |
| :--- | :--- | :--- | :--- |
| **`[SSOT]` Authoritative Specs & Guides** | [`spec/`](spec/)<br>[`en/`](en/) / [`ja/`](ja/)<br>[`datasheet/`](datasheet/) / [`images/`](images/) | **Datasheet-grade Single Source of Truth.** Hardware, enclosure, and firmware designs MUST follow `spec/` (English canonical) and its companion guides. | **Permalink Locked.** Do not move or rename canonical specification files (`spec/ADX_PINOUT.md`, `en/8858_formfactor.md`, etc.). |
| **`[Media / CDN]` Dev Stories & Blog Assets** | [`blog/`](blog/) | **Non-SSOT (Storytelling / Dev Logs).** Published articles for Hackaday.io and build scripts. May describe historical experiments or retired prototypes—never treat as a datasheet. | **CDN Locked (`blog/images/`).** `docs/blog/images/` is hotlinked via jsDelivr CDN from published Hackaday.io posts and MUST NOT be moved or deleted. |
| **`[Web / PWA]` GitHub Pages Web Tools** | [`index.html`](index.html)<br>[`flasher/`](flasher/) | **Non-SSOT (Browser / PWA Slot).** Reserved for GitHub Pages (`main:/docs`) web utilities (currently hosting legacy CORE-A / MR32 WebSerial tools). | **Protected Slot.** Keep isolated from specifications; future ADX Web/PWA tools may be hosted here. |

---

## 2. Quick Navigation to Authoritative Specs (`[SSOT]`)

- **Repository Home (English)**: [../README.md](../README.md)
- **Repository Home (日本語)**: [ja/README.md](ja/README.md)
- **20-Pin Expansion Bus (SSOT)**: [spec/ADX_PINOUT.md](spec/ADX_PINOUT.md) (`ADX-BUS-SPEC-v5.0`)
- **MCU Pin Mappings (SSOT)**: [spec/mcu_mapping/attiny1616.md](spec/mcu_mapping/attiny1616.md) | [spec/mcu_mapping/ch32x035.md](spec/mcu_mapping/ch32x035.md)
- **8858 Form Factor (`v0.2`)**: [en/8858_formfactor.md](en/8858_formfactor.md) | [ja/8858_formfactor.md](ja/8858_formfactor.md)
- **Design Guidelines (RFC 2119)**: [en/adx_formfactor_guidelines.md](en/adx_formfactor_guidelines.md) | [ja/adx_formfactor_guidelines.md](ja/adx_formfactor_guidelines.md)
- **PCB Silkscreen & Typography Rules (`v1.0`)**: [en/pcb_typography_rules.md](en/pcb_typography_rules.md) | [ja/pcb_typography_rules.md](ja/pcb_typography_rules.md)
- **Hardware Naming & Grade Rules**: [en/hardware_naming_rules.md](en/hardware_naming_rules.md) | [ja/hardware_naming_rules.md](ja/hardware_naming_rules.md)

---

## 3. Maintenance Rules (Non-Negotiable)

1. **No internal memos or planning docs inside `docs/`**: All plans, strategy notes, reports, and cafe logs belong in [`../memo/`](../memo/).
2. **No duplicate English README**: The canonical English entry point is [`../README.md`](../README.md) at the repository root. Do not recreate `docs/en/README.md`.
3. **Never break external permalinks**: Before renaming or moving any file in `docs/`, verify that it is not referenced by `arle.cc` (`site/`), Hackaday.io (`docs/blog/`), or GitHub Pages.
