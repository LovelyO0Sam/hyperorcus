
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e07eb54(uint param_1)

{
  code *pcVar1;
  
  if (0x13f < param_1) {
    _Reset = 0;
                    /* WARNING: Does not return */
    pcVar1 = (code *)software_udf(0xff,0xe07eb74);
    (*pcVar1)();
  }
  *(int *)(*(int *)(DAT_0e07eb78 + (param_1 >> 5) * 4) + 4) = 1 << (param_1 & 0x1f);
  return;
}

