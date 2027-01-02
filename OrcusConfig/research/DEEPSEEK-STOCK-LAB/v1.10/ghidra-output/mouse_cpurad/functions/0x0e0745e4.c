
void FUN_0e0745e4(int param_1)

{
  int iVar1;
  undefined1 uVar2;
  int iVar3;
  bool bVar4;
  
  iVar1 = DAT_0e074628;
  bVar4 = param_1 != 2;
  iVar3 = DAT_0e074628 + param_1 * 0x12a;
  *(undefined1 *)(iVar3 + 1) = 1;
  uVar2 = 0;
  *(undefined1 *)(iVar3 + 3) = 0;
  *(undefined1 *)(iVar3 + 2) = 0;
  *(undefined1 *)(iVar1 + param_1 * 0x12a) = 0;
  if (bVar4) {
    uVar2 = 0x18;
  }
  else {
    iVar3 = 8;
  }
  if (bVar4) {
    *(undefined1 *)(iVar3 + 4) = uVar2;
  }
  if (!bVar4) {
    *(char *)(iVar1 + 600) = (char)iVar3;
  }
  iVar3 = iVar1 + param_1 * 0x12a;
  *(undefined1 *)(iVar3 + 5) = 0xc;
  *(int *)(iVar3 + 6) = iVar1 + param_1 * 0x12a + 10;
  return;
}

