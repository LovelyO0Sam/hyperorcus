
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e085eae(int param_1,undefined4 param_2)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  int iStack_28;
  undefined4 uStack_24;
  undefined4 uStack_20;
  
  uVar3 = _DAT_0e07ea64;
  uStack_20 = 0xffffffff;
  iStack_28 = 0;
  uVar7 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar7 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar6 = *(undefined4 *)(param_1 + 8);
  *(undefined4 *)(param_1 + 8) = param_2;
  uStack_24 = param_2;
  FUN_0e085c22(param_1,uVar3,&iStack_28);
  iVar4 = iStack_28;
  while (iVar4 != 0) {
    *(undefined4 *)(iVar4 + 0x88) = 0;
    *(undefined4 *)(iVar4 + 100) = param_2;
    iVar5 = *(int *)(iVar4 + 0x60);
    FUN_0e085b12(iVar4,0);
    iVar4 = iVar5;
  }
  FUN_0e07e0d0(param_1 + 0xc,uVar7);
  return uVar6;
}

