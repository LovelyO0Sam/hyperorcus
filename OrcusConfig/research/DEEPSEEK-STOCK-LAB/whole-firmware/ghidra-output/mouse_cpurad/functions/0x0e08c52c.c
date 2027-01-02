
void FUN_0e08c52c(void)

{
  char *pcVar1;
  undefined4 *puVar2;
  int iVar3;
  undefined1 *puVar4;
  byte *pbVar5;
  undefined4 extraout_r1;
  undefined4 *extraout_r1_00;
  int iVar6;
  
  puVar2 = DAT_0e08c6f8;
  pcVar1 = DAT_0e08c6f4;
  if ((*DAT_0e08c6f4 != '\0') && (DAT_0e08c6f4[3] != '\0')) {
    DAT_0e08c6f8[0x88] = 0;
    puVar2[4] = 1;
    iVar3 = DAT_0e08c700;
    do {
      if (puVar2[0x88] != 0) break;
    } while (puVar2[0x148] != 0);
    *DAT_0e08c6fc = 0;
    puVar4 = DAT_0e08c704;
    pcVar1[3] = '\0';
    *puVar4 = 0;
    puVar4 = DAT_0e08c708;
    pcVar1[4] = '\x01';
    *puVar4 = 0;
    pbVar5 = DAT_0e08c710;
    *DAT_0e08c70c = 0;
    puVar2 = DAT_0e08c6f8;
    *DAT_0e08c714 = 0;
    puVar4 = DAT_0e08c718;
    *pbVar5 = 0;
    *puVar4 = 0;
    *DAT_0e08c71c = 0;
    *DAT_0e08c720 = 0;
    *DAT_0e08c724 = 0;
    *DAT_0e08c728 = 0;
    *DAT_0e08c72c = 0;
    *DAT_0e08c730 = 0;
    puVar2[0x3b4] = iVar3;
    FUN_0e08c3e8();
    FUN_0e08bd4c(pcVar1[5],iVar3 + -0x80);
    thunk_FUN_0e0885fc(iVar3,extraout_r1,(byte)pcVar1[6] + 1);
    iVar3 = DAT_0e08c738;
    if (pcVar1[5] == '\0') {
      *DAT_0e08c734 = 1;
      puVar2[0x38c] = *(undefined4 *)(iVar3 + 0x18);
      puVar2[0x38f] = 1;
      puVar2[0x390] = 2;
      puVar2[0x1c4] = 0x1c;
      puVar2[0x1c2] = (uint)*(byte *)(DAT_0e08c74c + (uint)*DAT_0e08c748 * 2 + (uint)*pbVar5);
      iVar6 = DAT_0e08c740;
      *(uint *)(DAT_0e08c740 + 0x54c) = (uint)*DAT_0e08c750;
      *(int *)(iVar6 + 0x540) = *(int *)(iVar6 + 0x54c) + -100;
      *(int *)(iVar6 + 0x548) = *(int *)(iVar6 + 0x54c) + -0x11;
      *(undefined4 *)(iVar6 + 0x544) = 0;
      *(undefined4 *)(iVar6 + 0x550) = 0;
    }
    else {
      *DAT_0e08c734 = 0;
      iVar6 = DAT_0e08c73c;
      puVar2[0x38c] = *(undefined4 *)(iVar3 + 0x1c);
      puVar2[0x38f] = 0;
      puVar2[0x390] = 1;
      puVar2[0x1c4] = 3;
      puVar2[0x1c2] = (uint)*(byte *)(iVar6 + (uint)*pbVar5);
      iVar6 = DAT_0e08c740;
      *(undefined4 *)(DAT_0e08c740 + 0x54c) = 500;
      *(int *)(iVar6 + 0x540) = *(int *)(iVar6 + 0x54c) + -100;
      *(int *)(iVar6 + 0x548) = *(int *)(iVar6 + 0x54c) + -0x11;
      *(undefined4 *)(iVar6 + 0x544) = 0;
      *(undefined4 *)(iVar6 + 0x550) = 0;
    }
    *(int *)(iVar6 + 0x554) = *(int *)(iVar6 + 0x54c) + -0x2f;
    puVar2 = DAT_0e08c6f8;
    *(int *)(iVar6 + 0x558) = *(int *)(iVar6 + 0x54c) + -10;
    iVar6 = DAT_0e08c744;
    *(undefined4 *)(DAT_0e08c744 + 0x504) = 2;
    *(undefined4 *)(iVar6 + 0x508) = 1;
    *(undefined4 *)(iVar6 + 0x504) = 8;
    *(undefined4 *)(iVar6 + 0x504) = 0x10;
    puVar2[0x100] = puVar2[0x100] | 4;
    puVar2[0x100] = puVar2[0x100] | 0x40000;
    FUN_0e08bbec();
    iVar6 = DAT_0e08c740;
    *puVar2 = 1;
    pcVar1[0x186] = '\x01';
    *(undefined4 *)(iVar6 + 0x308) = 0x100000;
    *(undefined4 *)(iVar6 + 0x304) = 0x200000;
    *(undefined4 *)(iVar6 + 0xc) = 1;
    FUN_0e08baf8();
    *extraout_r1_00 = 1;
    FUN_0e08bc2c();
    if ((pcVar1[5] != '\0') && (*(code **)(iVar3 + 0x30) != (code *)0x0)) {
                    /* WARNING: Could not recover jumptable at 0x0e08c696. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (**(code **)(iVar3 + 0x30))();
      return;
    }
  }
  return;
}

