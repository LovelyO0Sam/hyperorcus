
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e07ef94(uint param_1)

{
  code *pcVar1;
  
  if (0x13f < param_1) {
    _NMI = 0;
                    /* WARNING: Does not return */
    pcVar1 = (code *)software_udf(0xff,0xe07efb4);
    (*pcVar1)();
  }
  *(int *)(*(int *)(DAT_0e07efb8 + (param_1 >> 5) * 4) + 8) = 1 << (param_1 & 0x1f);
  return;
}

