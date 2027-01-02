
undefined4 FUN_23002d74(byte *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  uint local_14;
  undefined4 uStack_10;
  undefined4 uStack_c;
  
  uVar3 = DAT_23002dbc;
  uVar5 = 0;
  if (*DAT_23002db8 != 0) {
    uVar5 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar5 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    local_14 = (uint)*param_1;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar5);
    }
    InstructionSynchronizationBarrier(0xf);
    uStack_10 = param_3;
    uStack_c = param_4;
    while (iVar4 = thunk_FUN_0e07d3e0(DAT_23002dbc,&local_14,0,0,param_1), iVar4 != 0) {
      thunk_FUN_0e08561a(uVar3);
    }
    uVar5 = 1;
  }
  return uVar5;
}

