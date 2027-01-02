
void FUN_0e0764b8(undefined4 *param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  int *piVar2;
  int iVar3;
  int iVar4;
  int *piVar5;
  uint uVar6;
  int *piVar7;
  undefined4 uVar8;
  
  piVar2 = DAT_0e07652c;
  if (param_2 == 1) {
    piVar7 = DAT_0e076534;
  }
  else {
    if (param_2 != 0x10) {
      return;
    }
    piVar7 = DAT_0e076528;
  }
  uVar8 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar8 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  bVar1 = false;
  iVar4 = 0;
  piVar5 = (int *)*piVar7;
  *DAT_0e07652c = (int)piVar5;
  for (; piVar5 != (int *)0x0; piVar5 = (int *)*piVar5) {
    bVar1 = true;
    iVar4 = iVar4 + 1;
  }
  if (bVar1) {
    *piVar2 = 0;
  }
  iVar3 = DAT_0e076530;
  uVar6 = 0;
  if (iVar4 == 0) {
    uVar6 = *(uint *)(DAT_0e076530 + 0x490) & ~param_2 | param_2;
    *(uint *)(DAT_0e076530 + 0x490) = uVar6;
    iVar4 = iVar3;
  }
  FUN_0e081518(piVar7,param_1,iVar4,uVar6,param_4);
  *param_1 = 0;
  if ((undefined4 *)piVar7[1] == (undefined4 *)0x0) {
    *piVar7 = (int)param_1;
    piVar7[1] = (int)param_1;
  }
  else {
    *(undefined4 *)piVar7[1] = param_1;
    piVar7[1] = (int)param_1;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar8);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

