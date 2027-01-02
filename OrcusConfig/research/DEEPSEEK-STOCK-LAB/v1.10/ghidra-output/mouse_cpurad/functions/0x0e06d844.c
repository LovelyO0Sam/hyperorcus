
undefined4 FUN_0e06d844(void)

{
  uint uVar1;
  int *piVar2;
  uint uVar3;
  undefined4 extraout_r1;
  undefined4 uVar4;
  int iVar5;
  bool bVar6;
  undefined8 uVar7;
  
  piVar2 = DAT_0e06d980;
  uVar1 = DAT_0e06d978;
  *DAT_0e06d97c = DAT_0e06d978;
  uVar3 = uVar1 + 0x14;
  *DAT_0e06d984 = uVar3;
  if (*(char *)((int)piVar2 + 2) == -0x72) {
    if (((uVar1 & DAT_0e06d988) != 0x2f000000) && ((DAT_0e06d98c & uVar1) != DAT_0e06d990)) {
      return 0;
    }
    if ((DAT_0e06d988 & uVar3) == 0x2f000000) goto LAB_0e06d89a;
    bVar6 = (DAT_0e06d98c & uVar3) == DAT_0e06d990;
  }
  else {
    if ((uVar1 & DAT_0e06d994) != 0x2fc00000) {
      return 0;
    }
    bVar6 = (DAT_0e06d994 & uVar3) == 0x2fc00000;
  }
  if (!bVar6) {
    return 0;
  }
LAB_0e06d89a:
  FUN_0e06d790(6,0,0,5);
  FUN_0e08047e(3);
  FUN_0e06d790(3,1,1,5);
  FUN_0e080496(5);
  FUN_0e06d790(5,1);
  FUN_0e0804ae(3,1);
  FUN_0e0804ae(5,1);
  FUN_0e06d790(7,1,1,0);
  FUN_0e08047e(7);
  iVar5 = *piVar2;
  *(undefined4 *)(iVar5 + 0x610) = 0xffffffff;
  *(undefined4 *)(iVar5 + 0x554) = 6;
  *(undefined4 *)(iVar5 + 0x5c0) = 0xff;
  *(undefined4 *)(iVar5 + 0x608) = 6;
  *(undefined4 *)(iVar5 + 0x604) = 5;
  *(undefined4 *)(iVar5 + 0x600) = 3;
  if (iVar5 == DAT_0e06d998) {
    uVar4 = 0x28;
  }
  else if (iVar5 == DAT_0e06d998 + 0x1000) {
    uVar4 = 0x28;
  }
  else {
    uVar4 = 2;
  }
  *(undefined4 *)(iVar5 + 0x52c) = uVar4;
  *(undefined4 *)(iVar5 + 0x5ac) = 1;
  *(undefined4 *)(iVar5 + 0x5b0) = 2;
  *(undefined4 *)(iVar5 + 0x304) = 4;
  uVar4 = DAT_0e06d99c;
  *(undefined4 *)(iVar5 + 0x500) = 7;
  uVar7 = FUN_0e0804d4(uVar4);
  if ((int)uVar7 == 0) {
    FUN_0e075850(0x1a5,(int)((ulonglong)uVar7 >> 0x20),0);
    FUN_0e0804da(DAT_0e06d99c,1);
  }
  FUN_0e07580c(0x1a5);
  FUN_0e0804da(DAT_0e06d9a0,1);
  FUN_0e0804da(DAT_0e06d9a4);
  return extraout_r1;
}

