
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint FUN_0e06d210(uint param_1)

{
  code *pcVar1;
  
  if (0x13f < param_1) {
                    /* WARNING: Does not return */
    pcVar1 = (code *)software_udf(0xff,0xe06d21e);
    (*pcVar1)();
  }
  return *(uint *)(*(int *)(DAT_0e06d238 + (param_1 >> 5) * 4) + 0xc) >> (param_1 & 0x1f) & 1;
}

