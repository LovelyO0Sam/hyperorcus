
void FUN_0e06d1d8(uint param_1)

{
  code *pcVar1;
  int iVar2;
  
  if (0x13f < param_1) {
                    /* WARNING: Does not return */
    pcVar1 = (code *)software_udf(0xff,0xe06d206);
    (*pcVar1)();
  }
  iVar2 = *(int *)(DAT_0e06d208 + (param_1 >> 5) * 4) + (param_1 & 0x1f) * 4;
  *(uint *)(iVar2 + 0x80) = DAT_0e06d20c & *(uint *)(iVar2 + 0x80);
  return;
}

