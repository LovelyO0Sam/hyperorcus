
undefined4 FUN_0e072a20(int param_1)

{
  undefined1 *puVar1;
  int iVar2;
  
  *DAT_0e072a4c = 0;
  *DAT_0e072a50 = 0;
  puVar1 = DAT_0e072a58;
  if (param_1 == 4) {
    *DAT_0e072a54 = 4;
    iVar2 = DAT_0e072a5c;
    *(int *)(puVar1 + 4) = DAT_0e072a5c;
    if (*(code **)(iVar2 + 0x4b) != (code *)0x0) {
      (**(code **)(iVar2 + 0x4b))(DAT_0e072a60);
      *puVar1 = 4;
    }
  }
  return 1;
}

