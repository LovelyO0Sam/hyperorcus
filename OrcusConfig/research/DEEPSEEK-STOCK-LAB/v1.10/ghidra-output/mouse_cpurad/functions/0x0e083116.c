
int FUN_0e083116(int param_1,uint param_2)

{
  int iVar1;
  
  if ((int)(param_2 << 0x18) < 0) {
    iVar1 = (param_2 & 0x7f) + 0x48;
  }
  else {
    iVar1 = (param_2 & 0x7f) + 0x58;
  }
  return *(int *)(param_1 + 0x10) + iVar1 * 0x20;
}

