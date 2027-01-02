
int FUN_0e08541e(void)

{
  int iVar1;
  int iVar2;
  undefined1 *puVar3;
  
  iVar1 = FUN_0e08540e();
  if (*(code **)(iVar1 + 0x14) == (code *)0x0) {
    *(byte *)(*(int *)(iVar1 + 0xc) + 1) = *(byte *)(*(int *)(iVar1 + 0xc) + 1) | 1;
  }
  else {
    iVar2 = (**(code **)(iVar1 + 0x14))();
    puVar3 = *(undefined1 **)(iVar1 + 0xc);
    if (iVar2 != 0) {
      if (iVar2 < 0) {
        iVar2 = -iVar2;
      }
      if (0xfe < iVar2) {
        iVar2 = 0xff;
      }
      *puVar3 = (char)iVar2;
      *(byte *)(*(int *)(iVar1 + 0xc) + 1) = *(byte *)(*(int *)(iVar1 + 0xc) + 1) | 1;
      return iVar2;
    }
    puVar3[1] = puVar3[1] | 1;
  }
  FUN_0e08126a(iVar1);
  return 0;
}

