
undefined4 FUN_0e084b7c(int param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  undefined4 *puVar4;
  uint uVar5;
  int iVar6;
  int *piVar7;
  undefined8 uVar8;
  int iVar9;
  uint local_14;
  
  local_14 = param_2;
  if (param_2 == 1) {
    uVar5 = 0;
    piVar7 = *(int **)(param_1 + 4);
    FUN_0e084b5e(piVar7[0xe],0,param_3,param_4,param_1);
    uVar2 = 0;
    do {
      local_14 = *(uint *)(*piVar7 + (uVar2 + 0x158) * 4);
      if (-1 < (int)local_14) {
        uVar8 = FUN_0e07a0fc(&local_14);
        uVar2 = (uint)((ulonglong)uVar8 >> 0x20);
        uVar3 = 0;
        if ((*(uint *)uVar8 >> (local_14 & 0xff) & 1) != 0) {
          uVar3 = 1 << (uVar2 & 0xff);
        }
        uVar5 = uVar3 & 0xff | uVar5;
      }
      uVar2 = uVar2 + 1;
    } while (uVar2 != 4);
    uVar2 = 0;
    do {
      *(ushort *)(*(int *)(*(int *)(param_1 + 4) + 0x28) + uVar2 * 2) =
           (ushort)((1 << (uVar2 & 0xff) & uVar5) == 0) << 0xf;
      uVar2 = uVar2 + 1;
    } while (uVar2 != 4);
  }
  else {
    if (param_2 != 0) {
      return 0xffffff7a;
    }
    iVar6 = *(int *)(param_1 + 4);
    iVar9 = param_1;
    FUN_0e07b4b8(iVar6);
    do {
      iVar1 = thunk_FUN_0e07b2a4(iVar6);
    } while (iVar1 == 0);
    puVar4 = *(undefined4 **)(param_1 + 0x10);
    *puVar4 = 0;
    puVar4[1] = 0;
    FUN_0e084b5e(*(undefined4 *)(iVar6 + 0x38),1,0,puVar4,iVar9);
  }
  return 0;
}

