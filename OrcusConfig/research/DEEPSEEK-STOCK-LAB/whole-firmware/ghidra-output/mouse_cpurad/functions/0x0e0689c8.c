
void FUN_0e0689c8(undefined4 param_1,ushort *param_2,ushort *param_3,undefined2 *param_4,
                 undefined2 *param_5)

{
  ushort uVar1;
  uint uVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  undefined8 uVar6;
  undefined4 local_24;
  
  local_24 = param_2;
  FUN_0e06893c(param_1,&local_24,(int)&local_24 + 2,param_4,param_1);
  uVar1 = (ushort)local_24;
  uVar4 = (uint)local_24 & 0xffff;
  uVar2 = (uint)local_24 >> 0x10;
  if ((uint)local_24 >> 0x10 < uVar4) {
    uVar2 = uVar4;
  }
  if (*(int *)(DAT_0e068a58 + 4) == 0) {
    uVar3 = uVar2;
  }
  else {
    uVar3 = (uint)*(ushort *)(*(int *)(DAT_0e068a58 + 4) + 1);
    if (uVar3 == 0) {
      uVar3 = uVar2;
    }
  }
  uVar6 = FUN_0e06899c(param_1);
  if ((((int)uVar6 == 0) || (uVar3 >> 2 < uVar2)) || (uVar3 < 4)) {
    *param_2 = uVar1;
    *param_3 = (ushort)((ulonglong)uVar6 >> 0x20);
    *param_4 = 1;
  }
  else {
    uVar2 = (int)((ulonglong)uVar6 >> 0x20) << 2;
    uVar5 = uVar4 << 2;
    if (uVar3 <= uVar4 << 2) {
      uVar5 = uVar3;
    }
    if (uVar3 <= uVar2) {
      uVar2 = uVar3;
    }
    *param_2 = (ushort)uVar5;
    *param_3 = (ushort)uVar2;
    *param_4 = 4;
    uVar2 = (uint)*param_3;
    if ((uint)*param_3 < (uint)*param_2) {
      uVar2 = (uint)*param_2;
    }
  }
  *param_5 = (short)uVar2;
  return;
}

