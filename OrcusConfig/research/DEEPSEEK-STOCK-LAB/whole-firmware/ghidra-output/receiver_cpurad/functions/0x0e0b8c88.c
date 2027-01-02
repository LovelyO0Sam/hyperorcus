
undefined4 FUN_0e0b8c88(int param_1,uint param_2,int param_3,int param_4)

{
  code *pcVar1;
  int iVar2;
  byte bVar3;
  uint uVar4;
  int iVar5;
  undefined1 local_2d;
  uint local_2c;
  undefined1 *local_28;
  undefined4 local_24;
  uint *local_20;
  undefined4 uStack_1c;
  
  iVar2 = *(int *)(param_1 + 4);
  uVar4 = param_2 & 0x1f | (uint)*(byte *)(iVar2 + 0xc) << 5;
  if (*(int *)(iVar2 + 0x10) == 0) {
    return 0xffffff7a;
  }
  iVar5 = iVar2 + 0x10;
  if (param_3 == 0x200000) {
    thunk_FUN_0e0b97a8(iVar5,uVar4);
    return 0;
  }
  local_20 = &local_2c;
  local_28 = (undefined1 *)0x0;
  if (param_3 == 0x400000) {
    if (param_4 == 0x2000000) {
      bVar3 = 4;
    }
    else {
      bVar3 = 5;
    }
  }
  else if (param_4 == 0x6000000) {
    bVar3 = 3;
  }
  else if (param_4 == 0x2000000) {
    bVar3 = 2;
  }
  else {
    bVar3 = 1;
  }
  local_2c = (uint)bVar3;
  uStack_1c = 0;
  local_24 = 0;
  if (((*(uint *)(iVar2 + 8) >> (param_2 & 0xff) & 1) == 0) && (param_3 == 0x1400000)) {
    if (0x13f < uVar4) {
                    /* WARNING: Does not return */
      pcVar1 = (code *)software_udf(0xff,0xe0b8d96);
      (*pcVar1)();
    }
    if (-1 < *(int *)(*(int *)(DAT_0e0b8d98 + (uint)*(byte *)(iVar2 + 0xc) * 4) +
                     ((param_2 & 0x1f) + 0x20) * 4) << 0x1f) {
      iVar2 = FUN_0e0b9bf8(iVar5,uVar4,&local_2d);
      if ((iVar2 == DAT_0e0b8d9c) && (iVar2 = FUN_0e0b9d1c(iVar5,&local_2d), iVar2 != DAT_0e0b8da0))
      {
        return 0xfffffff4;
      }
      local_28 = &local_2d;
      goto LAB_0e0b8d24;
    }
  }
  iVar2 = FUN_0e0b9bf8(iVar5,uVar4,&local_2d);
  if (iVar2 == DAT_0e0b8da0) {
    FUN_0e0b9cf4(iVar5,local_2d);
  }
LAB_0e0b8d24:
  iVar2 = FUN_0e0b98dc(iVar5,uVar4,&local_24);
  if (iVar2 == DAT_0e0b8da0) {
    FUN_0e0b9d44(iVar5,uVar4,1);
    return 0;
  }
  return 0xffffffea;
}

