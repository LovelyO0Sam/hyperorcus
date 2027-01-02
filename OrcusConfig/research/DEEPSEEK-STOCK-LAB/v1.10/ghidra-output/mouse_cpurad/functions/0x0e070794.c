
void FUN_0e070794(uint param_1,int param_2,int param_3,int param_4)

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
  
  pcVar6 = DAT_0e0708b8;
  pcVar5 = DAT_0e0708b4;
  uVar4 = DAT_0e0708b0;
  local_24 = param_2;
  local_20 = param_3;
  local_1c = param_4;
  do {
    FUN_0e07d4cc(uVar4,&local_24,0xffffffff,0xffffffff,param_1);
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
LAB_0e0707e6:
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
        goto LAB_0e0707e6;
      }
      if (local_24 == 2) {
        *pcVar5 = (char)local_20;
      }
    }
    cVar1 = *DAT_0e0708bc;
    if (*pcVar5 == '\0') {
      if (cVar1 == '\0') {
        *(uint *)(DAT_0e0708c4 + 0xfec) = *DAT_0e0708c0 | 0xa500;
        FUN_0e06ed84(4);
        DataSynchronizationBarrier(0xf);
        *(uint *)(DAT_0e0708c8 + 0xc) = DAT_0e0708cc | *(uint *)(DAT_0e0708c8 + 0xc) & 0x700;
        DataSynchronizationBarrier(0xf);
        do {
                    /* WARNING: Do nothing block with infinite loop */
        } while( true );
      }
      if (cVar1 == '\x04') {
        *DAT_0e0708bc = '\x01';
        iVar7 = FUN_0e074474();
        if (iVar7 == 1) {
          FUN_0e06ff38();
          thunk_EXT_FUN_23000488();
        }
        FUN_0e06d69c();
        FUN_0e06e734(0);
      }
    }
    else {
      if (cVar1 == '\x01') {
        *DAT_0e0708bc = '\0';
        thunk_EXT_FUN_230005a0();
        FUN_0e07077c();
        *(uint *)(DAT_0e0708c4 + 0xfec) = *DAT_0e0708c0 | 0xa500;
LAB_0e07081a:
        FUN_0e06ff38(10);
      }
      else if (cVar1 == '\x04') {
        *DAT_0e0708bc = '\0';
        FUN_0e07077c();
        goto LAB_0e07081a;
      }
      FUN_0e06d544();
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

