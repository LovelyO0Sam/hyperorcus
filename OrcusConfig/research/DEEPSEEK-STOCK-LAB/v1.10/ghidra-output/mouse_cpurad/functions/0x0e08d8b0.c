
undefined4 thunk_FUN_0e08b664(void)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 extraout_r2;
  undefined1 auStack_24 [4];
  undefined4 uStack_20;
  undefined4 uStack_1c;
  undefined1 auStack_18 [16];
  
  if (*DAT_0e08b6bc == 1) {
    iVar2 = thunk_FUN_0e06ea64(1);
    if (iVar2 != 0) {
      FUN_0e08b810(1);
    }
    iVar2 = FUN_0e08b7c8(1,auStack_24);
    puVar1 = DAT_0e08b6c0;
    if (iVar2 != 0) {
      *DAT_0e08b6c0 = uStack_20;
      puVar1[1] = uStack_1c;
      thunk_FUN_0e0804e8(DAT_0e08b6bc,0,extraout_r2,auStack_18);
      iVar2 = thunk_FUN_0e06eaac(puVar1,8);
      if (iVar2 == 0) {
        return 0;
      }
      return 1;
    }
    thunk_FUN_0e0804e8(DAT_0e08b6bc,0);
  }
  return 0;
}

