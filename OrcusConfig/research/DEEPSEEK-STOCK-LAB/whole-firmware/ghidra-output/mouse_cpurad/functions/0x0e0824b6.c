
undefined4 FUN_0e0824b6(int param_1,int param_2)

{
  undefined4 *puVar1;
  int iVar2;
  
  iVar2 = *(int *)(*(int *)(param_1 + 0x10) + 4);
  puVar1 = (undefined4 *)(iVar2 + 0x14);
  if (param_2 == 1) {
    puVar1 = (undefined4 *)(iVar2 + 0x18);
  }
  return *puVar1;
}

