
void FUN_0e068b0c(uint param_1)

{
  bool bVar1;
  uint uVar2;
  byte *pbVar3;
  int *piVar4;
  char *pcVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  undefined4 *puVar8;
  undefined4 *puVar9;
  undefined4 uVar10;
  int iVar11;
  undefined4 *puVar12;
  undefined4 uVar13;
  undefined1 auStack_44 [2];
  undefined1 auStack_42 [2];
  undefined2 local_40;
  undefined2 local_3e;
  undefined4 local_3c [8];
  
  pbVar3 = DAT_0e068bf8;
  uVar10 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar10 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  if (param_1 < 3) {
    uVar13 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar13 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    iVar11 = *(int *)(DAT_0e068bf4 + param_1 * 4);
    if ((*DAT_0e068bf8 == param_1) && (*DAT_0e068bfc == iVar11)) {
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar13);
      }
      InstructionSynchronizationBarrier(0xf);
    }
    else {
      puVar9 = (undefined4 *)(param_1 * 0x1c + DAT_0e068c08);
      puVar12 = puVar9 + 6;
      puVar8 = local_3c;
      do {
        uVar6 = *puVar9;
        uVar7 = puVar9[1];
        puVar9 = puVar9 + 2;
        *puVar8 = uVar6;
        puVar8[1] = uVar7;
        puVar8 = puVar8 + 2;
      } while (puVar9 != puVar12);
      *puVar8 = *puVar9;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar13);
      }
      InstructionSynchronizationBarrier(0xf);
      FUN_0e080028(DAT_0e068c04,local_3c);
      piVar4 = DAT_0e068bfc;
      *pbVar3 = (byte)param_1;
      *piVar4 = iVar11;
      *DAT_0e068c00 = '\x01';
    }
    pcVar5 = DAT_0e068c00;
    if (*DAT_0e068c00 != '\0') {
      uVar13 = FUN_0e068ab0(param_1,0);
      FUN_0e0689c8(param_1,auStack_44,auStack_42,&local_40,&local_3e);
      FUN_0e07ffd8(DAT_0e068c04,uVar13);
      FUN_0e07ffee(DAT_0e068c04,0x640,local_3e);
      FUN_0e080006(DAT_0e068c04,local_40);
      *pcVar5 = '\0';
    }
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar10);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

