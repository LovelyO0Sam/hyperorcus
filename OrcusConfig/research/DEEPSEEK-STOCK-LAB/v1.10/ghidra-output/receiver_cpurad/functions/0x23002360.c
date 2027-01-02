
void FUN_23002360(void)

{
  if (*(byte *)(DAT_230024ac + 0x189) - 1 < 8) {
                    /* WARNING: Could not recover jumptable at 0x2300236e. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (*(code *)(&switchD_2300236e::switchdataD_23002372 +
              (uint)*(byte *)(*(byte *)(DAT_230024ac + 0x189) + 0x23002371) * 2))();
    return;
  }
  return;
}

