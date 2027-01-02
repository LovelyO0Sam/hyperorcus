// Configurator 1.62: automatic recovery after wake / hot-plug, plus
// configuration drift detection. Pure host-side feature: it only replays
// the last successfully applied configuration through the existing config
// writes (WriteR1 / WriteSensorCfg / WritePolling / SensorArm). It never
// flashes firmware and never invokes an updater.
//
// Safety rules:
//  - The desired snapshot is captured only from a verified successful
//    APPLY (device readback), persisted under %AppData%\OrcusH20Config,
//    and cleared on factory reset. Schema 0x234 keeps its existing W239
//    preset mechanism and is not captured here.
//  - Restore runs only when the connected device reports the exact same
//    schema and profile as the snapshot; otherwise it refuses without
//    writing. Adaptive mode on W276-W279 (schema 0x257-0x25a, guard
//    INVSTATE fault) is refused outright.
//  - Unapplied UI edits (dirty) suspend recovery; it never fights the
//    user. Drift detection is notify-only by default; automatic
//    re-apply is opt-in and rate-limited by a cooldown.
//  - Retries are bounded (MaxAttempts with backoff), plug-bounce aborts
//    are capped, and every incident is counted and logged.
using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Forms;

namespace OrcusH20Config {
    enum AutoEvent { Wake, Arrived, Removed, DriftDetected }
    enum AutoAction { None, StartRestore, NotifyDrift }
    enum RestoreOutcome { Success, AlreadyMatches, NotFound, Refused, TransientFailure, AbortedByRemoval }

    // Pure decision state machine: no HID, no WinForms, injected clock.
    // The form executes StartRestore and reports the outcome back.
    sealed class AutoRecoveryEngine {
        public const int MaxAttempts = 5;
        public const int DebounceMs = 800;
        public const int DriftCooldownMs = 300000;
        public const int MaxAbortsPerIncident = 10;
        public const int MaxPostponeMs = 600000;
        public static readonly int[] BackoffMs = new int[] { 1000, 2000, 4000, 8000, 16000 };

        public bool Enabled = true;
        public bool DriftAutoApply = false;

        public int Incidents, Coalesced, RestoreOk, RestoreVerified, RestoreFailed;
        public int DriftSeen, DriftNotified, GiveUps, Refusals, Aborts;

        bool incidentActive, executing, abortRequested;
        int attempt, abortCount;
        long dueMs, incidentStartMs, lastDriftApplyMs = -DriftCooldownMs, lastDriftNotifyMs = -DriftCooldownMs;
        string source = "";

        public bool IncidentActive { get { return incidentActive; } }
        public bool Executing { get { return executing; } }
        public bool AbortRequested { get { return abortRequested; } }
        public string Source { get { return source; } }
        public int Attempt { get { return attempt; } }

        void StartIncident(string src, long nowMs) {
            incidentActive = true; executing = false; abortRequested = false;
            attempt = 0; abortCount = 0; source = src;
            incidentStartMs = nowMs; dueMs = nowMs + DebounceMs;
            Incidents++;
        }
        void CloseIncident() {
            incidentActive = false; executing = false; abortRequested = false; source = "";
        }

        public AutoAction OnEvent(AutoEvent e, long nowMs, bool hasDesired) {
            if (!Enabled || !hasDesired) return AutoAction.None;
            if (e == AutoEvent.Wake || e == AutoEvent.Arrived) {
                if (executing) {
                    // A fresh arrival/wake during execution re-runs the
                    // (idempotent) restore once the current attempt ends.
                    abortRequested = true; Coalesced++;
                    return AutoAction.None;
                }
                if (incidentActive) {
                    dueMs = nowMs + DebounceMs; Coalesced++;
                    return AutoAction.None;
                }
                StartIncident(e == AutoEvent.Wake ? "wake" : "arrival", nowMs);
                return AutoAction.None;
            }
            if (e == AutoEvent.Removed) {
                if (executing) { abortRequested = true; return AutoAction.None; }
                // Device gone before the restore fired: cancel; the next
                // arrival starts a fresh incident. No NotFound retry storm.
                if (incidentActive) CloseIncident();
                return AutoAction.None;
            }
            // DriftDetected
            DriftSeen++;
            if (incidentActive || executing) return AutoAction.None;
            if (DriftAutoApply && nowMs - lastDriftApplyMs >= DriftCooldownMs) {
                lastDriftApplyMs = nowMs;
                StartIncident("drift", nowMs);
                return AutoAction.None;
            }
            if (nowMs - lastDriftNotifyMs >= DriftCooldownMs) {
                lastDriftNotifyMs = nowMs; DriftNotified++;
                return AutoAction.NotifyDrift;
            }
            return AutoAction.None;
        }

