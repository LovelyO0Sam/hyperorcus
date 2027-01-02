
void FUN_0e0b450c(void)

{
  byte bVar1;
  byte *pbVar2;
  int iVar3;
  
  FUN_0e0ba1e0(DAT_0e0b4548);
  FUN_0e0c1ca8(DAT_0e0b4548);
  FUN_0e0c26a6(DAT_0e0b454c);
  pbVar2 = DAT_0e0b4550;
  bVar1 = *DAT_0e0b4550;
  *DAT_0e0b4554 = 0;
  iVar3 = FUN_0e0baa4c(bVar1);
  if (iVar3 != 0) {
    FUN_0e0c1d78(1 << (uint)*pbVar2);
  }
  FUN_0e0b40f8();
  FUN_0e0b3cb0();
  return;
}

