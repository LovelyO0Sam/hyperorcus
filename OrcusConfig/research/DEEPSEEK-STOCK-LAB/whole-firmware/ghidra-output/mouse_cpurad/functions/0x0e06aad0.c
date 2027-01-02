
undefined4 FUN_0e06aad0(void)

{
  sbyte sVar1;
  undefined4 *puVar2;
  sbyte *psVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 extraout_r1;
  undefined4 in_r3;
  
  FUN_0e069c48(*(undefined2 *)(*DAT_0e06ab0c + 3),3,0,*DAT_0e06ab0c,in_r3);
  FUN_0e069c48(*(undefined2 *)(*DAT_0e06ab10 + 3),extraout_r1,0);
  FUN_0e069c78(*(undefined2 *)(*DAT_0e06ab14 + 3));
  FUN_0e0802ec();
  FUN_0e06a688();
  FUN_0e075800(0x1b2);
  uVar5 = DAT_0e06a7f4;
  *(undefined4 *)(DAT_0e06a7f0 + 0x1b4) = 0x40000;
  iVar4 = FUN_0e0802e6(uVar5);
  if (iVar4 == 0) {
    FUN_0e075828(0x1b2,2,0);
    FUN_0e080306(DAT_0e06a7f4,1);
  }
  FUN_0e0757e4(0x1b2);
  puVar2 = DAT_0e06a7f8;
  DAT_0e06a7f8[0x142] = 3;
  puVar2[0x80] = 4;
  puVar2[0xc1] = 0x20000;
  puVar2[0x144] = 4;
  puVar2[0x152] = 800;
  puVar2[0x151] = 0x14;
  psVar3 = DAT_0e06a7fc;
  puVar2[0x150] = 0;
  puVar2[0x153] = 0;
  puVar2[3] = 1;
  puVar2[1] = 1;
  FUN_0e07c418(psVar3);
  sVar1 = *psVar3;
  uVar5 = FUN_0e085000(*DAT_0e06a804,*(undefined2 *)(*DAT_0e06a800 + 3));
  FUN_0e07c4f8(sVar1,DAT_0e06a808,uVar5);
  FUN_0e085222(1 << *psVar3);
  *puVar2 = 1;
  return 1;
}

