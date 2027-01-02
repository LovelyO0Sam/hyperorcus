
void FUN_0e073f28(int param_1)

{
  sbyte *psVar1;
  uint *puVar2;
  int iVar3;
  
  psVar1 = DAT_0e073f88;
  FUN_0e073e84();
  if (param_1 == 0) {
    FUN_0e07c4f8(*psVar1,DAT_0e073f90,DAT_0e073f9c);
    iVar3 = 2;
  }
  else {
    FUN_0e07c4f8(*psVar1,DAT_0e073f90,DAT_0e073f8c);
    iVar3 = 4;
  }
  puVar2 = DAT_0e073f94;
  *DAT_0e073f94 = *DAT_0e073f94 | 1 << iVar3;
  FUN_0e07c44c(*psVar1,DAT_0e073f98);
  *puVar2 = *puVar2 | 0x10000;
  FUN_0e085222(1 << *psVar1);
  return;
}

