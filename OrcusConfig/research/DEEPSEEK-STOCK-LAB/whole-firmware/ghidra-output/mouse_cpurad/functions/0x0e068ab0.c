
uint FUN_0e068ab0(undefined4 param_1,undefined2 *param_2,undefined2 *param_3,undefined4 param_4)

{
  uint uVar1;
  uint uVar2;
  uint uVar3;
  undefined4 local_14;
  
  local_14 = param_2;
  FUN_0e06893c(param_1,&local_14,(int)&local_14 + 2,param_4,param_1);
  uVar3 = (uint)local_14 >> 0x10;
  if ((uint)local_14 >> 0x10 < ((uint)local_14 & 0xffff)) {
    uVar3 = (uint)local_14 & 0xffff;
  }
  if (*(int *)(DAT_0e068b08 + 4) == 0) {
    uVar2 = uVar3;
  }
  else {
    uVar2 = (uint)*(ushort *)(*(int *)(DAT_0e068b08 + 4) + 1);
    if (uVar2 == 0) {
      uVar2 = uVar3;
    }
  }
  uVar1 = (uVar2 * 100) / uVar3;
  if (799 < uVar1) {
    uVar1 = 800;
  }
  if (uVar1 < 10) {
    uVar1 = 10;
  }
  if (param_2 != (undefined2 *)0x0) {
    *param_2 = (short)uVar3;
  }
  if (param_3 != (undefined2 *)0x0) {
    *param_3 = (short)uVar2;
  }
  return uVar1 & 0xffff;
}

