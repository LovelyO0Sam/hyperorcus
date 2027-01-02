
void FUN_0e06abe8(undefined4 param_1,uint param_2)

{
  ushort uVar1;
  byte bVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  int iVar7;
  uint local_14;
  
  local_14 = param_2;
  FUN_0e0859ba(DAT_0e06aca8);
  FUN_0e0859ba(DAT_0e06acac);
  FUN_0e0859ba(DAT_0e06acb0);
  FUN_0e0859ba(DAT_0e06acb4);
  FUN_0e0859ba(DAT_0e06acb8);
  FUN_0e0859ba(DAT_0e06acbc);
  FUN_0e0859ba(DAT_0e06acc0);
  FUN_0e0859ba(DAT_0e06acc4);
  iVar4 = DAT_0e06acc8;
  iVar7 = 2;
  do {
    iVar3 = iVar7 * 0xc;
    iVar7 = iVar7 + 1;
    iVar5 = iVar4 + iVar3;
    *(undefined1 *)(iVar5 + 1) = 0;
    *(undefined1 *)(iVar4 + iVar3) = 1;
    *(undefined1 *)(iVar5 + 10) = 0;
    *(undefined1 *)(iVar5 + 0xb) = 0;
  } while (iVar7 != 8);
  FUN_0e080306(DAT_0e06accc,0);
  bVar2 = FUN_0e0802e6(DAT_0e06acd0);
  if ((bVar2 != 1) && ((bVar2 & 0xfd) == 0)) {
    FUN_0e06aa04();
  }
  iVar4 = DAT_0e06acd4;
  uVar1 = *(ushort *)(DAT_0e06acd4 + 0x42);
  local_14 = (uint)uVar1;
  iVar7 = FUN_0e069ae0(&local_14);
  if ((*(uint *)(iVar7 + 0xc) >> (local_14 & 0xff) & 1) == 0) {
    uVar6 = 2;
  }
  else {
    uVar6 = 3;
  }
  FUN_0e069c48((uint)uVar1,0,uVar6);
  uVar1 = *(ushort *)(iVar4 + 0x49);
  local_14 = (uint)uVar1;
  iVar4 = FUN_0e069ae0(&local_14);
  if ((*(uint *)(iVar4 + 0xc) >> (local_14 & 0xff) & 1) == 0) {
    uVar6 = 2;
  }
  else {
    uVar6 = 3;
  }
  FUN_0e069c48((uint)uVar1,0,uVar6);
  return;
}

