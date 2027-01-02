
void FUN_0e06aa04(void)

{
  byte bVar1;
  byte *pbVar2;
  undefined4 uVar3;
  undefined4 extraout_r1;
  
  FUN_0e06a80c();
  FUN_0e06a6d4();
  pbVar2 = DAT_0e06aa68;
  FUN_0e0852b2(1 << (uint)*DAT_0e06aa68);
  bVar1 = *pbVar2;
  uVar3 = FUN_0e08506c(*DAT_0e06aa70,*(undefined2 *)(*DAT_0e06aa6c + 3));
  FUN_0e07c778(bVar1,DAT_0e06aa74,uVar3);
  FUN_0e07c884(*pbVar2);
  FUN_0e069c48(*(undefined2 *)(*DAT_0e06aa78 + 3),3,0);
  FUN_0e069c48(*(undefined2 *)(*DAT_0e06aa7c + 3),extraout_r1,0);
  *DAT_0e06aa80 = 0;
  *DAT_0e06aa84 = 0;
  return;
}

