
undefined4 FUN_0e0b5e78(void)

{
  int iVar1;
  uint uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  uint uVar5;
  uint uVar6;
  
  FUN_0e0b8420();
  FUN_0e0b83f0();
  FUN_0e0b5fbc(DAT_0e0b5f60,0x10);
  *(uint *)(DAT_0e0b5f64 + 0x490) = *(uint *)(DAT_0e0b5f64 + 0x490) & 0xfffffffe;
  iVar1 = DAT_0e0b5f68;
  *(uint *)(DAT_0e0b5f68 + 0x508) = *(uint *)(DAT_0e0b5f68 + 0x508) & 0xffffffbf;
  *(uint *)(iVar1 + 0x508) = *(uint *)(iVar1 + 0x508) & 0xffffff7f;
  *(uint *)(iVar1 + 0x518) = *(uint *)(iVar1 + 0x518) & 0xffffffbf;
  *(uint *)(iVar1 + 0x518) = *(uint *)(iVar1 + 0x518) & 0xffffff7f;
  *(uint *)(iVar1 + 0x50c) = *(uint *)(iVar1 + 0x50c) & 0xffffffbf;
  *(uint *)(iVar1 + 0x51c) = *(uint *)(iVar1 + 0x51c) & 0xffffffbf;
  *(uint *)(iVar1 + 0x50c) = *(uint *)(iVar1 + 0x50c) & 0xffffff7f;
  *(uint *)(iVar1 + 0x51c) = *(uint *)(iVar1 + 0x51c) & 0xffffff7f;
  *(uint *)(iVar1 + 0x508) = *(uint *)(iVar1 + 0x508) | 0x13f;
  *(uint *)(iVar1 + 0x518) = *(uint *)(iVar1 + 0x518) | 0x13f;
  *(undefined4 *)(iVar1 + 0x50c) = 0x13f;
  *(undefined4 *)(iVar1 + 0x51c) = 0x13f;
  iVar1 = DAT_0e0b5f70;
  uVar2 = *(uint *)(DAT_0e0b5f6c + 0x418);
  uVar5 = *(uint *)(DAT_0e0b5f6c + 0x430);
  uVar6 = *(uint *)(DAT_0e0b5f6c + 0x410);
  *(undefined4 *)(DAT_0e0b5f70 + 0x468) = 0x10;
  *(undefined4 *)(iVar1 + 0x480) = 1;
  *(uint *)(iVar1 + 0x440) = uVar6 & 0xff;
  *(uint *)(iVar1 + 0x444) = uVar2 & 0xffff;
  *(uint *)(iVar1 + 0x448) = uVar5 & 0xffff;
  *(undefined4 *)(iVar1 + 0x450) = 0;
  *(undefined4 *)(iVar1 + 0x480) = 0;
  *(undefined4 *)(iVar1 + 0x14) = 1;
  *(undefined4 *)(iVar1 + 0x14) = 1;
  iVar1 = DAT_0e0b60d0;
  uVar4 = DAT_0e0b60cc;
  *(undefined4 *)(DAT_0e0b60d0 + 0xc) = DAT_0e0b60cc;
  uVar3 = FUN_0e0be7bc(uVar4);
  uVar4 = FUN_0e0be7ce(uVar4);
  FUN_0e0bd3de(iVar1,uVar3,uVar4);
  return 0;
}

