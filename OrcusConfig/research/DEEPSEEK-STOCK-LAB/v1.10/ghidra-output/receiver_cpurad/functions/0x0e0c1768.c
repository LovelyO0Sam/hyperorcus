
uint FUN_0e0c1768(int param_1,int param_2,undefined4 *param_3)

{
  ushort uVar1;
  bool bVar2;
  uint uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 *puVar6;
  undefined4 unaff_r4;
  undefined4 unaff_r5;
  undefined4 *puVar7;
  
  puVar7 = *(undefined4 **)(param_1 + 0x10);
  if ((param_2 != 0) && (iVar4 = FUN_0e0c173e(*(undefined4 *)(param_1 + 4)), iVar4 == 0)) {
    return 0xffffffea;
  }
  uVar3 = FUN_0e0bd854();
  if (-1 < (int)uVar3) {
    uVar5 = 0;
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      uVar5 = getBasePriority();
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if ((bVar2) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar1 = *(ushort *)(puVar7 + 6);
    uVar3 = uVar1 & 7;
    if (*(short *)((int)puVar7 + 0x1a) == -1) {
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        setBasePriority(uVar5);
      }
      InstructionSynchronizationBarrier(0xf);
      uVar3 = 0xfffffff5;
    }
    else if (uVar3 == 2) {
      *(short *)((int)puVar7 + 0x1a) = *(short *)((int)puVar7 + 0x1a) + 1;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        setBasePriority(uVar5);
      }
      InstructionSynchronizationBarrier(0xf);
      FUN_0e0bd874(puVar7,param_3,2,0);
    }
    else {
      switch(uVar3) {
      case 0:
      case 4:
      case 6:
        *param_3 = 0;
        puVar6 = (undefined4 *)puVar7[1];
        if (puVar6 == (undefined4 *)0x0) {
          *puVar7 = param_3;
          puVar7[1] = param_3;
        }
        else {
          *puVar6 = param_3;
          puVar7[1] = param_3;
        }
        if ((uVar1 & 7) == 0) {
          FUN_0e0b4aa0(puVar7,2,uVar5,puVar6,unaff_r4,unaff_r5);
        }
        else {
          bVar2 = (bool)isCurrentModePrivileged();
          if (bVar2) {
            setBasePriority(uVar5);
          }
          InstructionSynchronizationBarrier(0xf);
        }
        break;
      default:
        bVar2 = (bool)isCurrentModePrivileged();
        if (bVar2) {
          setBasePriority(uVar5);
        }
        InstructionSynchronizationBarrier(0xf);
        uVar3 = 0xfffffffb;
        break;
      case 5:
        bVar2 = (bool)isCurrentModePrivileged();
        if (bVar2) {
          setBasePriority(uVar5);
        }
        InstructionSynchronizationBarrier(0xf);
        uVar3 = 0xffffff7a;
      }
    }
  }
  return uVar3;
}

