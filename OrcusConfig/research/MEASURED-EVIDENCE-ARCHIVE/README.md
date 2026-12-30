# Sensor, register and SensorLock evidence

Supplement to the source archive. This is a research-data snapshot, **not** a firmware release. It retains original bytes for the selected measurements and logs (except the separately labelled redacted W134 status). Each file is enumerated by original relative location and SHA-256 in [MANIFEST.csv](MANIFEST.csv). Data copied from release evidence and old local observation backups is stored here; original research data retains its research directory. Duplicate historical evidence may intentionally exist at more than one path.

## Start here

- [Full Beta10 sensor register table](release/beta10/Orcus-registers.csv), and tables for [Beta4](release/beta4/Orcus-registers.csv), [Beta5](release/beta5/Orcus-registers.csv), [Beta6](release/beta6/Orcus-registers.csv), [Beta7](release/beta7/Orcus-registers.csv), [Beta8](release/beta8/Orcus-registers.csv), [Beta9](release/beta9/Orcus-registers.csv).
- [GPIO/MOTION pin observations and early sensor snapshots](backups/).
- [Original measurement traces](../../measurements/), including host batch timing, sensor-gate audits, and idle/motion observations.
- [Release evidence](release/), including wired and wireless comparison logs and SensorLock reports.
- [Project research index](../../RESEARCH-INDEX.md), [FrameSync notes](../../FRAMESYNC_RESEARCH.md), and [SensorLock gap analysis](../../SENSORLOCK_GAP.md).

The historical files distinguish native register observation, model-only results, logic-frame counts, and host-arrival timing imperfectly. These measurements do not by themselves establish optical exposure identity or physical sensor-to-USB latency. Consult the specific run metadata before interpreting them. Device inventory, identifiers, unrelated captures, vendor binaries, and protected firmware packaging are intentionally excluded. Historical paths to local input files may not resolve on GitHub.
