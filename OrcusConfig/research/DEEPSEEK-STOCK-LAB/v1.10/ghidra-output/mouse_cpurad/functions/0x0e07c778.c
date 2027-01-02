
void FUN_0e07c778(int param_1,int param_2,int param_3)

{
  undefined1 uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  undefined4 *puVar7;
  undefined4 *puVar8;
  undefined4 uVar9;
  undefined4 uVar10;
  uint extraout_r1;
  int iVar11;
  undefined1 *puVar12;
  
  uVar2 = FUN_0e07c914(param_2);
  uVar3 = FUN_0e07c914(param_3);
  iVar6 = DAT_0e07c87c;
  iVar11 = DAT_0e07c87c + param_1 * 0xc;
  iVar4 = FUN_0e0852d6(uVar2);
  param_1 = param_1 * 0xc;
  if (iVar4 == 0xf) {
    iVar4 = param_1 + 8;
  }
  else {
    iVar4 = param_1 + 9;
  }
  iVar5 = FUN_0e0852d6(uVar3);
  if (iVar5 == 0xf) {
    param_1 = param_1 + 8;
  }
  else {
    param_1 = param_1 + 9;
  }
  iVar5 = FUN_0e0852d6(uVar2);
  puVar12 = (undefined1 *)(iVar4 + iVar6);
  iVar4 = FUN_0e0852d6(uVar3);
  if (iVar5 == iVar4) {
    uVar1 = *puVar12;
    uVar10 = uVar2;
  }
  else {
    puVar7 = (undefined4 *)FUN_0e07c974(uVar2);
    puVar8 = (undefined4 *)FUN_0e07c974(uVar3);
    uVar9 = FUN_0e07c914(*puVar7);
    uVar10 = FUN_0e07c914(*puVar8);
    iVar4 = FUN_0e07c0fc(puVar7,puVar8,iVar11);
    if (iVar4 != DAT_0e07c880) {
      return;
    }
    iVar5 = FUN_0e07c3a4(uVar2,uVar9,*puVar12);
    if (iVar5 != iVar4) {
      return;
    }
    uVar1 = *(undefined1 *)(iVar6 + param_1);
  }
  iVar6 = FUN_0e07c3a4(uVar10,uVar3,uVar1);
  if (iVar6 == DAT_0e07c880) {
    FUN_0e085246(iVar11,0x1064);
    if (extraout_r1 < param_2 + 0xacfd4000U) {
      iVar6 = 0x80;
    }
    else {
      iVar6 = 0x100;
    }
    *(undefined4 *)(iVar6 + param_2) = 0;
    if (extraout_r1 < param_3 + 0xacfd4000U) {
      iVar6 = 0x80;
    }
    else {
      iVar6 = 0x100;
    }
    *(undefined4 *)(iVar6 + param_3) = 0;
  }
  return;
}

