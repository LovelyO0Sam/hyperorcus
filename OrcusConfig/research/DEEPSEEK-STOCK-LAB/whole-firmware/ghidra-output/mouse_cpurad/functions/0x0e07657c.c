
int FUN_0e07657c(int param_1)

{
  int iVar1;
  int iVar2;
  
  iVar2 = 0;
  iVar1 = DAT_0e0765a0;
  do {
    if (param_1 == **(int **)(iVar1 + 0xc)) {
      return DAT_0e0765a0 + iVar2 * 0x10;
    }
    iVar2 = iVar2 + 1;
    iVar1 = iVar1 + 0x10;
  } while (iVar2 != 4);
  return 0;
}

