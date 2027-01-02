
void FUN_0e08447a(undefined4 param_1,int param_2,undefined4 param_3,int param_4)

{
  uint *puVar1;
  int extraout_r1;
  int iVar2;
  code *pcVar3;
  code *extraout_r2;
  uint uVar4;
  int iVar5;
  uint uVar6;
  
  puVar1 = (uint *)(param_2 + -100);
  if (-1 < param_4) {
    *puVar1 = *puVar1 | 0x400;
    FUN_0e0791c4(puVar1,2);
    return;
  }
  uVar6 = *puVar1;
  *puVar1 = uVar6 & 0xfffffdff;
  pcVar3 = (code *)0x0;
  if ((uVar6 & 0x200) != 0) {
    iVar5 = param_2 + -0x48;
    iVar2 = param_4;
    for (uVar4 = 0; (int)uVar4 < (int)(uint)*(byte *)(param_2 + -0x4c); uVar4 = uVar4 + 1) {
      if (((int)((*(uint *)(param_2 + -0x60) >> (uVar4 & 0xff)) << 0x1f) < 0) &&
         (pcVar3 = *(code **)(iVar5 + 0x1c), pcVar3 != (code *)0x0)) {
        if (param_4 < 0) {
          *puVar1 = *puVar1 & ~(1 << (uVar4 & 0xff));
        }
        *(undefined4 *)(iVar5 + 0x1c) = 0;
        (*pcVar3)(iVar5,param_4);
        iVar2 = extraout_r1;
        pcVar3 = extraout_r2;
      }
      iVar5 = iVar5 + 0x24;
    }
    if ((uVar6 & 0x100) != 0) {
      FUN_0e07da7c(param_2 + -0x5c,iVar2,pcVar3,param_4);
      return;
    }
  }
  return;
}

