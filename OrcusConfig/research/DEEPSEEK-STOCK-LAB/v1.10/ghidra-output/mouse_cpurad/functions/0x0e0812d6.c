
int FUN_0e0812d6(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  char *pcVar3;
  int iVar4;
  uint extraout_r3;
  uint *puVar5;
  undefined4 uVar6;
  undefined8 uVar7;
  
  if ((*(int *)(param_1 + 0x24) == 0) ||
     (iVar4 = FUN_0e0812c4(*(int *)(param_1 + 0x24),7,param_3,param_1,param_4), iVar4 == 0)) {
    return 0;
  }
  puVar5 = *(uint **)(extraout_r3 + 0x24);
  if (puVar5 == (uint *)0x0) {
    return -0x86;
  }
  iVar4 = FUN_0e0812c4(puVar5,5);
  if (iVar4 != 0) {
    return 0;
  }
  iVar4 = FUN_0e08124c(extraout_r3);
  if (iVar4 != 0) {
    return -0x10;
  }
  uVar7 = FUN_0e0812c4(*(undefined4 *)(extraout_r3 + 0x24),8);
  pcVar3 = DAT_0e07533c;
  if ((int)uVar7 == 0) {
    if (*DAT_0e07533c != '\0') {
      FUN_0e07d7f0(puVar5 + 6,(int)((ulonglong)uVar7 >> 0x20),0xffffffff,0xffffffff,param_4);
    }
    if (puVar5[5] == 0) {
      puVar5[5] = extraout_r3;
    }
    if ((char)puVar5[1] == '\0') {
      iVar4 = (*(code *)puVar5[2])(puVar5[5]);
      if (iVar4 < 0) goto LAB_0e075318;
      *(undefined1 *)(puVar5 + 1) = 1;
    }
    else {
      iVar4 = 0;
    }
    puVar5[3] = 0;
    *puVar5 = *puVar5 | 0x20;
LAB_0e075318:
    if (*pcVar3 == '\0') {
      return iVar4;
    }
    FUN_0e07d788(puVar5 + 6);
    return iVar4;
  }
  puVar5 = *(uint **)(extraout_r3 + 0x24);
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar4 = 0;
  if ((char)puVar5[1] == '\0') {
    iVar4 = (*(code *)puVar5[2])(extraout_r3);
    if (iVar4 < 0) goto LAB_0e0752ca;
    *(undefined1 *)(puVar5 + 1) = 1;
  }
  *puVar5 = *puVar5 | 0x20;
  puVar5[3] = 0;
LAB_0e0752ca:
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return iVar4;
}

