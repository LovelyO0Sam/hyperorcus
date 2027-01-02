
void thunk_FUN_0e08561a(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  undefined4 extraout_r2;
  int *piVar3;
  undefined4 uVar4;
  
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
  piVar3 = (int *)*param_1;
  if (param_1 == piVar3) {
    param_1[8] = 0;
    param_1[6] = param_1[7];
LAB_0e08568c:
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar4);
    }
    InstructionSynchronizationBarrier(0xf);
    return;
  }
  bVar1 = false;
  if (piVar3 == (int *)0x0) {
LAB_0e085680:
    param_1[8] = 0;
    param_1[6] = param_1[7];
    if (!bVar1) goto LAB_0e08568c;
  }
  else {
    FUN_0e0855e2(piVar3);
    FUN_0e085c28(piVar3 + 6);
    while( true ) {
      piVar3[0x22] = -0x23;
      FUN_0e085a66(piVar3);
      piVar3 = (int *)*param_1;
      param_3 = extraout_r2;
      if (param_1 == piVar3) break;
      if (piVar3 == (int *)0x0) {
        bVar1 = true;
        goto LAB_0e085680;
      }
      FUN_0e0855e2(piVar3);
      FUN_0e085c28(piVar3 + 6);
    }
    param_1[8] = 0;
    param_1[6] = param_1[7];
  }
  FUN_0e07e098(param_1 + 2,uVar4,param_3,param_4);
  return;
}

