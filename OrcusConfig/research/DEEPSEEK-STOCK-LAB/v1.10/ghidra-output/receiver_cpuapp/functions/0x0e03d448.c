
undefined4 FUN_0e03d448(void)

{
  uint uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  
  FUN_0e03d640();
  FUN_0e03d610();
  FUN_0e03d554(DAT_0e03d4f8,0x10);
  *(uint *)(DAT_0e03d4fc + 0x490) = *(uint *)(DAT_0e03d4fc + 0x490) & 0xfffffffe;
  iVar6 = DAT_0e03d500;
  *(uint *)(DAT_0e03d500 + 0x508) = *(uint *)(DAT_0e03d500 + 0x508) & 0xfffffffd;
  *(uint *)(iVar6 + 0x508) = *(uint *)(iVar6 + 0x508) & 0xfffffffb;
  *(uint *)(iVar6 + 0x518) = *(uint *)(iVar6 + 0x518) & 0xfffffffd;
  *(uint *)(iVar6 + 0x518) = *(uint *)(iVar6 + 0x518) & 0xfffffffb;
  *(uint *)(iVar6 + 0x508) = *(uint *)(iVar6 + 0x508) | 1;
  *(uint *)(iVar6 + 0x518) = *(uint *)(iVar6 + 0x518) | 1;
  iVar6 = DAT_0e03d508;
  uVar1 = *(uint *)(DAT_0e03d504 + 0x3cc);
  uVar4 = *(uint *)(DAT_0e03d504 + 0x3e4);
  uVar5 = *(uint *)(DAT_0e03d504 + 0x3c8);
  *(undefined4 *)(DAT_0e03d508 + 0x468) = 0x14;
  *(undefined4 *)(iVar6 + 0x480) = 1;
  *(uint *)(iVar6 + 0x440) = uVar5 & 0xff;
  *(uint *)(iVar6 + 0x444) = uVar1 & 0xffff;
  *(uint *)(iVar6 + 0x448) = uVar4 & 0xffff;
  *(undefined4 *)(iVar6 + 0x450) = 0;
  *(undefined4 *)(iVar6 + 0x480) = 0;
  *(undefined4 *)(iVar6 + 0x14) = 1;
  *(undefined4 *)(iVar6 + 0x14) = 1;
  iVar8 = 0;
  iVar6 = DAT_0e03d608;
  iVar7 = DAT_0e03d60c;
  do {
    *(int *)(iVar7 + 0xc) = iVar6;
    uVar2 = FUN_0e042462(iVar6);
    uVar3 = FUN_0e042474(iVar6);
    iVar8 = iVar8 + 1;
    FUN_0e041410(iVar7,uVar2,uVar3);
    iVar6 = iVar6 + 0x14;
    iVar7 = iVar7 + 0x10;
  } while (iVar8 != 3);
  return 0;
}

