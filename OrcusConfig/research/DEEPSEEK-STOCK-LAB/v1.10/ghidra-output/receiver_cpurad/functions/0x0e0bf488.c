
void FUN_0e0bf488(uint *param_1,uint param_2)

{
  bool bVar1;
  
  bVar1 = (param_2 & 0x80) != 0;
  if (bVar1) {
    param_2 = param_2 & 0xffffff7f;
  }
  if (bVar1) {
    param_2 = param_2 + 0x10;
  }
  *param_1 = *param_1 & ~(1 << (param_2 & 0xff));
  return;
}

