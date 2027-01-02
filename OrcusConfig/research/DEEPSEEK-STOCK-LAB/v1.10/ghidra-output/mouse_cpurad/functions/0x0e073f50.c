
void FUN_0e073f50(int param_1)

{
  sbyte *psVar1;
  uint *puVar2;
  int iVar3;
  
  psVar1 = DAT_0e073fb0;
  FUN_0e073eac();
  if (param_1 == 0) {
    FUN_0e07c530(*psVar1,DAT_0e073fb8,DAT_0e073fc4);
    iVar3 = 2;
  }
  else {
    FUN_0e07c530(*psVar1,DAT_0e073fb8,DAT_0e073fb4);
    iVar3 = 4;
  }
  puVar2 = DAT_0e073fbc;
  *DAT_0e073fbc = *DAT_0e073fbc | 1 << iVar3;
  FUN_0e07c484(*psVar1,DAT_0e073fc0);
  *puVar2 = *puVar2 | 0x10000;
  FUN_0e08528e(1 << *psVar1);
  return;
}