        public AutoAction OnTick(long nowMs) {
            if (!Enabled || !incidentActive || executing || nowMs < dueMs)
                return AutoAction.None;
            executing = true; abortRequested = false;
            return AutoAction.StartRestore;
        }

        // User is editing (dirty UI): push the restore out, but not forever.
        public bool Postpone(long nowMs) {
            executing = false;
            if (!incidentActive) return false;
            if (nowMs - incidentStartMs > MaxPostponeMs) {
                CloseIncident(); GiveUps++; RestoreFailed++;
                return false;
            }
            dueMs = nowMs + 5000;
            return true;
        }

        public void OnOutcome(RestoreOutcome o, long nowMs) {
            executing = false;
            if (!incidentActive) return;
            if (o == RestoreOutcome.Success || o == RestoreOutcome.AlreadyMatches) {
                if (o == RestoreOutcome.Success) RestoreOk++; else RestoreVerified++;
                CloseIncident();
                return;
            }
            if (o == RestoreOutcome.Refused) {
                Refusals++; RestoreFailed++;
                CloseIncident();
                return;
            }
            if (o == RestoreOutcome.AbortedByRemoval) {
                Aborts++; abortCount++;
                if (abortCount > MaxAbortsPerIncident) {
                    GiveUps++; RestoreFailed++;
                    CloseIncident();
                    return;
                }
                abortRequested = false;
                dueMs = nowMs + DebounceMs;
                return;
            }
            // NotFound / TransientFailure: bounded backoff, then give up.
            attempt++;
            if (attempt >= MaxAttempts) {
                GiveUps++; RestoreFailed++;
                CloseIncident();
                return;
            }
            dueMs = nowMs + BackoffMs[attempt - 1];
        }
    }

    // Snapshot of the last verified applied configuration.
    sealed class DesiredConfig {
        public int Schema, Profile, PollingHz;
        public bool Receiver, LockOn;
        // R1 fields
        public bool Gate, Adaptive;
        public int Phase, Period, Gain, Run, LegacyFlags, LegacyHighDpi;
        // Pre-R1 fields
        public int Flags, FpsPacked;

        public bool R1 { get { return SensorCfg.IsR1(Schema); } }
        public bool FaultAdaptive {
            get { return Adaptive && Schema >= 0x257 && Schema <= 0x25a; }
        }
        // W285 (0x260) idle probe shift tests the watchdog
        // counter, not the gate bit: never restore bit4 there.
        public bool FaultIdle {
            get { return Schema == 0x260 && (LegacyFlags & 0x10) != 0; }
        }
        // W282-W287 (0x25d-0x262) dispatcher never extracts the
        // page number: GET/APPLY routes are dead, restore would
        // only fail or pass to stock. Refuse outright.
        // W271-W290 (0x253-0x265) adaptive guard cbz / edge pop
        // truncation: in-time phase0 lands mid-guard and
        // rewrites recovery/skip counters and CC. Refuse
        // adaptive restore; continuous/gate unaffected.
        public bool FaultGuardCbz {
            get { return Adaptive && Schema >= 0x253 && Schema <= 0x265; }
        }
        public bool FaultDispatcher {
            get { return Schema >= 0x25d && Schema <= 0x262; }
        }
        // W280-W292 (0x25b-0x267) sync_enter occupied cbnz
        // truncation: arm ignores an occupied SPI BUSY and
        // writes the sync table concurrently. Auto-restore
        // after wake/hot-plug is exactly when stock config
        // writes may be in flight; refuse, upgrade W293.
        public bool FaultOccupied {
            get { return Schema >= 0x25b && Schema <= 0x267; }
        }
        // W273/W274/W276 (0x255-0x257) producer depth>=2
        // merge branch bhs.w #merge is mis-encoded by
        // Keystone and branches wild in every mode (fixed
        // W277). Refuse auto-restore outright.
        public bool FaultMerge {
            get { return Schema >= 0x255 && Schema <= 0x257; }
        }
        // W261 (0x249) deadline guard overwrites r7, which
        // the takeover ISR does not save: arming hangs the
        // mouse on the first tick in every mode (fixed
        // W262). Refuse auto-restore that would re-arm;
        // lock-off param restore stays allowed.
        public bool Fault261 {
            get { return Schema == 0x249 && LockOn; }
        }

