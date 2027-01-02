
void FUN_23003c14(void)

{
  char *pcVar1;
  undefined4 *puVar2;
  int iVar3;
  undefined1 *puVar4;
  byte *pbVar5;
  undefined4 extraout_r1;
  undefined4 *extraout_r1_00;
  int iVar6;
  
  puVar2 = DAT_23003de0;
  pcVar1 = DAT_23003ddc;
  if ((*DAT_23003ddc != '\0') && (DAT_23003ddc[3] != '\0')) {
    DAT_23003de0[0x88] = 0;
    puVar2[4] = 1;
    iVar3 = DAT_23003de8;
    do {
      if (puVar2[0x88] != 0) break;
    } while (puVar2[0x148] != 0);
    *DAT_23003de4 = 0;
    puVar4 = DAT_23003dec;
    pcVar1[3] = '\0';
    *puVar4 = 0;
    puVar4 = DAT_23003df0;
    pcVar1[4] = '\x01';
    *puVar4 = 0;
    pbVar5 = DAT_23003df8;
    *DAT_23003df4 = 0;
    puVar2 = DAT_23003de0;
    *DAT_23003dfc = 0;
    puVar4 = DAT_23003e00;
    *pbVar5 = 0;
    *puVar4 = 0;
    *DAT_23003e04 = 0;
    *DAT_23003e08 = 0;
    *DAT_23003e0c = 0;
    *DAT_23003e10 = 0;
    *DAT_23003e14 = 0;
    *DAT_23003e18 = 0;
    puVar2[0x3b4] = iVar3;
    FUN_23003ad0();
    FUN_23003434(pcVar1[5],iVar3 + -0x80);
    thunk_FUN_0e0885fc(iVar3,extraout_r1,(byte)pcVar1[6] + 1);
    iVar3 = DAT_23003e20;
    if (pcVar1[5] == '\0') {
      *DAT_23003e1c = 1;
      puVar2[0x38c] = *(undefined4 *)(iVar3 + 0x18);
      puVar2[0x38f] = 1;
      puVar2[0x390] = 2;
      puVar2[0x1c4] = 0x1c;
      puVar2[0x1c2] = (uint)*(byte *)(DAT_23003e34 + (uint)*DAT_23003e30 * 2 + (uint)*pbVar5);
      iVar6 = DAT_23003e28;
      *(uint *)(DAT_23003e28 + 0x54c) = (uint)*DAT_23003e38;
      *(int *)(iVar6 + 0x540) = *(int *)(iVar6 + 0x54c) + -100;
      *(int *)(iVar6 + 0x548) = *(int *)(iVar6 + 0x54c) + -0x11;
      *(undefined4 *)(iVar6 + 0x544) = 0;
      *(undefined4 *)(iVar6 + 0x550) = 0;
    }
    else {
      *DAT_23003e1c = 0;
      iVar6 = DAT_23003e24;
      puVar2[0x38c] = *(undefined4 *)(iVar3 + 0x1c);
      puVar2[0x38f] = 0;
      puVar2[0x390] = 1;
      puVar2[0x1c4] = 3;
      puVar2[0x1c2] = (uint)*(byte *)(iVar6 + (uint)*pbVar5);
      iVar6 = DAT_23003e28;
      *(undefined4 *)(DAT_23003e28 + 0x54c) = 500;
      *(int *)(iVar6 + 0x540) = *(int *)(iVar6 + 0x54c) + -100;
      *(int *)(iVar6 + 0x548) = *(int *)(iVar6 + 0x54c) + -0x11;
      *(undefined4 *)(iVar6 + 0x544) = 0;
      *(undefined4 *)(iVar6 + 0x550) = 0;
    }
    *(int *)(iVar6 + 0x554) = *(int *)(iVar6 + 0x54c) + -0x2f;
    puVar2 = DAT_23003de0;
    *(int *)(iVar6 + 0x558) = *(int *)(iVar6 + 0x54c) + -10;
    iVar6 = DAT_23003e2c;
    *(undefined4 *)(DAT_23003e2c + 0x504) = 2;
    *(undefined4 *)(iVar6 + 0x508) = 1;
    *(undefined4 *)(iVar6 + 0x504) = 8;
    *(undefined4 *)(iVar6 + 0x504) = 0x10;
    puVar2[0x100] = puVar2[0x100] | 4;
    puVar2[0x100] = puVar2[0x100] | 0x40000;
    FUN_230032d4();
    iVar6 = DAT_23003e28;
    *puVar2 = 1;
    pcVar1[0x186] = '\x01';
    *(undefined4 *)(iVar6 + 0x308) = 0x100000;
    *(undefined4 *)(iVar6 + 0x304) = 0x200000;
    *(undefined4 *)(iVar6 + 0xc) = 1;
    FUN_230031e0();
    *extraout_r1_00 = 1;
    FUN_23003314();
    if ((pcVar1[5] != '\0') && (*(code **)(iVar3 + 0x30) != (code *)0x0)) {
                    /* WARNING: Could not recover jumptable at 0x23003d7e. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (**(code **)(iVar3 + 0x30))();
      return;
    }
  }
  return;
}

