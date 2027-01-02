
undefined4 FUN_0e06d820(void)

{
  uint uVar1;
  int *piVar2;
  uint uVar3;
  undefined4 extraout_r1;
  undefined4 uVar4;
  int iVar5;
  bool bVar6;
  undefined8 uVar7;
  
  piVar2 = DAT_0e06d95c;
  uVar1 = DAT_0e06d954;
  *DAT_0e06d958 = DAT_0e06d954;
  uVar3 = uVar1 + 0x14;
  *DAT_0e06d960 = uVar3;
  if (*(char *)((int)piVar2 + 2) == -0x72) {
    if (((uVar1 & DAT_0e06d964) != 0x2f000000) && ((DAT_0e06d968 & uVar1) != DAT_0e06d96c)) {
      return 0;
    }
    if ((DAT_0e06d964 & uVar3) == 0x2f000000) goto LAB_0e06d876;
    bVar6 = (DAT_0e06d968 & uVar3) == DAT_0e06d96c;
  }
  else {
    if ((uVar1 & DAT_0e06d970) != 0x2fc00000) {
      return 0;
    }
    bVar6 = (DAT_0e06d970 & uVar3) == 0x2fc00000;
  }
  if (!bVar6) {
    return 0;
  }
LAB_0e06d876:
  FUN_0e06d76c(6,0,0,5);
  FUN_0e080412(3);
  FUN_0e06d76c(3,1,1,5);
  FUN_0e08042a(5);
  FUN_0e06d76c(5,1);
  FUN_0e080442(3,1);
  FUN_0e080442(5,1);
  FUN_0e06d76c(7,1,1,0);
  FUN_0e080412(7);
  iVar5 = *piVar2;
  *(undefined4 *)(iVar5 + 0x610) = 0xffffffff;
  *(undefined4 *)(iVar5 + 0x554) = 6;
  *(undefined4 *)(iVar5 + 0x5c0) = 0xff;
  *(undefined4 *)(iVar5 + 0x608) = 6;
  *(undefined4 *)(iVar5 + 0x604) = 5;
  *(undefined4 *)(iVar5 + 0x600) = 3;
  if (iVar5 == DAT_0e06d974) {
    uVar4 = 0x28;
  }
  else if (iVar5 == DAT_0e06d974 + 0x1000) {
    uVar4 = 0x28;
  }
  else {
    uVar4 = 2;
  }
  *(undefined4 *)(iVar5 + 0x52c) = uVar4;
  *(undefined4 *)(iVar5 + 0x5ac) = 1;
  *(undefined4 *)(iVar5 + 0x5b0) = 2;
  *(undefined4 *)(iVar5 + 0x304) = 4;
  uVar4 = DAT_0e06d978;
  *(undefined4 *)(iVar5 + 0x500) = 7;
  uVar7 = FUN_0e080468(uVar4);
  if ((int)uVar7 == 0) {
    FUN_0e075828(0x1a5,(int)((ulonglong)uVar7 >> 0x20),0);
    FUN_0e08046e(DAT_0e06d978,1);
  }
  FUN_0e0757e4(0x1a5);
  FUN_0e08046e(DAT_0e06d97c,1);
  FUN_0e08046e(DAT_0e06d980);
  return extraout_r1;
}

