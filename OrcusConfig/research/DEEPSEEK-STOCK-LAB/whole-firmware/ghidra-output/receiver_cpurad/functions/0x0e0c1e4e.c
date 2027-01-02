
int FUN_0e0c1e4e(int param_1)

{
  int iVar1;
  
  if ((*(code **)(param_1 + 0x14) == (code *)0x0) ||
     (iVar1 = (**(code **)(param_1 + 0x14))(), iVar1 == 0)) {
    iVar1 = 0;
  }
  else {
    if (iVar1 < 0) {
      iVar1 = -iVar1;
    }
    if (0xfe < iVar1) {
      iVar1 = 0xff;
    }
    **(undefined1 **)(param_1 + 0xc) = (char)iVar1;
  }
  *(byte *)(*(int *)(param_1 + 0xc) + 1) = *(byte *)(*(int *)(param_1 + 0xc) + 1) | 1;
  return iVar1;
}