        public static DesiredConfig Capture(SensorCfg cfg, StatusData st, bool receiver) {
            if (cfg == null || !cfg.Supported || cfg.Schema == 0x234) return null;
            var d = new DesiredConfig {
                Schema = cfg.Schema, Profile = st.Profile, PollingHz = st.PollingHz,
                Receiver = receiver, LockOn = cfg.Mode == 3,
                Gate = cfg.Gate, Adaptive = cfg.Adaptive, Phase = cfg.Phase,
                Period = cfg.Period, Gain = cfg.Gain, Run = cfg.Run,
                LegacyFlags = cfg.LegacyFlags, LegacyHighDpi = cfg.LegacyHighDpi,
                Flags = cfg.Flags, FpsPacked = cfg.FpsId | cfg.HighDpi << 4
            };
            d.Validate();
            return d;
        }

        void Validate() {
            if (Profile < 1 || Profile > 5) throw new InvalidDataException("profile");
            if (R1) {
                SensorCfg.PackR1Ex(Schema, Phase, Period, Gain, Run, LegacyFlags, LegacyHighDpi);
                if (Adaptive && !Gate) throw new InvalidDataException("adaptive without gate");
            } else {
                if (Flags < 0 || Flags > 255 || FpsPacked < 0 || FpsPacked > 255)
                    throw new InvalidDataException("legacy fields");
            }
        }

        public bool ParamsMatch(SensorCfg cfg) {
            if (cfg == null || !cfg.Supported || cfg.Schema != Schema) return false;
            if (R1)
                return cfg.Gate == Gate && cfg.Adaptive == Adaptive && cfg.Phase == Phase &&
                    cfg.Period == Period && cfg.Gain == Gain && cfg.Run == Run &&
                    (cfg.LegacyFlags & (Schema == 0x260 ? ~0x10 : ~0)) ==
                        (LegacyFlags & (Schema == 0x260 ? ~0x10 : ~0)) &&
                    cfg.LegacyHighDpi == LegacyHighDpi;
            return cfg.Flags == Flags && (cfg.FpsId | cfg.HighDpi << 4) == FpsPacked;
        }

        public bool ModeMatch(SensorCfg cfg) {
            if (cfg == null || !cfg.Supported) return false;
            return LockOn ? cfg.Mode == 3 : cfg.Mode == 0;
        }

        public byte[] R1Payload() {
            byte[] data = SensorCfg.PackR1Ex(Schema, Phase, Period, Gain, Run,
                Schema == 0x260 ? LegacyFlags & ~0x10 : LegacyFlags, LegacyHighDpi);
            if (Schema >= 0x238 && Gate) data[0] |= 128;
            if (Schema >= 0x239 && Gate && Adaptive && !SensorCfg.FaultAdaptiveSchema(Schema)) data[1] |= 128;
            if (Schema >= 0x259 && Schema <= 0x25a && Gate && !Adaptive) data[1] = 91;
            return data;
        }

        public string Describe() {
            return "schema 0x" + Schema.ToString("X3") + " profile " + Profile +
                (LockOn ? " lock-on" : " lock-off") +
                (R1 ? " phase " + Phase + " period " + Period + " gain " + Gain + " run " + Run +
                      (Gate ? " gate" : "") + (Adaptive ? " adaptive" : "") : " flags 0x" + Flags.ToString("X2"));
        }

        public string Serialize() {
            var sb = new StringBuilder();
            sb.Append("version=1\n");
            sb.Append("schema=").Append(Schema).Append('\n');
            sb.Append("profile=").Append(Profile).Append('\n');
            sb.Append("polling=").Append(PollingHz).Append('\n');
            sb.Append("receiver=").Append(Receiver ? 1 : 0).Append('\n');
            sb.Append("lock=").Append(LockOn ? 1 : 0).Append('\n');
            sb.Append("gate=").Append(Gate ? 1 : 0).Append('\n');
            sb.Append("adaptive=").Append(Adaptive ? 1 : 0).Append('\n');
            sb.Append("phase=").Append(Phase).Append('\n');
            sb.Append("period=").Append(Period).Append('\n');
            sb.Append("gain=").Append(Gain).Append('\n');
            sb.Append("run=").Append(Run).Append('\n');
            sb.Append("legacyFlags=").Append(LegacyFlags).Append('\n');
            sb.Append("legacyHighDpi=").Append(LegacyHighDpi).Append('\n');
            sb.Append("flags=").Append(Flags).Append('\n');
            sb.Append("fps=").Append(FpsPacked).Append('\n');
            return sb.ToString();
        }

