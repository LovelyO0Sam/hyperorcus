
undefined4 FUN_0e0887b8(code *param_1)

{
  bool bVar1;
  char cVar2;
  char cVar3;
  undefined4 *puVar4;
  undefined4 uVar5;
  
  puVar4 = DAT_0e088804;
  uVar5 = getMainStackPointer();
  *DAT_0e088804 = uVar5;
  uVar5 = getProcessStackPointer();
  puVar4[1] = uVar5;
  uVar5 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar5 = isIRQinterruptsEnabled();
  }
  puVar4[2] = uVar5;
  uVar5 = getMainStackPointerLimit();
  puVar4[6] = uVar5;
  uVar5 = getProcessStackPointerLimit();
  puVar4[7] = uVar5;
  uVar5 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar5 = isFIQinterruptsEnabled();
  }
  puVar4[4] = uVar5;
  uVar5 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar5 = getBasePriority();
  }
  puVar4[5] = uVar5;
  cVar2 = isThreadModePrivileged();
  cVar3 = isUsingMainStack();
  puVar4[3] = (uint)(byte)((cVar3 != '\x01') << 1 | cVar2 != '\x01');
  FUN_0e081516();
  uVar5 = (*param_1)();
  FUN_0e07646c();
  return uVar5;
}

