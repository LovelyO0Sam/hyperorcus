
void FUN_0e069228(uint param_1,uint param_2,uint param_3,undefined2 *param_4,undefined2 *param_5)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 uVar4;
  uint uVar5;
  
  if ((param_4 != (undefined2 *)0x0) && (param_5 != (undefined2 *)0x0)) {
    if ((*DAT_0e0692cc != '\0') && (param_1 < 3)) {
      uVar4 = 0;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        uVar4 = getBasePriority();
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      uVar5 = *DAT_0e0692d0;
      uVar2 = uVar5 + param_2;
      iVar3 = ((int)param_2 >> 0x1f) + ((int)uVar5 >> 0x1f) + (uint)CARRY4(uVar5,param_2);
      if (iVar3 < (int)(uint)(uVar2 < 0x80000000)) {
        if ((int)((iVar3 + 1) - (uint)(uVar2 < 0x80000000)) < 0 !=
            (SBORROW4(iVar3,-1) != SBORROW4(iVar3 + 1,(uint)(uVar2 < 0x80000000)))) {
          uVar2 = 0x80000000;
        }
      }
      else {
        uVar2 = 0x7fffffff;
      }
      *DAT_0e0692d0 = uVar2;
      uVar5 = *DAT_0e0692d4;
      uVar2 = uVar5 + param_3;
      iVar3 = ((int)param_3 >> 0x1f) + ((int)uVar5 >> 0x1f) + (uint)CARRY4(uVar5,param_3);
      if (iVar3 < (int)(uint)(uVar2 < 0x80000000)) {
        if ((int)((iVar3 + 1) - (uint)(uVar2 < 0x80000000)) < 0 !=
            (SBORROW4(iVar3,-1) != SBORROW4(iVar3 + 1,(uint)(uVar2 < 0x80000000)))) {
          uVar2 = 0x80000000;
        }
      }
      else {
        uVar2 = 0x7fffffff;
      }
      *DAT_0e0692d4 = uVar2;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar4);
      }
      InstructionSynchronizationBarrier(0xf);
      FUN_0e06886c(DAT_0e0692d8);
      return;
    }
    *param_4 = (short)param_2;
    *param_5 = (short)param_3;
  }
  return;
}

