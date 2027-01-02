
undefined4 FUN_0e07a52c(uint *param_1,uint param_2)

{
  undefined4 uVar1;
  
  if ((int)((*param_1 >> (param_2 & 0xff)) << 0x1f) < 0) {
    uVar1 = DAT_0e07a560;
  }
  else {
    do {
    } while (*param_1 != *param_1);
    *param_1 = 1 << (param_2 & 0xff) | *param_1;
    uVar1 = DAT_0e07a55c;
  }
  return uVar1;
}

