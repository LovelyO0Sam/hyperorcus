
undefined4 FUN_0e0c205c(uint *param_1,uint *param_2,uint *param_3,int param_4,char param_5)

{
  bool bVar1;
  undefined4 uVar2;
  uint uVar3;
  uint *puVar4;
  undefined4 uVar5;
  
  uVar5 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar5 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  if (param_5 != '\0') {
    param_2 = (uint *)param_1[1];
  }
  puVar4 = (uint *)param_1[2];
  if ((param_1 + 2 != puVar4) && (puVar4 != (uint *)0x0)) {
    FUN_0e0c2042(puVar4);
    FUN_0e0c25a8(puVar4 + 6);
    puVar4[0x22] = 0;
    puVar4[4] = (uint)param_3;
    FUN_0e0c23e6(puVar4);
    FUN_0e0bc028(param_1 + 2,uVar5);
    return 0;
  }
  if (param_4 == 0) {
    *param_3 = 0;
  }
  else {
    puVar4 = (uint *)FUN_0e0bca18(8);
    if (puVar4 == (uint *)0x0) {
      uVar2 = 0xfffffff4;
      goto LAB_0e0c20fa;
    }
    puVar4[1] = (uint)param_3;
    *puVar4 = 1;
    param_3 = puVar4;
  }
  uVar3 = *param_3 & 3;
  if (param_2 == (uint *)0x0) {
    *param_3 = *param_1 | uVar3;
    *param_1 = (uint)param_3;
    if (param_1[1] == 0) {
LAB_0e0c20dc:
      param_1[1] = (uint)param_3;
    }
  }
  else if (*param_2 < 4) {
    *param_3 = uVar3;
    puVar4 = (uint *)param_1[1];
    if (puVar4 != (uint *)0x0) {
      *puVar4 = *puVar4 & 3 | (uint)param_3;
      goto LAB_0e0c20dc;
    }
    *param_1 = (uint)param_3;
    param_1[1] = (uint)param_3;
  }
  else {
    *param_3 = *param_2 & 0xfffffffc | uVar3;
    *param_2 = (uint)param_3 | *param_2 & 3;
  }
  uVar2 = 0;
LAB_0e0c20fa:
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar2;
}

