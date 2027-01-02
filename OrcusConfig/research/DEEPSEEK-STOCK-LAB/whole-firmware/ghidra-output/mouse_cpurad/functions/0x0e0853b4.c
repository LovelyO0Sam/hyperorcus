
int FUN_0e0853b4(int param_1,code *param_2,undefined4 param_3)

{
  short sVar1;
  int iVar2;
  int iVar3;
  short *psVar4;
  int iVar5;
  short *psVar6;
  code *pcVar7;
  code *extraout_r2;
  undefined4 uVar8;
  undefined4 extraout_r3;
  short *psVar9;
  int iVar10;
  uint uVar11;
  undefined4 uVar12;
  
  iVar2 = DAT_0e07d04c;
  psVar4 = *(short **)(param_1 + 0x20);
  if (psVar4 == (short *)0x0) {
    psVar6 = (short *)0x0;
    iVar5 = 0;
    goto LAB_0e0853fa;
  }
  psVar9 = psVar4 + 1;
  if (*psVar4 == -0x8000) {
    psVar6 = psVar4 + 2;
    if (psVar4[1] != -0x8000) {
      iVar5 = 1;
      psVar9 = psVar6;
      goto LAB_0e0853d8;
    }
  }
  else {
    iVar5 = 0;
LAB_0e0853d8:
    do {
      psVar6 = psVar9 + 1;
      if (*psVar9 == -0x8000) {
        iVar5 = iVar5 + 1;
      }
      psVar9 = psVar6;
    } while (iVar5 != 2);
  }
  for (iVar5 = 0; (psVar6[iVar5] != 0x7fff && (psVar6[iVar5] != 0)); iVar5 = iVar5 + 1) {
  }
LAB_0e0853fa:
  uVar8 = 0x28;
  uVar11 = DAT_0e07d050 - DAT_0e07d04c;
  iVar10 = 0;
  pcVar7 = param_2;
  uVar12 = param_3;
  while( true ) {
    if (iVar10 == iVar5) {
      return iVar10;
    }
    sVar1 = psVar6[iVar10];
    if ((sVar1 < 1) || (uVar11 / 0x28 < (uint)(int)sVar1)) {
      iVar3 = 0;
    }
    else {
      iVar3 = iVar2 + (short)(sVar1 + -1) * 0x28;
    }
    iVar3 = (*param_2)(iVar3,param_3,pcVar7,uVar8,uVar12);
    if (iVar3 < 0) break;
    iVar10 = iVar10 + 1;
    pcVar7 = extraout_r2;
    uVar8 = extraout_r3;
  }
  return iVar3;
}

