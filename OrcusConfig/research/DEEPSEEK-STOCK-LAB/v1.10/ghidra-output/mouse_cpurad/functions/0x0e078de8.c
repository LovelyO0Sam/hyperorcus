
void FUN_0e078de8(void)

{
  int *piVar1;
  int iVar2;
  
  piVar1 = DAT_0e078e08;
  iVar2 = *DAT_0e078e08;
  *DAT_0e078e08 = iVar2 + 1;
  if (iVar2 == 0) {
    FUN_0e078c04();
    return;
  }
  piVar1[9] = -0x10;
  return;
}

