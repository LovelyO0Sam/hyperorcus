
void FUN_0e06c108(void)

{
  undefined1 uVar1;
  int iVar2;
  int iVar3;
  
  iVar2 = DAT_0e06c134;
  iVar3 = (uint)*(byte *)(DAT_0e06c130 + 4) * 0xe9 + DAT_0e06c130;
  *(undefined1 *)(DAT_0e06c134 + 1) = *(undefined1 *)(iVar3 + 7);
  *(undefined1 *)(iVar2 + 2) = *(undefined1 *)(iVar3 + 8);
  *(undefined1 *)(iVar2 + 3) = *(undefined1 *)(iVar3 + 9);
  *(undefined1 *)(iVar2 + 4) = *(undefined1 *)(iVar3 + 10);
  uVar1 = *(undefined1 *)(iVar3 + 0xc);
  *(undefined1 *)(iVar2 + 5) = *(undefined1 *)(iVar3 + 0xb);
  *(undefined1 *)(iVar2 + 6) = uVar1;
  return;
}