        public static DesiredConfig Parse(string text) {
            if (text == null) return null;
            var d = new DesiredConfig();
            bool versionOk = false;
            // CFG191: strict desired-file parse. A
            // truncated/corrupt file previously parsed
            // with default-zero fields (missing phase/
            // period/lock) and duplicate keys were
            // last-wins, so auto-restore could write
            // parameters nobody captured. Require
            // every Serialize key exactly once, bool
            // fields 0/1 and a known polling rate.
            var seen = new System.Collections.Generic.HashSet<string>();
            foreach (string raw in text.Split('\n')) {
                string line = raw.Trim();
                if (line.Length == 0) continue;
                int eq = line.IndexOf('=');
                if (eq <= 0) return null;
                string k = line.Substring(0, eq), v = line.Substring(eq + 1);
                if (!seen.Add(k)) return null;
                int n;
                if (!int.TryParse(v, out n)) return null;
                if ((k == "receiver" || k == "lock" ||
                     k == "gate" || k == "adaptive") &&
                    n != 0 && n != 1) return null;
                switch (k) {
                    case "version": versionOk = n == 1; break;
                    case "schema": d.Schema = n; break;
                    case "profile": d.Profile = n; break;
                    case "polling": d.PollingHz = n; break;
                    case "receiver": d.Receiver = n != 0; break;
                    case "lock": d.LockOn = n != 0; break;
                    case "gate": d.Gate = n != 0; break;
                    case "adaptive": d.Adaptive = n != 0; break;
                    case "phase": d.Phase = n; break;
                    case "period": d.Period = n; break;
                    case "gain": d.Gain = n; break;
                    case "run": d.Run = n; break;
                    case "legacyFlags": d.LegacyFlags = n; break;
                    case "legacyHighDpi": d.LegacyHighDpi = n; break;
                    case "flags": d.Flags = n; break;
                    case "fps": d.FpsPacked = n; break;
                    default: return null;
                }
            }
            if (!versionOk || seen.Count != 16 ||
                d.Schema == 0 || d.Schema == 0x234) return null;
            if (d.PollingHz != 125 && d.PollingHz != 250 &&
                d.PollingHz != 500 && d.PollingHz != 1000 &&
                d.PollingHz != 2000 && d.PollingHz != 4000 &&
                d.PollingHz != 8000) return null;
            try { d.Validate(); } catch { return null; }
            return d;
        }
    }

    sealed partial class DriverForm {
        readonly AutoRecoveryEngine autoEngine = new AutoRecoveryEngine();
        DesiredConfig desired;
        System.Windows.Forms.Timer autoTick, driftTick;
        CheckBox chkAutoRestore, chkDriftAuto;
        Label lblAutoCount;
        IntPtr deviceNotifyHandle = IntPtr.Zero;
        bool autoBusy, autoReady;

        [DllImport("user32.dll", SetLastError = true)]
        static extern IntPtr RegisterDeviceNotificationW(IntPtr recipient, IntPtr filter, uint flags);
        [DllImport("user32.dll", SetLastError = true)]
        static extern bool UnregisterDeviceNotification(IntPtr handle);

        const int WM_DEVICECHANGE = 0x0219;
        const int WM_POWERBROADCAST = 0x0218;
        const int DBT_DEVICEARRIVAL = 0x8000;
        const int DBT_DEVICEREMOVECOMPLETE = 0x8004;
        const int DBT_DEVTYP_DEVICEINTERFACE = 0x00000005;
        const int PBT_APMRESUMESUSPEND = 0x0007;
        const int PBT_APMRESUMEAUTOMATIC = 0x0012;

        static readonly long Clock0 = System.Diagnostics.Stopwatch.GetTimestamp();
        static long NowMs() {
            return (System.Diagnostics.Stopwatch.GetTimestamp() - Clock0) * 1000 /
                System.Diagnostics.Stopwatch.Frequency;
        }

        string AutoDir() {
            return Path.Combine(Environment.GetFolderPath(
                Environment.SpecialFolder.ApplicationData), "OrcusH20Config");
        }
        string DesiredPath() { return Path.Combine(AutoDir(), "desired-config.txt"); }
        string AutoOptionsPath() { return Path.Combine(AutoDir(), "autorecovery.txt"); }
        string AutoLogPath() { return Path.Combine(AutoDir(), "autorecovery.log"); }

