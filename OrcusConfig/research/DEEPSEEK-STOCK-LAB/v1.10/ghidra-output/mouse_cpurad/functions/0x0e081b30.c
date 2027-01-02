
uint FUN_0e081b30(uint param_1,uint param_2)

{
  if ((int)(param_2 << 0x18) < 0) {
    param_2 = (param_2 & 0xffffff7f) + 0x10;
  }
  return param_1 >> (param_2 & 0xff) & 1;
}

