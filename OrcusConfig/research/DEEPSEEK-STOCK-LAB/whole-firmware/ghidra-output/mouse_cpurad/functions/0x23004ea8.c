
undefined4 thunk_FUN_23002c5c(void)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 extraout_r2;
  undefined1 auStack_24 [4];
  undefined4 uStack_20;
  undefined4 uStack_1c;
  undefined1 auStack_18 [16];
  
  if (*DAT_23002cb4 == 1) {
    iVar2 = thunk_FUN_0e06ea3c(1);
    if (iVar2 != 0) {
      FUN_23002e08(1);
    }
    iVar2 = FUN_23002dc0(1,auStack_24);
    puVar1 = DAT_23002cb8;
    if (iVar2 != 0) {
      *DAT_23002cb8 = uStack_20;
      puVar1[1] = uStack_1c;
      thunk_FUN_0e08047c(DAT_23002cb4,0,extraout_r2,auStack_18);
      iVar2 = thunk_FUN_0e06ea84(puVar1,8);
      if (iVar2 == 0) {
        return 0;
      }
      return 1;
    }
    thunk_FUN_0e08047c(DAT_23002cb4,0);
  }
  return 0;
}

