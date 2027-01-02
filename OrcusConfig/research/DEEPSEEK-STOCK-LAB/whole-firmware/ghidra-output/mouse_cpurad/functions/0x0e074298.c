
void FUN_0e074298(void)

{
  byte bVar1;
  byte *pbVar2;
  int iVar3;
  
  FUN_0e07bfe0(DAT_0e0742d4);
  FUN_0e085176(DAT_0e0742d4);
  FUN_0e085d48(DAT_0e0742d8);
  pbVar2 = DAT_0e0742dc;
  bVar1 = *DAT_0e0742dc;
  *DAT_0e0742e0 = 0;
  iVar3 = FUN_0e07c880(bVar1);
  if (iVar3 != 0) {
    FUN_0e085246(1 << (uint)*pbVar2);
  }
  FUN_0e073e84();
  FUN_0e073a3c();
  return;
}

