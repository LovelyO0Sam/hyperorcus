
undefined4 FUN_0e0c5bbc(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  byte bVar4;
  
  iVar1 = DAT_0e0c5bf4;
  iVar3 = param_1 * 0x280 + DAT_0e0c5bf4;
  if (*(char *)(iVar3 + 1) == '\0') {
    bVar4 = *(char *)(iVar3 + 3) + 1;
    if (*(byte *)(iVar3 + 4) <= bVar4) {
      bVar4 = 0;
    }
    *(byte *)(iVar3 + 3) = bVar4;
    if (*(byte *)(iVar3 + 2) == bVar4) {
      *(undefined1 *)(iVar3 + 1) = 1;
    }
    *(undefined1 *)(iVar1 + param_1 * 0x280) = 0;
    uVar2 = 1;
  }
  else {
    uVar2 = 0;
  }
  return uVar2;
}

