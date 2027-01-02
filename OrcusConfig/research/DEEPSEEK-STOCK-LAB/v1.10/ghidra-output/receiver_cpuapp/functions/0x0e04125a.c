
int thunk_FUN_0e040598(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  longlong lVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  
  iVar2 = FUN_0e040520();
  if (param_2 != -1 || param_1 != -1) {
    lVar1 = (longlong)iVar2 * 1000 + 0x7a11;
    uVar3 = (uint)lVar1;
    uVar4 = (uint)((ulonglong)lVar1 >> 0x20);
    if (uVar4 == 0 && (0x7a11 < uVar3) <= uVar4) {
      param_1 = 0;
    }
    else if (uVar4 < 0x3d08 || 0x3d08 - uVar4 < (uint)(uVar3 <= DAT_0e0405f0)) {
      param_1 = FUN_0e03af9c(uVar3,uVar4,0x7a12,0,param_4);
    }
    else {
      param_1 = 0x7fffffff;
    }
  }
  return param_1;
}

