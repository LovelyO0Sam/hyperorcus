
void FUN_0e0730e4(uint param_1,uint param_2,undefined2 *param_3,undefined2 *param_4)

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
  
  puVar3 = DAT_0e0731c0;
  puVar2 = DAT_0e0731bc;
  puVar1 = DAT_0e0731b8;
  uVar8 = 40000;
  if (*DAT_0e0731b0 == '\x02') {
    uVar8 = 30000;
  }
  if (uVar8 < param_1) {
    *DAT_0e0731b4 = 1;
    uVar9 = uVar8;
    uVar7 = param_1;
    while (uVar6 = uVar9, uVar9 = uVar7 - uVar6 * (uVar7 / uVar6), uVar9 != 0) {
      uVar7 = uVar6;
    }
    *DAT_0e0731b8 = param_1 / uVar6;
    *DAT_0e0731bc = uVar8 / uVar6;
    *DAT_0e0731c0 = 0;
    *param_3 = (short)uVar8;
    if (param_2 <= uVar8) {
      *DAT_0e0731c4 = 1;
      *DAT_0e0731c8 = 1;
      *DAT_0e0731cc = 0;
      goto LAB_0e073188;
    }
  }
  else {
    if (param_2 <= uVar8) {
      *DAT_0e0731b4 = 0;
      puVar4 = DAT_0e0731c4;
      *puVar1 = 1;
      *puVar4 = 1;
      puVar1 = DAT_0e0731c8;
      *puVar2 = 1;
      *puVar1 = 1;
      puVar5 = DAT_0e0731cc;
      *puVar3 = 0;
      *puVar5 = 0;
      *param_3 = (short)param_1;
      goto LAB_0e073188;
    }
    *DAT_0e0731b4 = 1;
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
  *DAT_0e0731c4 = param_2 / uVar6;
  *DAT_0e0731c8 = uVar8 / uVar6;
  *DAT_0e0731cc = 0;
  param_2 = uVar8;
LAB_0e073188:
  *param_4 = (short)param_2;
  return;
}