        void AutoLog(string msg) {
            if (!autoReady) return; // demo/preview: no side effects
            try {
                Directory.CreateDirectory(AutoDir());
                string path = AutoLogPath();
                var fi = new FileInfo(path);
                if (fi.Exists && fi.Length > 262144) {
                    string old = path + ".old";
                    if (File.Exists(old)) File.Delete(old);
                    File.Move(path, old);
                }
                File.AppendAllText(path,
                    DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + " " + msg + "\n");
            } catch { }
            UpdateAutoCount();
        }

        void UpdateAutoCount() {
            if (lblAutoCount == null) return;
            lblAutoCount.Text = "恢复 " + autoEngine.RestoreOk + "/" + autoEngine.RestoreVerified +
                " 失败 " + autoEngine.RestoreFailed + " 漂移 " + autoEngine.DriftSeen;
        }

        void BuildAutoRecoveryControls(TabPage p) {
            chkAutoRestore = CheckAt(p, "自动恢复（唤醒/热插拔）", 32, 472, 250, 20);
            tip.SetToolTip(chkAutoRestore,
                "系统睡眠唤醒、设备拔插或接收器重连后，自动重连并恢复上次 APPLY 的配置与接管状态。" +
                "仅在协议与配置档完全一致时写入；有未应用更改时暂停。不会刷固件。");
            chkDriftAuto = CheckAt(p, "漂移自动重下发", 290, 472, 170, 20);
            tip.SetToolTip(chkDriftAuto,
                "每 30 秒校验设备实际配置与期望配置。默认只提示不写入；勾选后不一致时自动重下发（5 分钟冷却）。" +
                "手动改动请用 APPLY，APPLY 会更新期望配置。");
            lblAutoCount = LabelAt(p, "", 466, 472, 170, 20);
            lblAutoCount.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            lblAutoCount.ForeColor = Theme.Muted;
            chkAutoRestore.CheckedChanged += delegate {
                if (!autoReady) return;
                autoEngine.Enabled = chkAutoRestore.Checked;
                SaveAutoOptions();
                AutoLog("auto-restore " + (chkAutoRestore.Checked ? "enabled" : "disabled"));
            };
            chkDriftAuto.CheckedChanged += delegate {
                if (!autoReady) return;
                autoEngine.DriftAutoApply = chkDriftAuto.Checked;
                SaveAutoOptions();
                AutoLog("drift auto-apply " + (chkDriftAuto.Checked ? "enabled" : "disabled"));
            };
        }

        void SaveAutoOptions() {
            try {
                Directory.CreateDirectory(AutoDir());
                File.WriteAllText(AutoOptionsPath(),
                    "enabled=" + (autoEngine.Enabled ? 1 : 0) + "\n" +
                    "driftAuto=" + (autoEngine.DriftAutoApply ? 1 : 0) + "\n");
            } catch { }
        }

        void LoadAutoState() {
            try {
                string p = AutoOptionsPath();
                if (File.Exists(p)) {
                    // CFG192: strict options parse. The
                    // old scan ignored unknown lines and
                    // duplicate keys last-won, so a
                    // truncated or tampered options file
                    // could silently enable auto-restore
                    // and drift auto-apply. Require
                    // exactly enabled/driftAuto once
                    // each with 0/1; anything else keeps
                    // both off.
                    int enabled = -1, driftAuto = -1;
                    bool ok = true;
                    foreach (string raw in File.ReadAllLines(p)) {
                        string line = raw.Trim();
                        if (line.Length == 0) continue;
                        string[] kv = line.Split('=');
                        int v;
                        if (kv.Length != 2 ||
                            !int.TryParse(kv[1], out v) ||
                            (v != 0 && v != 1)) { ok = false; break; }
                        if (kv[0] == "enabled" && enabled < 0) enabled = v;
                        else if (kv[0] == "driftAuto" && driftAuto < 0) driftAuto = v;
                        else { ok = false; break; }
                    }
                    if (ok && enabled >= 0 && driftAuto >= 0) {
                        autoEngine.Enabled = enabled == 1;
                        autoEngine.DriftAutoApply = driftAuto == 1;
                    } else {
                        autoEngine.Enabled = false;
                        autoEngine.DriftAutoApply = false;
                        AutoLog("auto options invalid, auto-restore off");
                    }
                }
            } catch { }
            try {
                string p = DesiredPath();
                if (File.Exists(p)) {
                    desired = DesiredConfig.Parse(File.ReadAllText(p));
                    if (desired == null) AutoLog("desired snapshot invalid, ignored");
                    else AutoLog("desired loaded: " + desired.Describe());
                }
            } catch { desired = null; }
            if (chkAutoRestore != null) chkAutoRestore.Checked = autoEngine.Enabled;
            if (chkDriftAuto != null) chkDriftAuto.Checked = autoEngine.DriftAutoApply;
            UpdateAutoCount();
        }

