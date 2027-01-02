
void FUN_0e078dc0(void)

{
  int *piVar1;
  int iVar2;
  
  piVar1 = DAT_0e078de0;
  iVar2 = *DAT_0e078de0;
  *DAT_0e078de0 = iVar2 + 1;
  if (iVar2 == 0) {
    FUN_0e078bdc();
    return;
  }
  piVar1[9] = -0x10;
  return;
}

