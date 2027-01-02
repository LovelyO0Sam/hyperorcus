
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

uint FUN_0e085eb6(int param_1,uint param_2,uint param_3)

{
  bool bVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  uint uVar6;
  undefined4 uVar7;
  int iStack_28;
  uint uStack_24;
  uint uStack_20;
  
  uVar2 = _DAT_0e07ea64;
  iStack_28 = 0;
  uVar7 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar7 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar5 = getBasePriority(), uVar5 == 0 || 0x60 < uVar5)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar5 = *(uint *)(param_1 + 8);
  uVar6 = uVar5 ^ param_3 & (param_2 ^ uVar5);
  *(uint *)(param_1 + 8) = uVar6;
  uStack_24 = uVar6;
  uStack_20 = param_3;
  FUN_0e085c22(param_1,uVar2,&iStack_28);
  iVar3 = iStack_28;
  while (iVar3 != 0) {
    *(undefined4 *)(iVar3 + 0x88) = 0;
    *(uint *)(iVar3 + 100) = uVar6;
    iVar4 = *(int *)(iVar3 + 0x60);
    FUN_0e085b12(iVar3,0);
    iVar3 = iVar4;
  }
  FUN_0e07e0d0(param_1 + 0xc,uVar7);
  return uVar5 & param_3;
}

