
void FUN_0e06e864(undefined4 param_1,uint param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  undefined4 uVar5;
  undefined4 extraout_r1_01;
  uint local_14;
  
  uVar1 = DAT_0e06e998;
  if (*(int *)(DAT_0e06e994 + 0x400) == 1) {
    *(undefined4 *)(DAT_0e06e994 + 0x600) = DAT_0e06e998;
  }
  local_14 = param_2;
  FUN_0e06ed58();
  FUN_0e0803ce();
  FUN_0e06c618();
  FUN_0e06e634();
  FUN_0e073950();
  FUN_0e0804f6();
  FUN_0e06ad60();
  FUN_0e06acf8();
  FUN_0e06dda0();
  FUN_0e06d510();
  FUN_0e06d844();
  FUN_0e079b84(&local_14,extraout_r1,*(undefined4 *)(DAT_0e06e99c + 0x4a0),
               *(undefined4 *)(DAT_0e06e99c + 0x4a4));
  FUN_0e079c04();
  if ((int)(local_14 << 0x1e) < 0) {
    *DAT_0e06e9a0 = 0;
  }
  if ((local_14 & 0x80) == 0) {
    if (*(int *)(DAT_0e06e9a4 + 0xff0) == DAT_0e06e9a8) {
      *(undefined4 *)(DAT_0e06e9a4 + 0xff0) = 0;
      goto LAB_0e06e8c8;
    }
    iVar3 = FUN_0e0729d8();
    if (iVar3 == 0) goto LAB_0e06e8fa;
  }
  else {
LAB_0e06e8c8:
    iVar3 = FUN_0e0729d8();
    if (iVar3 == 0) goto LAB_0e06e8fa;
    iVar4 = FUN_0e072a8c();
    if (iVar4 != 1) {
      if (iVar4 == 0) {
        FUN_0e072a48(iVar3);
      }
      goto LAB_0e06e8fa;
    }
  }
  FUN_0e0728ec(iVar3);
LAB_0e06e8fa:
  if (*(int *)(DAT_0e06e994 + 0x400) == 1) {
    *(undefined4 *)(DAT_0e06e994 + 0x600) = uVar1;
  }
  FUN_0e070184();
  FUN_0e069a10();
  FUN_0e06deb8();
  FUN_0e06cfe4();
  FUN_0e070c34();
  FUN_0e06fee8();
  if (*(int *)(DAT_0e06e994 + 0x400) == 1) {
    *(undefined4 *)(DAT_0e06e994 + 0x600) = uVar1;
  }
  FUN_0e074560();
  FUN_0e06c510();
  thunk_EXT_FUN_23000810();
  *(undefined4 *)(DAT_0e06e9a4 + 0xff8) = 0;
  if (*(int *)(DAT_0e06e994 + 0x400) == 1) {
    *(undefined4 *)(DAT_0e06e994 + 0x600) = uVar1;
    FUN_0e06e718();
  }
  iVar3 = DAT_0e06e994;
  *DAT_0e06e9ac = 1;
  FUN_0e06e6e0();
  FUN_0e06c3c4();
  uVar2 = DAT_0e06e9b0;
  uVar5 = extraout_r1_00;
  do {
    *(undefined4 *)(iVar3 + 0x600) = uVar1;
    FUN_0e07d7f0(uVar2,uVar5,0xffffffff,0xffffffff);
    FUN_0e07d788(uVar2);
    FUN_0e07e2f8(25000,0);
    uVar5 = extraout_r1_01;
  } while( true );
}

