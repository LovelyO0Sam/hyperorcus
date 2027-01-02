
undefined4 FUN_0e072a48(int param_1)

{
  undefined1 *puVar1;
  int iVar2;
  
  *DAT_0e072a74 = 0;
  *DAT_0e072a78 = 0;
  puVar1 = DAT_0e072a80;
  if (param_1 == 4) {
    *DAT_0e072a7c = 4;
    iVar2 = DAT_0e072a84;
    *(int *)(puVar1 + 4) = DAT_0e072a84;
    if (*(code **)(iVar2 + 0x4b) != (code *)0x0) {
      (**(code **)(iVar2 + 0x4b))(DAT_0e072a88);
      *puVar1 = 4;
    }
  }
  return 1;
}

