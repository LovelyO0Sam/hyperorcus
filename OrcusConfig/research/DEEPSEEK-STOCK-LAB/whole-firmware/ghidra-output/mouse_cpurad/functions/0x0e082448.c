
uint FUN_0e082448(int param_1,uint param_2)

{
  bool bVar1;
  
  bVar1 = (int)(param_2 << 0x18) < 0;
  if (bVar1) {
    param_2 = param_2 & 0xffffff7f;
  }
  if (bVar1) {
    param_2 = param_2 + 0x10;
  }
  return *(uint *)(param_1 + 0x38) >> (param_2 & 0xff) & 1;
}

