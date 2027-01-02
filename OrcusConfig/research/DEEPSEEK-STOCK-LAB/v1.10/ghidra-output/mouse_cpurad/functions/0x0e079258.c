
void FUN_0e079258(int param_1)

{
  int iVar1;
  int extraout_r1;
  uint extraout_r2;
  code *pcVar2;
  code *extraout_r2_00;
  int iVar3;
  undefined4 *extraout_r3;
  uint uVar4;
  int extraout_r3_00;
  undefined4 *puVar5;
  undefined4 unaff_r4;
  undefined4 unaff_r5;
  uint *puVar6;
  uint uVar7;
  undefined4 unaff_r6;
  uint uVar8;
  int iVar9;
  undefined4 unaff_lr;
  
  iVar1 = FUN_0e084424();
  puVar6 = (uint *)(param_1 + -8);
  uVar8 = (uint)*(byte *)(DAT_0e0792c4 + iVar1 * 4 + 2);
  if (uVar8 == 2) {
    *(undefined4 *)(param_1 + 0x60) = DAT_0e0792c8;
    iVar1 = DAT_0e0792cc;
    *(undefined4 *)(param_1 + 100) = 3;
    iVar3 = *(int *)(iVar1 + 8);
    *(undefined4 *)(param_1 + 0x68) = 0;
    iVar1 = (**(code **)(iVar3 + 0x1c))(iVar1,0,param_1 + 0x5c);
    if (-1 < iVar1) {
      return;
    }
    puVar5 = extraout_r3;
  }
  else {
    uVar4 = *puVar6;
    uVar7 = uVar4 & 0xfffffbff;
    *puVar6 = uVar7;
    iVar1 = uVar4 << 0x15;
    if (iVar1 < 0) {
      (**(code **)(*(int *)(DAT_0e0792cc + 8) + 0x20))(DAT_0e0792cc,0);
      uVar7 = extraout_r2;
      iVar1 = extraout_r3_00;
    }
    puVar5 = DAT_0e079254;
    if (uVar8 == 0) {
      DAT_0e079254[0x111] = DAT_0e079254[0x111] & 0xfffffffc;
      FUN_0e076538(param_1 + 0x6c,1);
    }
    else {
      FUN_0e0764b8(param_1 + 0x6c,1,uVar7,iVar1,unaff_r4,unaff_r5,unaff_r6,unaff_lr);
      if (uVar8 == 2) {
        puVar5[0x111] = puVar5[0x111] & 0xfffffffc | 2;
      }
      else {
        puVar5[0x111] = uVar8 & 1 | puVar5[0x111] & 0xfffffffc;
      }
    }
    puVar5 = DAT_0e079254;
    *DAT_0e079254 = 1;
    iVar1 = 0;
  }
  uVar8 = *puVar6;
  *puVar6 = uVar8 & 0xfffffdff;
  pcVar2 = (code *)0x0;
  if ((uVar8 & 0x200) != 0) {
    iVar9 = param_1 + 0x14;
    iVar3 = iVar1;
    for (uVar7 = 0; (int)uVar7 < (int)(uint)*(byte *)(param_1 + 0x10); uVar7 = uVar7 + 1) {
      if (((int)((*(uint *)(param_1 + -4) >> (uVar7 & 0xff)) << 0x1f) < 0) &&
         (pcVar2 = *(code **)(iVar9 + 0x1c), pcVar2 != (code *)0x0)) {
        if (iVar1 < 0) {
          *puVar6 = *puVar6 & ~(1 << (uVar7 & 0xff));
        }
        *(undefined4 *)(iVar9 + 0x1c) = 0;
        (*pcVar2)(iVar9,iVar1);
        iVar3 = extraout_r1;
        pcVar2 = extraout_r2_00;
      }
      iVar9 = iVar9 + 0x24;
    }
    if ((uVar8 & 0x100) != 0) {
      FUN_0e07dab4(param_1,iVar3,pcVar2,puVar5);
      return;
    }
  }
  return;
}

