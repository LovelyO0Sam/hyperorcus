
void FUN_0e0730bc(uint param_1,uint param_2,undefined2 *param_3,undefined2 *param_4)

{
  uint *puVar1;
  uint *puVar2;
  undefined4 *puVar3;
  uint *puVar4;
  undefined4 *puVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  uint uVar9;
  
  puVar3 = DAT_0e073198;
  puVar2 = DAT_0e073194;
  puVar1 = DAT_0e073190;
  uVar8 = 40000;
  if (*DAT_0e073188 == '\x02') {
    uVar8 = 30000;
  }
  if (uVar8 < param_1) {
    *DAT_0e07318c = 1;
    uVar9 = uVar8;
    uVar7 = param_1;
    while (uVar6 = uVar9, uVar9 = uVar7 - uVar6 * (uVar7 / uVar6), uVar9 != 0) {
      uVar7 = uVar6;
    }
    *DAT_0e073190 = param_1 / uVar6;
    *DAT_0e073194 = uVar8 / uVar6;
    *DAT_0e073198 = 0;
    *param_3 = (short)uVar8;
    if (param_2 <= uVar8) {
      *DAT_0e07319c = 1;
      *DAT_0e0731a0 = 1;
      *DAT_0e0731a4 = 0;
      goto LAB_0e073160;
    }
  }
  else {
    if (param_2 <= uVar8) {
      *DAT_0e07318c = 0;
      puVar4 = DAT_0e07319c;
      *puVar1 = 1;
      *puVar4 = 1;
      puVar1 = DAT_0e0731a0;
      *puVar2 = 1;
      *puVar1 = 1;
      puVar5 = DAT_0e0731a4;
      *puVar3 = 0;
      *puVar5 = 0;
      *param_3 = (short)param_1;
      goto LAB_0e073160;
    }
    *DAT_0e07318c = 1;
    *puVar1 = 1;
    *puVar2 = 1;
    *puVar3 = 0;
    *param_3 = (short)param_1;
  }
  uVar9 = uVar8;
  uVar7 = param_2;
  do {
    uVar6 = uVar9;
    uVar9 = uVar7 - uVar6 * (uVar7 / uVar6);
    uVar7 = uVar6;
  } while (uVar9 != 0);
  *DAT_0e07319c = param_2 / uVar6;
  *DAT_0e0731a0 = uVar8 / uVar6;
  *DAT_0e0731a4 = 0;
  param_2 = uVar8;
LAB_0e073160:
  *param_4 = (short)param_2;
  return;
}

