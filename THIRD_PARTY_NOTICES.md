# Third-party notices and references

HyperOrcus is an unofficial, non-commercial research project for the LAMZU ORCUS H20 8K mouse and Crystal 8K receiver. It is not affiliated with, sponsored by, or endorsed by LAMZU, Razer, Endgame Gear, XBAB Tech, Nuitfanee, Qiye-Theideamaker, or the maintainers of the reference projects listed below.

No vendor firmware, official updater executable, HEX image, ZIP package, vendor web script, or downloaded research copy is distributed in this repository. Names and links are provided for attribution, interoperability research, and provenance only.

## Source projects and licenses

### SuperLamzu — MIT

- Repository: <https://github.com/Nuitfanee/SuperLamzu>
- Also referenced by the user: <https://github.com/LovelyO0Sam/SuperLamzu-ORCUS>
- Copyright (c) 2026 Nuitfanee
- The ORCUS firmware builder, overlays, protocol work and verification scripts in `OrcusConfig/` are built on top of SuperLamzu and depend on a local SuperLamzu checkout at build time. The MIT permission notice is included in `LICENSE-SuperLamzu.txt`.

### ViperV4Pro-OpenConfig — non-commercial attribution license

- Repository: <https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig>
- Copyright (c) 2026 Qiye-Theideamaker
- The native C# WinForms configurator uses the visual language, UI controls and interaction structure of ViperV4Pro-OpenConfig. Its full upstream license is included in `LICENSE`.
- The upstream shared GUI source files `ViperConfig4/UiTheme.cs`, `ViperConfig4/UiControls.cs` and `ViperConfig4/app.ico` are **not copied into this repository**. Builders must obtain them from the upstream project under its license (the scripts expect them at `..\ViperConfig4` relative to `OrcusConfig`).

## Research references

These sources informed register mapping, protocol analysis and timing experiments. No implementation source code from these references is included unless it is covered by the SuperLamzu or Viper notices above.

- **XBAB Tech** — <https://xbabtech.com/> and <https://ctrl.xbabtech.com/>
  - Public articles: [firmware](https://xbabtech.com/blog/firmware/), [smoothing](https://xbabtech.com/blog/smoothing/), [downshift](https://xbabtech.com/blog/downshift/), [sensorlock](https://xbabtech.com/blog/sensorlock/).
  - Used as cross-platform background on sensor smoothing, downshift, reading/frame timing, Motion Sync, SensorLock, and the public XA25 `.fw` packaging/protocol. ORCUS is a PAW3955 custom sensor; PAW3950 values and semantics are not assumed to be identical.
  - XA25 firmware and downloaded control-page resources are not redistributed here.
- **PureSync** — MIT-licensed frame-synchronization project.
  - The W278 gate mode follows the PureSync "Locked" operating principle (frame rate slightly above poll rate, per-poll shutter gating with a fixed release lead). No PureSync implementation code is copied; the Orcus timing constants come from this project's own W234 measurements.
- **Hyperdrako** — <https://gitlab.jaceee.dev/open/hyperdrako>
  - Used as a read-only reference for software frame-lock architecture, motion feedback, register write protection and failure recovery. No Hyperdrako implementation is copied into this repository.
- **V6S research** — <https://github.com/ChuJianXx/v6s-research>
  - Independent review of software frame synchronization, phase capture and failure modes; read-only reference only.
- **OpenMouse-Project/mouse-protocol** — <https://github.com/OpenMouse-Project/mouse-protocol>
  - Public reverse-engineering information for the Endgame Gear EL1/OP1 configuration protocol, used as a cross-reference for configuration-field semantics. Not an ORCUS implementation and not redistributed here.
- **Endgame Gear EL1/OP1 official tools** — local, user-supplied updater/configurator resources used only for read-only static analysis. They are not distributed in this repository. The first-stage analysis concluded that the EGG firmware payloads cannot be decrypted from public tools alone; see `OrcusConfig/SOFTWARE_SYNC_RESEARCH.md`.
- **LAMZU official ORCUS 0.0.1.9 firmware and upgrade tools** — local, user-supplied baseline and recovery inputs. They are not distributed in this repository.

## Attribution notes

- The original C# source headers in `OrcusConfig/` retain the Qiye-Theideamaker authorship and non-commercial notices.
- The SuperLamzu MIT notice is retained verbatim in `LICENSE-SuperLamzu.txt`.
- The ViperV4Pro-OpenConfig non-commercial, attribution, share-alike and no-reposting license is retained verbatim in `LICENSE`.
- If a file carries a more specific upstream header or license, that header or license controls for that file.
- This notice does not grant rights to vendor firmware, trademarks, keys, or third-party material not authored by the project contributors.
