
void FUN_0e07076c(uint param_1,int param_2,int param_3,int param_4)

{
  char cVar1;
  bool bVar2;
  uint uVar3;
  undefined4 uVar4;
  char *pcVar5;
  char *pcVar6;
  int iVar7;
  undefined4 uVar8;
  undefined4 uVar9;
  uint uVar10;
  int local_24;
  int local_20;
  int local_1c;
  
  pcVar6 = DAT_0e070890;
  pcVar5 = DAT_0e07088c;
  uVar4 = DAT_0e070888;
  local_24 = param_2;
  local_20 = param_3;
  local_1c = param_4;
  do {
    FUN_0e07d494(uVar4,&local_24,0xffffffff,0xffffffff,param_1);
    uVar10 = param_1 & 0xffffff;
    uVar9 = 0;
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      uVar9 = getBasePriority();
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if ((bVar2) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar8 = 0;
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      uVar8 = getBasePriority();
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if ((bVar2) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    if (local_24 == 3) {
      iVar7 = local_20;
LAB_0e0707be:
      if (*pcVar6 == '\0') {
        if (iVar7 != 0) {
          *pcVar6 = (char)iVar7;
          uVar10 = CONCAT13(1,(int3)param_1);
        }
      }
      else if (iVar7 == 0) {
        *pcVar6 = '\0';
      }
    }
    else {
      if (local_24 == 4) {
        *pcVar5 = (char)local_20;
        iVar7 = local_1c;
        goto LAB_0e0707be;
      }
      if (local_24 == 2) {
        *pcVar5 = (char)local_20;
      }
    }
    cVar1 = *DAT_0e070894;
    if (*pcVar5 == '\0') {
      if (cVar1 == '\0') {
        *(uint *)(DAT_0e07089c + 0xfec) = *DAT_0e070898 | 0xa500;
        FUN_0e06ed5c(4);
        DataSynchronizationBarrier(0xf);
        *(uint *)(DAT_0e0708a0 + 0xc) = DAT_0e0708a4 | *(uint *)(DAT_0e0708a0 + 0xc) & 0x700;
        DataSynchronizationBarrier(0xf);
        do {
                    /* WARNING: Do nothing block with infinite loop */
        } while( true );
      }
      if (cVar1 == '\x04') {
        *DAT_0e070894 = '\x01';
        iVar7 = FUN_0e07444c();
        if (iVar7 == 1) {
          FUN_0e06ff10();
          thunk_EXT_FUN_23000488();
        }
        FUN_0e06d678();
        FUN_0e06e710(0);
      }
    }
    else {
      if (cVar1 == '\x01') {
        *DAT_0e070894 = '\0';
        thunk_EXT_FUN_230005a0();
        FUN_0e070754();
        *(uint *)(DAT_0e07089c + 0xfec) = *DAT_0e070898 | 0xa500;
LAB_0e0707f2:
        FUN_0e06ff10(10);
      }
      else if (cVar1 == '\x04') {
        *DAT_0e070894 = '\0';
        FUN_0e070754();
        goto LAB_0e0707f2;
      }
      FUN_0e06d510();
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      setBasePriority(uVar9);
    }
    InstructionSynchronizationBarrier(0xf);
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      setBasePriority(uVar8);
    }
    InstructionSynchronizationBarrier(0xf);
    param_1 = uVar10;
  } while( true );
}

