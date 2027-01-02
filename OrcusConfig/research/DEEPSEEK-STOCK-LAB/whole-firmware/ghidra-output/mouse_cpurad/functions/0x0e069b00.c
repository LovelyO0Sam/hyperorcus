
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint FUN_0e069b00(uint param_1,uint param_2)

{
  code *pcVar1;
  
  if (9 < param_1) {
                    /* WARNING: Does not return */
    pcVar1 = (code *)software_udf(0xff,0xe069b08);
    (*pcVar1)();
  }
  return *(uint *)(*(int *)(DAT_0e069b1c + param_1 * 4) + 0xc) >> (param_2 & 0xff) & 1;
}

