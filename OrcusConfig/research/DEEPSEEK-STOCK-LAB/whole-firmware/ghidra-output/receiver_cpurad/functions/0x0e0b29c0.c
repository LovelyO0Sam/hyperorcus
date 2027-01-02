
void FUN_0e0b29c0(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 uStack_14;
  undefined4 uStack_10;
  
  uVar1 = DAT_0e0b2a5c;
  if (*(int *)(DAT_0e0b2a58 + 0x400) == 1) {
    *(undefined4 *)(DAT_0e0b2a58 + 0x600) = DAT_0e0b2a5c;
  }
  uStack_14 = param_2;
  uStack_10 = param_3;
  FUN_0e0b2894();
  FUN_0e0b3c34();
  FUN_0e0bcf4a();
  FUN_0e0b8de0(&uStack_14);
  FUN_0e0b8e60();
  if (*(int *)(DAT_0e0b2a58 + 0x400) == 1) {
    *(undefined4 *)(DAT_0e0b2a58 + 0x600) = uVar1;
  }
  iVar2 = FUN_0e0b4800();
  if (iVar2 == 1) {
    thunk_EXT_FUN_23000594();
  }
  FUN_0e0b27f8();
  FUN_0e0b2920();
  iVar2 = DAT_0e0b2a58;
  if (*(int *)(DAT_0e0b2a58 + 0x400) == 1) {
    *(undefined4 *)(DAT_0e0b2a58 + 0x600) = uVar1;
  }
  FUN_0e0b2cec();
  thunk_FUN_0e0b2ad8();
  thunk_EXT_FUN_23000738();
  *(undefined4 *)(DAT_0e0b2a60 + 0xff8) = 0;
  if (*(int *)(iVar2 + 0x400) == 1) {
    *(undefined4 *)(iVar2 + 0x600) = uVar1;
    FUN_0e0b2904();
  }
  *DAT_0e0b2a64 = 1;
  FUN_0e0b28e0();
  do {
    *(undefined4 *)(iVar2 + 0x600) = uVar1;
    FUN_0e0bc250(25000,0);
  } while( true );
}

