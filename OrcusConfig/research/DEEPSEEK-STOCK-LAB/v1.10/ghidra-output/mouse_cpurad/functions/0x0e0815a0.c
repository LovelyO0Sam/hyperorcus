
undefined4 FUN_0e0815a0(undefined4 param_1,uint param_2,int param_3,uint *param_4)

{
  int iVar1;
  uint uVar2;
  uint *puVar3;
  uint *puVar4;
  
  if (param_3 == 0) {
    *param_4 = param_2;
    return 0;
  }
  puVar4 = param_4;
  iVar1 = FUN_0e0765a4();
  if (iVar1 == 0) {
    return 0xffffffea;
  }
  puVar3 = *(uint **)(iVar1 + 0xc);
  uVar2 = *puVar3;
  if ((param_2 < uVar2) || (uVar2 = uVar2 + puVar3[1], uVar2 < param_3 + param_2)) {
LAB_0e0815f0:
    uVar2 = FUN_0e08154e(iVar1,param_3,uVar2,puVar3,puVar4);
    *param_4 = uVar2;
    if (uVar2 == 0) {
      return 0xfffffff4;
    }
  }
  else {
    if ((int)(puVar3[2] << 0x1f) < 0) {
      uVar2 = puVar3[3];
      puVar3 = (uint *)(param_2 - uVar2 * (param_2 / uVar2));
      if (puVar3 != (uint *)0x0) goto LAB_0e0815f0;
    }
    *param_4 = param_2;
  }
  if (*(int *)(*(int *)(iVar1 + 0xc) + 8) << 0x1f < 0) {
    FUN_0e079080(*param_4,param_3);
  }
  return 0;
}