        void InitAutoRecovery(bool live) {
            autoReady = live;
            LoadAutoState();
            if (!live) return;
            if (IsHandleCreated) RegisterNotifications();
            autoTick = new System.Windows.Forms.Timer { Interval = 250 };
            autoTick.Tick += delegate { AutoTick(); };
            autoTick.Start();
            driftTick = new System.Windows.Forms.Timer { Interval = 30000 };
            driftTick.Tick += delegate { DriftCheck(); };
            driftTick.Start();
            FormClosed += delegate {
                if (autoTick != null) autoTick.Stop();
                if (driftTick != null) driftTick.Stop();
            };
            // Configurator opened after a replug/wake: verify once.
            if (desired != null)
                autoEngine.OnEvent(AutoEvent.Arrived, NowMs(), true);
        }

        protected override void OnHandleCreated(EventArgs e) {
            base.OnHandleCreated(e);
            RegisterNotifications();
        }

        void RegisterNotifications() {
            if (!autoReady || deviceNotifyHandle != IntPtr.Zero) return;
            try {
                // DEV_BROADCAST_DEVICEINTERFACE_W for the HID interface class.
                var guid = new Guid("4d1e55b2-f16f-11cf-88cb-001111000030");
                IntPtr buf = Marshal.AllocHGlobal(32);
                try {
                    for (int i = 0; i < 32; i++) Marshal.WriteByte(buf, i, 0);
                    Marshal.WriteInt32(buf, 0, 32);                       // dbcc_size
                    Marshal.WriteInt32(buf, 4, DBT_DEVTYP_DEVICEINTERFACE); // dbcc_devicetype
                    Marshal.Copy(guid.ToByteArray(), 0, new IntPtr(buf.ToInt64() + 12), 16);
                    deviceNotifyHandle = RegisterDeviceNotificationW(Handle, buf, 0);
                } finally { Marshal.FreeHGlobal(buf); }
                if (deviceNotifyHandle == IntPtr.Zero)
                    AutoLog("RegisterDeviceNotification failed, hot-plug events unavailable");
            } catch (Exception ex) { AutoLog("device notification setup failed: " + ex.Message); }
        }

        protected override void OnHandleDestroyed(EventArgs e) {
            if (deviceNotifyHandle != IntPtr.Zero) {
                try { UnregisterDeviceNotification(deviceNotifyHandle); } catch { }
                deviceNotifyHandle = IntPtr.Zero;
            }
            base.OnHandleDestroyed(e);
        }

        protected override void WndProc(ref Message m) {
            if (autoReady && m.Msg == WM_DEVICECHANGE) {
                int w = m.WParam.ToInt32();
                if (w == DBT_DEVICEARRIVAL || w == DBT_DEVICEREMOVECOMPLETE) {
                    // Only react to device-interface notifications when the
                    // payload says so; other broadcasts still pass through.
                    bool iface = true;
                    if (m.LParam != IntPtr.Zero) {
                        try {
                            iface = Marshal.ReadInt32(m.LParam, 4) == DBT_DEVTYP_DEVICEINTERFACE;
                            if (iface) {
                                // dbcc_name follows size/type/reserved/GUID.
                                // Ignore other HID devices (keyboards etc.);
                                // an unreadable name still reacts.
                                string name = Marshal.PtrToStringUni(
                                    new IntPtr(m.LParam.ToInt64() + 28));
                                if (name != null && name.Length > 0 &&
                                    name.ToUpperInvariant().IndexOf("VID_37B0") < 0)
                                    iface = false;
                            }
                        } catch { iface = false; }
                    }
                    if (iface) {
                        AutoEvent ev = w == DBT_DEVICEARRIVAL ? AutoEvent.Arrived : AutoEvent.Removed;
                        AutoLog("device " + (ev == AutoEvent.Arrived ? "arrival" : "removed"));
                        autoEngine.OnEvent(ev, NowMs(), desired != null);
                    }
                }
            } else if (autoReady && m.Msg == WM_POWERBROADCAST) {
                int w = m.WParam.ToInt32();
                if (w == PBT_APMRESUMEAUTOMATIC || w == PBT_APMRESUMESUSPEND) {
                    AutoLog("system resume");
                    autoEngine.OnEvent(AutoEvent.Wake, NowMs(), desired != null);
                }
            }
            base.WndProc(ref m);
        }

