
undefined4 FUN_0e08160a(undefined4 param_1,uint param_2,undefined4 param_3,uint param_4)

{
  bool bVar1;
  int iVar2;
  uint uVar3;
  int iVar4;
  int extraout_r3;
  undefined4 uVar5;
  
  uVar3 = param_4;
  iVar2 = FUN_0e0765a4();
  if (iVar2 == 0) {
    uVar5 = 0xffffffea;
  }
  else {
    iVar4 = *(int *)(*(int *)(iVar2 + 0xc) + 8) << 0x1f;
    if (iVar4 < 0) {
      FUN_0e079080(param_4,param_3);
      iVar4 = extraout_r3;
    }
    if (param_4 != param_2) {
      FUN_0e088668(param_2,param_4,param_3,iVar4,uVar3);
    }
    uVar5 = *(undefined4 *)(iVar2 + 0xc);
    uVar3 = FUN_0e08157e(uVar5);
    if ((uVar3 <= param_4) && (iVar4 = FUN_0e081590(uVar5), param_4 <= uVar3 + iVar4)) {
      uVar5 = 0;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        uVar5 = getBasePriority();
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if ((bVar1) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      FUN_0e080844(iVar2,param_4);
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar5);
      }
      InstructionSynchronizationBarrier(0xf);
    }
    uVar5 = 0;
  }
  return uVar5;
}

