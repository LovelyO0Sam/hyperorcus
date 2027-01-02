
void FUN_0e0b494c(int param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = DAT_0e0b496c;
  param_1 = param_1 * 0x280;
  *(undefined4 *)(DAT_0e0b496c + param_1) = 0x100;
  iVar2 = param_1 + iVar1;
  *(undefined2 *)(iVar2 + 4) = 0x1919;
  *(int *)(iVar2 + 8) = param_1 + 0xc + iVar1;
  return;
}

