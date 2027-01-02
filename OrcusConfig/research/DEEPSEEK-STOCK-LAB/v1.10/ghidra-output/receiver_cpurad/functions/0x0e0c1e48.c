
int FUN_0e0c1e48(void)

{
  int iVar1;
  int iVar2;
  
  iVar1 = FUN_0e0c1e38();
  if ((*(code **)(iVar1 + 0x14) == (code *)0x0) ||
     (iVar2 = (**(code **)(iVar1 + 0x14))(), iVar2 == 0)) {
    iVar2 = 0;
  }
  else {
    if (iVar2 < 0) {
      iVar2 = -iVar2;
    }
    if (0xfe < iVar2) {
      iVar2 = 0xff;
    }
    **(undefined1 **)(iVar1 + 0xc) = (char)iVar2;
  }
  *(byte *)(*(int *)(iVar1 + 0xc) + 1) = *(byte *)(*(int *)(iVar1 + 0xc) + 1) | 1;
  return iVar2;
}

