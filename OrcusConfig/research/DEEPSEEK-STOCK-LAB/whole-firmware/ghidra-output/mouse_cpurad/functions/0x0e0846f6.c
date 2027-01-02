
void FUN_0e0846f6(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  uint *puVar1;
  undefined4 extraout_r1;
  undefined4 uVar2;
  code *pcVar3;
  code *extraout_r2;
  uint uVar4;
  int iVar5;
  uint uVar6;
  
  uVar2 = 0xffffff8c;
  puVar1 = (uint *)(param_1 + -0xd0);
  uVar6 = *puVar1;
  *puVar1 = uVar6 & 0xfffffdff;
  pcVar3 = (code *)0x0;
  if ((uVar6 & 0x200) != 0) {
    iVar5 = param_1 + -0xb4;
    for (uVar4 = 0; (int)uVar4 < (int)(uint)*(byte *)(param_1 + -0xb8); uVar4 = uVar4 + 1) {
      if (((int)((*(uint *)(param_1 + -0xcc) >> (uVar4 & 0xff)) << 0x1f) < 0) &&
         (pcVar3 = *(code **)(iVar5 + 0x1c), pcVar3 != (code *)0x0)) {
        *puVar1 = *puVar1 & ~(1 << (uVar4 & 0xff));
        *(undefined4 *)(iVar5 + 0x1c) = 0;
        (*pcVar3)(iVar5,0xffffff8c);
        uVar2 = extraout_r1;
        pcVar3 = extraout_r2;
      }
      iVar5 = iVar5 + 0x24;
    }
    if ((uVar6 & 0x100) != 0) {
      FUN_0e07da7c(param_1 + -200,uVar2,pcVar3,param_4);
      return;
    }
  }
  return;
}

