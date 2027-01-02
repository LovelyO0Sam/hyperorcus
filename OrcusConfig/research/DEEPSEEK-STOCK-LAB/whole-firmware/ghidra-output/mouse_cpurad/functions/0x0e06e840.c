
void FUN_0e06e840(undefined4 param_1,uint param_2)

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
  
  uVar1 = DAT_0e06e970;
  if (*(int *)(DAT_0e06e96c + 0x400) == 1) {
    *(undefined4 *)(DAT_0e06e96c + 0x600) = DAT_0e06e970;
  }
  local_14 = param_2;
  FUN_0e06ed30();
  FUN_0e080362();
  FUN_0e06c5e4();
  FUN_0e06e610();
  FUN_0e073928();
  FUN_0e08048a();
  FUN_0e06ad60();
  FUN_0e06acf8();
  FUN_0e06dd7c();
  FUN_0e06d4dc();
  FUN_0e06d820();
  FUN_0e079b4c(&local_14,extraout_r1,*(undefined4 *)(DAT_0e06e974 + 0x4a0),
               *(undefined4 *)(DAT_0e06e974 + 0x4a4));
  FUN_0e079bcc();
  if ((int)(local_14 << 0x1e) < 0) {
    *DAT_0e06e978 = 0;
  }
  if ((local_14 & 0x80) == 0) {
    if (*(int *)(DAT_0e06e97c + 0xff0) == DAT_0e06e980) {
      *(undefined4 *)(DAT_0e06e97c + 0xff0) = 0;
      goto LAB_0e06e8a4;
    }
    iVar3 = FUN_0e0729b0();
    if (iVar3 == 0) goto LAB_0e06e8d6;
  }
  else {
LAB_0e06e8a4:
    iVar3 = FUN_0e0729b0();
    if (iVar3 == 0) goto LAB_0e06e8d6;
    iVar4 = FUN_0e072a64();
    if (iVar4 != 1) {
      if (iVar4 == 0) {
        FUN_0e072a20(iVar3);
      }
      goto LAB_0e06e8d6;
    }
  }
  FUN_0e0728c4(iVar3);
LAB_0e06e8d6:
  if (*(int *)(DAT_0e06e96c + 0x400) == 1) {
    *(undefined4 *)(DAT_0e06e96c + 0x600) = uVar1;
  }
  FUN_0e07015c();
  FUN_0e069a10();
  FUN_0e06de94();
  FUN_0e06cfb0();
  FUN_0e070c0c();
  FUN_0e06fec0();
  if (*(int *)(DAT_0e06e96c + 0x400) == 1) {
    *(undefined4 *)(DAT_0e06e96c + 0x600) = uVar1;
  }
  FUN_0e074538();
  FUN_0e06c4dc();
  thunk_EXT_FUN_23000810();
  *(undefined4 *)(DAT_0e06e97c + 0xff8) = 0;
  if (*(int *)(DAT_0e06e96c + 0x400) == 1) {
    *(undefined4 *)(DAT_0e06e96c + 0x600) = uVar1;
    FUN_0e06e6f4();
  }
  iVar3 = DAT_0e06e96c;
  *DAT_0e06e984 = 1;
  FUN_0e06e6bc();
  uVar2 = DAT_0e06e988;
  uVar5 = extraout_r1_00;
  do {
    *(undefined4 *)(iVar3 + 0x600) = uVar1;
    FUN_0e07d7b8(uVar2,uVar5,0xffffffff,0xffffffff);
    FUN_0e07d750(uVar2);
    FUN_0e07e2c0(25000,0);
    uVar5 = extraout_r1_01;
  } while( true );
}

