
undefined4 FUN_0e0828de(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int extraout_r2;
  uint uVar3;
  undefined8 uVar4;
  
  uVar4 = FUN_0e082874(*(undefined4 *)(param_1 + 0x10));
  iVar2 = (int)((ulonglong)uVar4 >> 0x20);
  if ((int)uVar4 == 0) {
    uVar3 = *(byte *)(iVar2 + 0x18) & 0xf;
    if ((int)((uint)*(byte *)(iVar2 + 0x18) << 0x18) < 0) {
      uVar3 = uVar3 + 0x10;
    }
    *(int *)(extraout_r2 + uVar3 * 4) = iVar2;
    FUN_0e08582c(iVar2);
    uVar1 = 0;
  }
  else {
    uVar1 = 0xfffffff3;
  }
  return uVar1;
}

