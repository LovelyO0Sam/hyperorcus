
void FUN_23001d5c(void)

{
  bool bVar1;
  byte *pbVar2;
  char *pcVar3;
  byte *pbVar4;
  int *piVar5;
  byte *pbVar6;
  undefined1 *puVar7;
  undefined4 *puVar8;
  uint uVar9;
  int iVar10;
  undefined4 uVar11;
  undefined4 uVar12;
  uint uVar13;
  
  uVar9 = thunk_FUN_0e0b2b78();
  pbVar4 = DAT_23001e78;
  pbVar2 = DAT_23001e70;
  if (uVar9 == 0) {
    if (*DAT_23001e74 != '\0') {
      uVar12 = 0;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        uVar12 = getBasePriority();
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if ((bVar1) && (uVar9 = getBasePriority(), uVar9 == 0 || 0x60 < uVar9)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      *DAT_23001e74 = '\0';
      *DAT_23001e7c = *pbVar4;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar12);
      }
      InstructionSynchronizationBarrier(0xf);
    }
    *pbVar2 = 0;
  }
  else if ((((uVar9 <= *DAT_23001e70) ||
            (uVar13 = *DAT_23001e70 + 1, *DAT_23001e70 = (byte)uVar13, uVar9 <= (uVar13 & 0xff))) &&
           (piVar5 = DAT_23001e80, pcVar3 = DAT_23001e74, *DAT_23001e74 != '\0')) &&
          (*DAT_23001e80 == 0)) {
    *DAT_23001e80 = 1;
    pbVar6 = DAT_23001e84;
    pbVar4 = DAT_23001e7c;
    uVar12 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar12 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar9 = getBasePriority(), uVar9 == 0 || 0x60 < uVar9)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar11 = *(undefined4 *)(DAT_23001e88 + (uint)*DAT_23001e7c * 8 + 4);
    *(undefined4 *)DAT_23001e84 = *(undefined4 *)(DAT_23001e88 + (uint)*DAT_23001e7c * 8);
    *(undefined4 *)(pbVar6 + 4) = uVar11;
    puVar8 = DAT_23001e90;
    puVar7 = DAT_23001e8c;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar12);
    }
    InstructionSynchronizationBarrier(0xf);
    *DAT_23001e8c = 1;
    iVar10 = thunk_FUN_0e0bf8d6(*puVar8,8,pbVar6);
    if (iVar10 != 0) {
      *(short *)(DAT_23001e94 + 8) = *(short *)(DAT_23001e94 + 8) + 1;
      *puVar7 = 0;
      thunk_FUN_0e0bcf9c(piVar5);
      return;
    }
    *(short *)(DAT_23001e94 + 6) = *(short *)(DAT_23001e94 + 6) + 1;
    uVar12 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar12 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar9 = getBasePriority(), uVar9 == 0 || 0x60 < uVar9)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    *pbVar4 = *pbVar4 + 1 & 0xf;
    *pcVar3 = *pcVar3 + -1;
    pbVar4 = DAT_23001e98;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar12);
    }
    InstructionSynchronizationBarrier(0xf);
    *pbVar2 = 0;
    if (pbVar4 != (byte *)0x0) {
      *pbVar4 = *pbVar6 & 0x1f;
    }
  }
  return;
}

