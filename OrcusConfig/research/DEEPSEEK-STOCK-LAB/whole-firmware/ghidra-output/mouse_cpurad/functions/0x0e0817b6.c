
undefined4 FUN_0e0817b6(int param_1)

{
  undefined4 uVar1;
  
  if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1e) < 0) {
    FUN_0e081620();
    FUN_0e081ddc(param_1,0);
    uVar1 = FUN_0e082cdc(*(undefined4 *)(param_1 + 0x18));
    *(byte *)(param_1 + 0x70) = *(byte *)(param_1 + 0x70) & 0xfd;
    thunk_FUN_0e07d64c(param_1 + 4);
  }
  else {
    uVar1 = 0xffffff88;
  }
  return uVar1;
}