        void AutoTick() {
            if (autoBusy || preview) return;
            if (autoEngine.OnTick(NowMs()) != AutoAction.StartRestore) return;
            if (dirty || loading || !tabs.Enabled) { // tabs disabled while sampling
                if (!autoEngine.Postpone(NowMs()))
                    AutoLog("restore dropped: UI stayed dirty past postpone cap");
                return;
            }
            autoBusy = true;
            string detail;
            RestoreOutcome outcome;
            try { outcome = ExecuteRestore(out detail); }
            catch (Exception ex) { outcome = RestoreOutcome.TransientFailure; detail = ex.Message; }
            autoBusy = false;
            AutoLog("restore [" + autoEngine.Source + " attempt " + (autoEngine.Attempt + 1) +
                "] -> " + outcome + (detail.Length > 0 ? ": " + detail : ""));
            autoEngine.OnOutcome(outcome, NowMs());
            UpdateAutoCount();
            if (outcome == RestoreOutcome.Success) {
                lblStatus.Text = "已自动恢复配置与接管状态（" + detail + "）";
                lblStatus.ForeColor = Theme.Ok;
            } else if (outcome == RestoreOutcome.Refused) {
                lblStatus.Text = "自动恢复已拒绝：" + detail;
                lblStatus.ForeColor = Theme.Warn;
            } else if (!autoEngine.IncidentActive && outcome != RestoreOutcome.AlreadyMatches) {
                lblStatus.Text = "自动恢复失败，已停止重试：" + detail + "（可手动重新读取）";
                lblStatus.ForeColor = Theme.Warn;
            }
        }

        void DriftCheck() {
            if (autoBusy || preview || desired == null || !autoEngine.Enabled) return;
            if (dirty || loading || !canWrite || !dev.IsOpen || !tabs.Enabled) return;
            if (WindowState == FormWindowState.Minimized) return;
            if (autoEngine.IncidentActive) return;
            SensorCfg cfg;
            try { cfg = dev.ReadSensorCfg(); }
            catch (Exception ex) {
                AutoLog("drift check read failed: " + ex.Message);
                return;
            }
            if (cfg.Supported && cfg.Schema == desired.Schema &&
                desired.ParamsMatch(cfg) && desired.ModeMatch(cfg)) return;
            string diff = !cfg.Supported ? "sensor page unsupported" :
                cfg.Schema != desired.Schema ?
                    "schema 0x" + cfg.Schema.ToString("X3") + " != desired 0x" + desired.Schema.ToString("X3") :
                    "params/mode differ (mode " + cfg.Mode + ")";
            AutoAction act = autoEngine.OnEvent(AutoEvent.DriftDetected, NowMs(), true);
            AutoLog("drift detected: " + diff + (autoEngine.DriftAutoApply ? " (auto-apply)" : " (notify only)"));
            UpdateAutoCount();
            if (act == AutoAction.NotifyDrift) {
                lblStatus.Text = "配置漂移：" + diff + "。期望 " + desired.Describe() +
                    "；未自动写入（可在 SensorLock 页开启漂移自动重下发，或手动 APPLY 更新期望）。";
                lblStatus.ForeColor = Theme.Warn;
            }
        }

