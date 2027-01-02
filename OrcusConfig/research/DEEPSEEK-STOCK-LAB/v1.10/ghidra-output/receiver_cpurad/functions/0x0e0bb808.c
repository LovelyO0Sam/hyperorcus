
void FUN_0e0bb808(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  undefined4 *puVar2;
  int iVar3;
  undefined4 *puVar4;
  undefined4 *puVar5;
  undefined4 *puVar6;
  undefined4 *puVar7;
  undefined4 uVar8;
  uint uVar9;
  undefined4 *puVar10;
  undefined4 *puVar11;
  undefined4 uVar12;
  
  puVar2 = DAT_0e0bb94c;
  do {
    while( true ) {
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
      puVar11 = *(undefined4 **)(param_1 + 0x94);
      if (puVar11 != (undefined4 *)0x0) break;
      iVar3 = FUN_0e0c219e(param_1 + 0xac,2);
      if (iVar3 == 0) {
        if (*(int *)(param_1 + 0xac) << 0x1b < 0) {
          *(undefined4 *)(param_1 + 0xac) = 0;
          bVar1 = (bool)isCurrentModePrivileged();
          if (bVar1) {
            setBasePriority(uVar12);
          }
          InstructionSynchronizationBarrier(0xf);
          return;
        }
      }
      else {
        do {
          iVar3 = FUN_0e0c24f0(param_1 + 0xa4,1,0);
        } while (iVar3 != 0);
      }
      FUN_0e0bc438(DAT_0e0bb950,uVar12,param_1 + 0x9c,0xffffffff,0xffffffff,0xffffffff,0,param_4);
    }
    uVar8 = *puVar11;
    *(undefined4 *)(param_1 + 0x94) = uVar8;
    if (puVar11 == *(undefined4 **)(param_1 + 0x98)) {
      *(undefined4 *)(param_1 + 0x98) = uVar8;
    }
    *(uint *)(param_1 + 0xac) = *(uint *)(param_1 + 0xac) | 2;
    puVar11[3] = puVar11[3] & 0xfffffffb | 1;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar12);
    }
    InstructionSynchronizationBarrier(0xf);
    (*(code *)puVar11[1])(puVar11);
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
    uVar9 = puVar11[3];
    if ((int)(uVar9 << 0x1b) < 0) {
      puVar11[3] = uVar9 & 0xffffffee;
      FUN_0e0bb6e0(puVar11 + 4);
    }
    else {
      puVar11[3] = uVar9 & 0xfffffffe;
    }
    if ((int)(puVar11[3] << 0x1e) < 0) {
      puVar4 = (undefined4 *)*puVar2;
      puVar11[3] = puVar11[3] & 0xfffffffd;
      if (puVar4 != (undefined4 *)0x0) {
        puVar6 = (undefined4 *)0x0;
        puVar10 = (undefined4 *)*puVar4;
        while (puVar5 = puVar4, puVar5 != (undefined4 *)0x0) {
          if (puVar11 == (undefined4 *)puVar5[1]) {
            uVar8 = *puVar5;
            if (puVar6 == (undefined4 *)0x0) {
              *puVar2 = uVar8;
              if ((undefined4 *)puVar2[1] == puVar5) {
                puVar2[1] = uVar8;
              }
            }
            else {
              *puVar6 = uVar8;
              if ((undefined4 *)puVar2[1] == puVar5) {
                puVar2[1] = puVar6;
              }
            }
            *puVar5 = 0;
            FUN_0e0bb6e0(puVar5 + 2);
            break;
          }
          if (puVar10 == (undefined4 *)0x0) {
            puVar7 = puVar10;
          }
          else {
            puVar7 = (undefined4 *)*puVar10;
          }
          puVar4 = puVar10;
          puVar6 = puVar5;
          puVar10 = puVar7;
        }
      }
    }
    uVar9 = *(uint *)(param_1 + 0xac) & 0xfffffffd;
    *(uint *)(param_1 + 0xac) = uVar9;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar12);
    }
    InstructionSynchronizationBarrier(0xf);
    if (-1 < (int)(uVar9 << 0x17)) {
      FUN_0e0bc150();
    }
  } while( true );
}

