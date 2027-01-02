
void FUN_0e0692dc(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  uint uVar2;
  int *piVar3;
  undefined4 *puVar4;
  undefined2 uVar5;
  undefined4 uVar6;
  int iVar7;
  int iVar8;
  undefined4 local_18;
  undefined4 uStack_14;
  undefined4 uStack_10;
  
  local_18 = param_1;
  uStack_14 = param_2;
  uStack_10 = param_3;
  FUN_0e068a5c();
  piVar3 = DAT_0e0693cc;
  if (*DAT_0e0693c4 == '\0') {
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
    *DAT_0e0693c8 = 0;
    *piVar3 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
  }
  else {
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
    iVar7 = *DAT_0e0693c8;
    if (iVar7 < 0x8000) {
      if (iVar7 < -0x8000) {
        iVar7 = DAT_0e0693ec;
      }
      else {
        iVar7 = (int)(short)iVar7;
      }
    }
    else {
      iVar7 = 0x7fff;
    }
    iVar8 = *DAT_0e0693cc;
    if (iVar8 < 0x8000) {
      if (iVar8 < -0x8000) {
        iVar8 = DAT_0e0693ec;
      }
      else {
        iVar8 = (int)(short)iVar8;
      }
    }
    else {
      iVar8 = 0x7fff;
    }
    *DAT_0e0693c8 = 0;
    *piVar3 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
    FUN_0e068b0c(*(undefined1 *)(DAT_0e0693d0 + 4));
    FUN_0e06875c(DAT_0e0693d4,iVar7,iVar8,1000);
    uVar5 = FUN_0e080282(DAT_0e0693d4);
    *DAT_0e0693d8 = uVar5;
    uVar5 = FUN_0e080296(DAT_0e0693d4);
    *DAT_0e0693dc = uVar5;
    iVar7 = FUN_0e069170(1000,&local_18,8);
    if ((iVar7 != 0) && (*DAT_0e0693e0 == 0)) {
      *DAT_0e0693e0 = 1;
      puVar4 = DAT_0e0693e4;
      *DAT_0e0693e4 = local_18;
      uVar6 = DAT_0e0693e8;
      puVar4[1] = uStack_14;
      FUN_0e07dab4(uVar6,uStack_14,puVar4,&uStack_10);
      return;
    }
  }
  return;
}

