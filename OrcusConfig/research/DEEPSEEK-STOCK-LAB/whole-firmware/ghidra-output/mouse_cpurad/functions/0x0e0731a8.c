
int * FUN_0e0731a8(int param_1)

{
  int iVar1;
  
  if (param_1 == *DAT_0e0731d4) {
    iVar1 = 0;
  }
  else if (param_1 == DAT_0e0731d4[0x17]) {
    iVar1 = 1;
  }
  else {
    if (param_1 != DAT_0e0731d4[0x2e]) {
      return (int *)0x0;
    }
    iVar1 = 2;
  }
  return DAT_0e0731d4 + iVar1 * 0x17;
}

