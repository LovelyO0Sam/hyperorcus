
undefined4 FUN_0e0be974(int param_1)

{
  undefined4 uVar1;
  
  if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1e) < 0) {
    FUN_0e0be7de();
    FUN_0e0bef9a(param_1,0);
    uVar1 = FUN_0e0bfe9a(*(undefined4 *)(param_1 + 0x18));
    *(byte *)(param_1 + 0x70) = *(byte *)(param_1 + 0x70) & 0xfd;
    thunk_FUN_0e0bb5dc(param_1 + 4);
  }
  else {
    uVar1 = 0xffffff88;
  }
  return uVar1;
}

