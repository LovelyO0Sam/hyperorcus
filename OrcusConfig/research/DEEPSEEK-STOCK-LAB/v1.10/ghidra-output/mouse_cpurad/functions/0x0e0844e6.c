
/* WARNING: Removing unreachable block (ram,0x0e07924e) */
/* WARNING: Removing unreachable block (ram,0x0e079246) */
/* WARNING: Removing unreachable block (ram,0x0e07923e) */
/* WARNING: Removing unreachable block (ram,0x0e079208) */

void FUN_0e0844e6(undefined4 param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  uint *puVar1;
  undefined4 *extraout_r1;
  undefined4 *puVar2;
  code *pcVar3;
  code *extraout_r2;
  undefined4 *puVar4;
  uint uVar5;
  int iVar6;
  uint uVar7;
  
  puVar1 = (uint *)(param_2 + -100);
  puVar4 = param_4;
  if (-1 < (int)param_4) {
    *puVar1 = *puVar1 | 0x400;
    puVar4 = DAT_0e079254;
    FUN_0e0764b8(param_2 + 0x10,1);
    puVar4[0x111] = puVar4[0x111] & 0xfffffffc | 2;
    puVar4 = DAT_0e079254;
    *DAT_0e079254 = 1;
    param_4 = (undefined4 *)0x0;
  }
  uVar7 = *puVar1;
  *puVar1 = uVar7 & 0xfffffdff;
  pcVar3 = (code *)0x0;
  if ((uVar7 & 0x200) != 0) {
    iVar6 = param_2 + -0x48;
    puVar2 = param_4;
    for (uVar5 = 0; (int)uVar5 < (int)(uint)*(byte *)(param_2 + -0x4c); uVar5 = uVar5 + 1) {
      if (((int)((*(uint *)(param_2 + -0x60) >> (uVar5 & 0xff)) << 0x1f) < 0) &&
         (pcVar3 = *(code **)(iVar6 + 0x1c), pcVar3 != (code *)0x0)) {
        if ((int)param_4 < 0) {
          *puVar1 = *puVar1 & ~(1 << (uVar5 & 0xff));
        }
        *(undefined4 *)(iVar6 + 0x1c) = 0;
        (*pcVar3)(iVar6,param_4);
        puVar2 = extraout_r1;
        pcVar3 = extraout_r2;
      }
      iVar6 = iVar6 + 0x24;
    }
    if ((uVar7 & 0x100) != 0) {
      FUN_0e07dab4(param_2 + -0x5c,puVar2,pcVar3,puVar4);
      return;
    }
  }
  return;
}