        RestoreOutcome ExecuteRestore(out string detail) {
            detail = "";
            if (desired == null) { detail = "no desired snapshot"; return RestoreOutcome.Refused; }
            if (desired.FaultAdaptive) {
                detail = "W276-W279 adaptive fault schema, refusing to re-apply; upgrade to W293";
                return RestoreOutcome.Refused;
            }
            if (desired.FaultGuardCbz) {
                detail = "W271-W290 adaptive guard/edge fault schema, refusing to re-apply; upgrade to W293";
                return RestoreOutcome.Refused;
            }
            if (desired.FaultDispatcher) {
                detail = "W282-W287 dispatcher fault schema, refusing to re-apply; upgrade to W293";
                return RestoreOutcome.Refused;
            }
            if (desired.FaultMerge) {
                detail = "W273/W274/W276 merge-branch fault schema, refusing auto-restore; upgrade to W293";
                return RestoreOutcome.Refused;
            }
            if (desired.Fault261) {
                detail = "W261 guard r7 hang schema, refusing to re-arm; upgrade to W293";
                return RestoreOutcome.Refused;
            }
            if (desired.FaultOccupied) {
                detail = "W280-W292 sync BUSY occupied-gate fault schema, refusing auto-restore; upgrade to W293";
                return RestoreOutcome.Refused;
            }
            if (desired.FaultIdle) {
                detail = "W285 idle probe fault schema with probe on, refusing to re-apply; APPLY to clear it or upgrade to W293";
                return RestoreOutcome.Refused;
            }
            dev.Dispose();
            if (!dev.Open()) { detail = "device not found"; return RestoreOutcome.NotFound; }
            StatusData st2 = dev.ReadStatus();
            SensorCfg cfg;
            try { cfg = dev.ReadSensorCfg(); }
            catch (InvalidDataException ex) { detail = ex.Message; return RestoreOutcome.Refused; }
            catch (DeviceError ex) {
                detail = ex.Message;
                return ex.Message.IndexOf("未知") >= 0 || ex.Message.IndexOf("禁止写入") >= 0 ?
                    RestoreOutcome.Refused : RestoreOutcome.TransientFailure;
            }
            if (!cfg.Supported) {
                detail = "sensor config page unsupported on connected device";
                return RestoreOutcome.Refused;
            }
            if (cfg.Schema != desired.Schema) {
                detail = "schema 0x" + cfg.Schema.ToString("X3") +
                    " != desired 0x" + desired.Schema.ToString("X3") + ", no write";
                return RestoreOutcome.Refused;
            }
            if (!st2.ProfileOk || st2.Profile != desired.Profile) {
                detail = "profile " + st2.Profile + " != desired " + desired.Profile + ", no write";
                return RestoreOutcome.Refused;
            }
            bool paramsOk = desired.ParamsMatch(cfg);
            bool modeOk = desired.ModeMatch(cfg);
            bool pollingOk = !desired.LockOn || st2.PollingHz == 8000;
            if (paramsOk && modeOk && pollingOk) {
                st = st2; st.Cfg = cfg;
                LoadFromDevice(true);
                detail = "already matches " + desired.Describe();
                return RestoreOutcome.AlreadyMatches;
            }
            if (dev.Receiver && !paramsOk &&
                ((desired.R1 && desired.Schema < 0x232) || (!desired.R1 && desired.Schema < 0x229))) {
                detail = "wireless param write needs newer mouse firmware, connect cable";
                return RestoreOutcome.Refused;
            }
            if (autoEngine.AbortRequested) { detail = "aborted before write"; return RestoreOutcome.AbortedByRemoval; }
            // Same order as APPLY: release SPI, fix polling, write params, arm.
            dev.SensorStop();
            SensorCfg idle = dev.ReadSensorCfg();
            if (!idle.Supported || idle.Mode != 0 || idle.Schema != desired.Schema) {
                detail = "cannot confirm SPI released";
                return RestoreOutcome.TransientFailure;
            }
            if (!pollingOk) dev.WritePolling(desired.Profile, 8000);
            if (!desired.ParamsMatch(idle)) {
                if (desired.R1) dev.WriteR1(desired.R1Payload());
                else dev.WriteSensorCfg(desired.Flags, desired.FpsPacked);
            }
            if (autoEngine.AbortRequested) { detail = "aborted after param write, lock left off"; return RestoreOutcome.AbortedByRemoval; }
            if (desired.LockOn) {
                if (desired.R1) dev.CheckR1Profile(desired.Profile);
                dev.SensorArm();
            }
            SensorCfg after = dev.ReadSensorCfg();
            if (!desired.ParamsMatch(after) || !desired.ModeMatch(after)) {
                detail = "readback mismatch (mode " + after.Mode + ")";
                return RestoreOutcome.TransientFailure;
            }
            StatusData st3 = dev.ReadStatus();
            st = st3; st.Cfg = after;
            LoadFromDevice(true);
            detail = desired.Describe();
            return RestoreOutcome.Success;
        }

        // Called from APPLY after full readback verification.
        void CaptureDesired(SensorCfg cfg) {
            try {
                DesiredConfig d = DesiredConfig.Capture(cfg, st, dev.Receiver);
                if (d == null) {
                    ClearDesired("apply on unsupported/0x234 device");
                    return;
                }
                desired = d;
                Directory.CreateDirectory(AutoDir());
                File.WriteAllText(DesiredPath(), d.Serialize());
                AutoLog("desired captured: " + d.Describe());
            } catch (Exception ex) { AutoLog("desired capture failed: " + ex.Message); }
        }

        void ClearDesired(string why) {
            desired = null;
            try { if (File.Exists(DesiredPath())) File.Delete(DesiredPath()); } catch { }
            AutoLog("desired cleared: " + why);
        }
    }
}
