
void FUN_0e0b419c(int param_1)

{
  sbyte *psVar1;
  uint *puVar2;
  int iVar3;
  
  psVar1 = DAT_0e0b41fc;
  FUN_0e0b40f8();
  if (param_1 == 0) {
    FUN_0e0ba6f8(*psVar1,DAT_0e0b4204,DAT_0e0b4210);
    iVar3 = 2;
  }
  else {
    FUN_0e0ba6f8(*psVar1,DAT_0e0b4204,DAT_0e0b4200);
    iVar3 = 4;
  }
  puVar2 = DAT_0e0b4208;
  *DAT_0e0b4208 = *DAT_0e0b4208 | 1 << iVar3;
  FUN_0e0ba64c(*psVar1,DAT_0e0b420c);
  *puVar2 = *puVar2 | 0x10000;
  FUN_0e0c1d54(1 << *psVar1);
  return;
}

