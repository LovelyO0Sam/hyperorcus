
undefined4 FUN_0e0ba2b4(uint *param_1,uint param_2)

{
  undefined4 uVar1;
  
  if (param_2 == 0xff) {
    return DAT_0e0ba2c0;
  }
  if ((int)((*param_1 >> (param_2 & 0xff)) << 0x1f) < 0) {
    uVar1 = DAT_0e0b9398;
  }
  else {
    do {
    } while (*param_1 != *param_1);
    *param_1 = 1 << (param_2 & 0xff) | *param_1;
    uVar1 = DAT_0e0b9394;
  }
  return uVar1;
}

