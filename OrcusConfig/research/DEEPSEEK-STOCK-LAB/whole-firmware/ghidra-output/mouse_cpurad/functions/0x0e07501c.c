
int FUN_0e07501c(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  char *pcVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int *piVar7;
  undefined4 uVar8;
  undefined8 uVar9;
  
  pcVar3 = DAT_0e075128;
  while( true ) {
    if (*(int *)(param_1 + 0x24) == 0) {
      return 0;
    }
    iVar4 = FUN_0e081258(*(int *)(param_1 + 0x24),8);
    if (iVar4 != 0) break;
    iVar5 = *(int *)(param_1 + 0x24);
    iVar4 = FUN_0e081258(iVar5,5);
    if (iVar4 != 0) {
      if (*pcVar3 == '\0') {
        iVar4 = 0;
      }
      else {
        uVar9 = FUN_0e0859e0();
        iVar4 = FUN_0e07d7b8(iVar5 + 0x18,(int)((ulonglong)uVar9 >> 0x20),(int)uVar9 + -1,
                             ((int)uVar9 != 0) - 1,param_4);
        if (iVar4 < 0) {
          return -0x10;
        }
      }
      if (*(int *)(iVar5 + 0xc) == 0) {
        if (*pcVar3 != '\0') {
          FUN_0e07d750(iVar5 + 0x18);
        }
        return -0x78;
      }
      iVar6 = *(int *)(iVar5 + 0xc) + -1;
      *(int *)(iVar5 + 0xc) = iVar6;
      if (iVar6 == 0) {
        iVar4 = (**(code **)(iVar5 + 8))(*(undefined4 *)(iVar5 + 0x14));
        if (iVar4 < 0) {
          *(int *)(iVar5 + 0xc) = *(int *)(iVar5 + 0xc) + 1;
          if (*pcVar3 == '\0') {
            return iVar4;
          }
          FUN_0e07d750(iVar5 + 0x18);
          return iVar4;
        }
        *(undefined1 *)(iVar5 + 4) = 1;
      }
      if (*pcVar3 != '\0') {
        FUN_0e07d750(iVar5 + 0x18);
      }
      if (iVar4 != 0) {
        return iVar4;
      }
    }
    iVar4 = FUN_0e081258(*(undefined4 *)(param_1 + 0x24),2);
    if (iVar4 == 0) {
      return 0;
    }
    param_1 = *(int *)(*(int *)(param_1 + 0x24) + 0x10);
  }
  uVar8 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar8 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  do {
    piVar7 = *(int **)(param_1 + 0x24);
    iVar4 = *piVar7;
    if (-1 < iVar4 << 0x1a) {
LAB_0e075086:
      iVar5 = 0;
      goto LAB_0e075078;
    }
    if (piVar7[3] == 0) {
      iVar5 = -0x78;
      goto LAB_0e075078;
    }
    iVar5 = piVar7[3] + -1;
    piVar7[3] = iVar5;
    if (iVar5 != 0) goto LAB_0e075086;
    iVar5 = (*(code *)piVar7[2])(param_1);
    if ((iVar5 < 0) || (*(undefined1 *)(piVar7 + 1) = 1, -1 < iVar4 << 0x1d)) goto LAB_0e075078;
    param_1 = piVar7[4];
    if (-1 < **(int **)(param_1 + 0x24) << 0x17) {
      iVar5 = -0xb;
LAB_0e075078:
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar8);
      }
      InstructionSynchronizationBarrier(0xf);
      return iVar5;
    }
  } while( true );
}

