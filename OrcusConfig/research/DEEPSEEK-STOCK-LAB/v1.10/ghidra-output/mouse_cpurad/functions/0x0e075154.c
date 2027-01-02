
int FUN_0e075154(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  char *pcVar2;
  int iVar3;
  int iVar4;
  uint *puVar5;
  int *piVar6;
  undefined4 uVar7;
  uint uVar8;
  undefined8 uVar9;
  
  puVar5 = *(uint **)(param_1 + 0x24);
  if ((puVar5 == (uint *)0x0) ||
     (iVar3 = FUN_0e0812c4(puVar5,5,param_3,param_4,param_4), iVar3 == 0)) {
    return 0;
  }
  iVar3 = FUN_0e0812c4(*(undefined4 *)(param_1 + 0x24),8);
  pcVar2 = DAT_0e07526c;
  if (iVar3 != 0) {
    uVar7 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar7 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar8 = getBasePriority(), uVar8 == 0 || 0x60 < uVar8)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    piVar6 = *(int **)(param_1 + 0x24);
    if (piVar6[3] == 0) {
      if (*piVar6 << 0x1d < 0) {
        if (-1 < **(int **)(piVar6[4] + 0x24) << 0x17) {
          iVar3 = -0xb;
          goto LAB_0e0751a0;
        }
        iVar3 = FUN_0e075154();
        if (iVar3 < 0) goto LAB_0e0751a0;
      }
      iVar3 = (*(code *)piVar6[2])(param_1,1);
      if (iVar3 < 0) goto LAB_0e0751a0;
      *(undefined1 *)(piVar6 + 1) = 0;
    }
    else {
      iVar3 = 0;
    }
    piVar6[3] = piVar6[3] + 1;
LAB_0e0751a0:
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar7);
    }
    InstructionSynchronizationBarrier(0xf);
    return iVar3;
  }
  iVar3 = 0;
  if (*DAT_0e07526c != '\0') {
    uVar9 = FUN_0e085a4c();
    iVar3 = FUN_0e07d7f0(puVar5 + 6,(int)((ulonglong)uVar9 >> 0x20),(int)uVar9 + -1,
                         ((int)uVar9 != 0) - 1);
    if (iVar3 < 0) {
      return -0xb;
    }
  }
  iVar4 = FUN_0e085a4c();
  if ((iVar4 == 0) || ((char)puVar5[1] != '\x02')) {
    uVar8 = puVar5[4];
    if (uVar8 != 0) {
      iVar3 = FUN_0e075154(uVar8);
      if (iVar3 != 0) goto LAB_0e07521e;
      iVar4 = FUN_0e0812c4(puVar5,1);
      if (iVar4 != 0) {
        FUN_0e075044(uVar8);
        goto LAB_0e07521a;
      }
      *puVar5 = *puVar5 | 4;
    }
    uVar8 = puVar5[3];
    puVar5[3] = uVar8 + 1;
    if (uVar8 + 1 < 2) {
      iVar3 = (*(code *)puVar5[2])(puVar5[5],1);
      if (iVar3 < 0) {
        puVar5[3] = puVar5[3] - 1;
      }
      else {
        *(undefined1 *)(puVar5 + 1) = 0;
      }
    }
  }
  else {
LAB_0e07521a:
    iVar3 = -0xb;
  }
LAB_0e07521e:
  if (*pcVar2 == '\0') {
    return iVar3;
  }
  FUN_0e07d788(puVar5 + 6);
  return iVar3;
}

