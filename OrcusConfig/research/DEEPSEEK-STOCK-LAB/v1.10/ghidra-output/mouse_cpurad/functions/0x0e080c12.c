
uint FUN_0e080c12(undefined4 *param_1,undefined4 *param_2)

{
  ushort uVar1;
  bool bVar2;
  uint uVar3;
  undefined4 uVar4;
  
  uVar3 = FUN_0e080a90();
  if (-1 < (int)uVar3) {
    if (*(int *)(param_1[4] + 8) == 0) {
      uVar3 = 0xffffff7a;
    }
    else {
      uVar4 = 0;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        uVar4 = getBasePriority();
      }
      bVar2 = (bool)isCurrentModePrivileged();
      if ((bVar2) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      uVar1 = *(ushort *)(param_1 + 6);
      if ((int)((uint)uVar1 << 0x1f) < 0) {
        *param_2 = 0;
        if ((undefined4 *)param_1[1] == (undefined4 *)0x0) {
          *param_1 = param_2;
          param_1[1] = param_2;
        }
        else {
          *(undefined4 *)param_1[1] = param_2;
          param_1[1] = param_2;
        }
        uVar3 = uVar1 & 7;
        if (uVar3 != 5) {
          FUN_0e07477c(param_1,2,uVar4);
          return uVar3;
        }
      }
      else {
        uVar3 = 0xffffff88;
      }
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        setBasePriority(uVar4);
      }
      InstructionSynchronizationBarrier(0xf);
    }
  }
  return uVar3;
}

