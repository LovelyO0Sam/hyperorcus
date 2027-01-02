
bool FUN_0e0811ee(int param_1)

{
  int iVar1;
  
  if ((*(int *)(param_1 + 0x24) == 0) ||
     (iVar1 = *(int *)(*(int *)(param_1 + 0x24) + 0x10), iVar1 == 0)) {
    return true;
  }
  return *(char *)(*(int *)(iVar1 + 0x24) + 4) == '\0';
}

