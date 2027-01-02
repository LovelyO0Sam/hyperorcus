
undefined4 FUN_0e042730(int param_1,undefined1 *param_2)

{
  int iVar1;
  
  iVar1 = **(int **)(param_1 + 4);
  if (*(int *)(iVar1 + 0x14c) == 0) {
    return 0xffffffff;
  }
  *param_2 = *(undefined1 *)(*(int **)(param_1 + 4))[0xb];
  *(undefined4 *)(iVar1 + 0x14c) = 0;
  *(undefined4 *)(iVar1 + 0x28) = 1;
  return 0;
}

