
void FUN_0e07cf8c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  uint extraout_r3;
  undefined4 uVar3;
  
  uVar2 = (uint)*DAT_0e07cfbc;
  if (uVar2 != 0x53) {
    FUN_0e07cecc();
    uVar2 = extraout_r3;
  }
  uVar3 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar3 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(0x20);
  }
  FUN_0e07cf34(param_1,param_2,param_3,uVar2,param_4);
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar3);
  }
  return;
}

