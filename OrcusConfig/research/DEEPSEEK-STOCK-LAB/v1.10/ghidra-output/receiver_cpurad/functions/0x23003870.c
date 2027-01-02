
undefined4 FUN_23003870(int param_1,int param_2,int param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = 0;
  if (param_2 != 0) {
    if (param_3 == 0) {
      uVar1 = 0;
    }
    else {
      iVar2 = (short)(ushort)*(byte *)(DAT_2300389c + param_1 * 0x280 + 3) * 0x19 +
              param_1 * 0x280 + 0xc;
      thunk_FUN_0e0c27fa(param_2,DAT_2300389c + iVar2,param_3,iVar2,param_4);
      uVar1 = 1;
    }
  }
  return uVar1;
}

