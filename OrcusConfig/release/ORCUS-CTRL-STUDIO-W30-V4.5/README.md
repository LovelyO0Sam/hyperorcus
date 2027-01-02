# ORCUS Control Studio W30 / R24 V4.5

Run OrcusCtrlStudioW30.exe. Only for W30 mouse (37B0:0042) and matched R24 Crystal receiver (37B0:0036). The program does not flash, pair, install drivers or automatically poll HID.

1. Choose USB or Crystal, then Read Device. W30 API version must match.
2. Native page: change one factory field, confirm and read back. Factory setters persist automatically. Experimental session must be inactive; 500 Hz is wired only.
3. Experiment page: choose a mode and enable only at 8000 Hz. For RF, manually confirm the R24 receiver has been installed; firmware reports only the original base version, so R24 cannot be independently identified by the panel. RF target is 40–96 us (PLL mode), lead 0–5 us. Wireless Track uses the fixed default target.
4. After each experiment request click Read Device manually to verify the worker has acted. Request acceptance is not proof of successful phase lock.
5. Stop experiment and re-read before changing factory settings or returning to regular use. See W30-R24-RECOVERY.zip for rollback.

The phase value is a normalized ADDRESS-derived estimate, not end-to-end latency. No pure hardware SOF or optical exposure-lock claim. Unsupported legacy ZERO controls are not shown. 77 mock protocol/guard checks plus UI gating and three offline previews passed. No hardware write or real-device test was performed in development.

Non-commercial derivative: Qiye-Theideamaker / ViperV4Pro-OpenConfig. See repository LICENSE.


V4.1 fixes the WinForms ObjectDisposedException on outside-click dropdown dismissal. Dropdowns are retained through their modal close sequence and disposed with their owner. 36 popup cycles including 12 actual modal filter outside-click closures passed. Production binary offline popup smoke also passed.


Phase freshness: Pending means one provisional feedback sample; Confirmed requires two coherent samples; Lost means invalid/outdated. The R24 receiver is identical to the prior candidate.

W30 treats observed radio-state loss as immediate invalidation and reacquires only with coherent feedback; no new radio or cross-core peripheral writes.

W30 adds DMA completion deadline checks and raw-sum health evidence. Valid late samples are entered once then experiment recovery is requested. No optical frame-counter claim. Receiver R24 unchanged.
