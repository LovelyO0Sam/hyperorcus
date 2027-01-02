
undefined4 FUN_0e075ff4(void)

{
  uint uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  
  FUN_0e0790a0();
  FUN_0e079020();
  FUN_0e0764b8(DAT_0e0760dc,0x10);
  *(uint *)(DAT_0e0760e0 + 0x490) = *(uint *)(DAT_0e0760e0 + 0x490) & 0xfffffffe;
  iVar6 = DAT_0e0760e4;
  *(uint *)(DAT_0e0760e4 + 0x508) = *(uint *)(DAT_0e0760e4 + 0x508) & 0xffffffbf;
  *(uint *)(iVar6 + 0x508) = *(uint *)(iVar6 + 0x508) & 0xffffff7f;
  *(uint *)(iVar6 + 0x518) = *(uint *)(iVar6 + 0x518) & 0xffffffbf;
  *(uint *)(iVar6 + 0x518) = *(uint *)(iVar6 + 0x518) & 0xffffff7f;
  *(uint *)(iVar6 + 0x50c) = *(uint *)(iVar6 + 0x50c) & 0xffffffbf;
  *(uint *)(iVar6 + 0x51c) = *(uint *)(iVar6 + 0x51c) & 0xffffffbf;
  *(uint *)(iVar6 + 0x50c) = *(uint *)(iVar6 + 0x50c) & 0xffffff7f;
  *(uint *)(iVar6 + 0x51c) = *(uint *)(iVar6 + 0x51c) & 0xffffff7f;
  *(uint *)(iVar6 + 0x508) = *(uint *)(iVar6 + 0x508) | 0x13f;
  *(uint *)(iVar6 + 0x518) = *(uint *)(iVar6 + 0x518) | 0x13f;
  *(undefined4 *)(iVar6 + 0x50c) = 0x13f;
  *(undefined4 *)(iVar6 + 0x51c) = 0x13f;
  iVar6 = DAT_0e0760ec;
  uVar1 = *(uint *)(DAT_0e0760e8 + 0x418);
  uVar4 = *(uint *)(DAT_0e0760e8 + 0x430);
  uVar5 = *(uint *)(DAT_0e0760e8 + 0x410);
  *(undefined4 *)(DAT_0e0760ec + 0x468) = 0x10;
  *(undefined4 *)(iVar6 + 0x480) = 1;
  *(uint *)(iVar6 + 0x440) = uVar5 & 0xff;
  *(uint *)(iVar6 + 0x444) = uVar1 & 0xffff;
  *(uint *)(iVar6 + 0x448) = uVar4 & 0xffff;
  *(undefined4 *)(iVar6 + 0x450) = 0;
  *(undefined4 *)(iVar6 + 0x480) = 0;
  *(undefined4 *)(iVar6 + 0x14) = 1;
  *(undefined4 *)(iVar6 + 0x14) = 1;
  iVar8 = 0;
  iVar6 = DAT_0e076600;
  iVar7 = DAT_0e076604;
  do {
    *(int *)(iVar7 + 0xc) = iVar6;
    uVar2 = FUN_0e08157e(iVar6);
    uVar3 = FUN_0e081590(iVar6);
    iVar8 = iVar8 + 1;
    FUN_0e08098a(iVar7,uVar2,uVar3);
    iVar6 = iVar6 + 0x14;
    iVar7 = iVar7 + 0x10;
  } while (iVar8 != 4);
  return 0;
}

