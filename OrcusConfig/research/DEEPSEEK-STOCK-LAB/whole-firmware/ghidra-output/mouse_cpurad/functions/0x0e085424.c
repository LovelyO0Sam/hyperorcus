
int FUN_0e085424(int param_1)

{
  int iVar1;
  undefined1 *puVar2;
  
  if (*(code **)(param_1 + 0x14) == (code *)0x0) {
    *(byte *)(*(int *)(param_1 + 0xc) + 1) = *(byte *)(*(int *)(param_1 + 0xc) + 1) | 1;
  }
  else {
    iVar1 = (**(code **)(param_1 + 0x14))();
    puVar2 = *(undefined1 **)(param_1 + 0xc);
    if (iVar1 != 0) {
      if (iVar1 < 0) {
        iVar1 = -iVar1;
      }
      if (0xfe < iVar1) {
        iVar1 = 0xff;
      }
      *puVar2 = (char)iVar1;
      *(byte *)(*(int *)(param_1 + 0xc) + 1) = *(byte *)(*(int *)(param_1 + 0xc) + 1) | 1;
      return iVar1;
    }
    puVar2[1] = puVar2[1] | 1;
  }
  FUN_0e08126a(param_1);
  return 0;
}

