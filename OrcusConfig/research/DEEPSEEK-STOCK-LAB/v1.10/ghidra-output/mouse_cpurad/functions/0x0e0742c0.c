
void FUN_0e0742c0(void)

{
  byte bVar1;
  byte *pbVar2;
  int iVar3;
  
  FUN_0e07c018(DAT_0e0742fc);
  FUN_0e0851e2(DAT_0e0742fc);
  FUN_0e085db4(DAT_0e074300);
  pbVar2 = DAT_0e074304;
  bVar1 = *DAT_0e074304;
  *DAT_0e074308 = 0;
  iVar3 = FUN_0e07c8b8(bVar1);
  if (iVar3 != 0) {
    FUN_0e0852b2(1 << (uint)*pbVar2);
  }
  FUN_0e073eac();
  FUN_0e073a64();
  return;
}

