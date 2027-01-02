
void FUN_0e0b35a8(void)

{
  int *piVar1;
  undefined1 *puVar2;
  int iVar3;
  ushort uVar4;
  
  thunk_FUN_230033fc();
  thunk_FUN_23001d5c();
  puVar2 = DAT_0e0b35fc;
  piVar1 = DAT_0e0b35f4;
  if (*DAT_0e0b35f4 == 1) {
    uVar4 = *DAT_0e0b35f8 + 1;
    if (0x63f < uVar4) {
      *DAT_0e0b35f8 = 0;
      iVar3 = DAT_0e0b3600;
      *puVar2 = 0;
      *(short *)(iVar3 + 0xe) = *(short *)(iVar3 + 0xe) + 1;
      *piVar1 = 0;
      return;
    }
  }
  else {
    uVar4 = 0;
  }
  *DAT_0e0b35f8 = uVar4;
  return;
}

